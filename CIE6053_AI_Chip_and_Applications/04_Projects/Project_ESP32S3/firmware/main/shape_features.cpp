#include "shape_features.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <vector>

#include "opencv2/imgproc.hpp"
#include "opencv2/objdetect.hpp"

namespace tray {
namespace {
constexpr int kInputSide = 64;
constexpr int kCenteredSide = 32;
constexpr int kGeometryFeatures = 19;
constexpr int kStrongDetail = 38;
constexpr int kWeakBorderPeak = 55;

struct Object {
    cv::Rect box;
    cv::Mat mask;
    int area = 0;
    double strength = 0;
};

Object locate(const cv::Mat &detail, bool filter_weak_border)
{
    Object best;
    cv::Mat thresholded, groups, stats, centers;
    for (int threshold : {16, 27, kStrongDetail}) {
        cv::compare(detail, threshold, thresholded, cv::CMP_GE);
        const int count = cv::connectedComponentsWithStats(thresholded, groups, stats, centers, 8, CV_32S);
        for (int index = 1; index < count; ++index) {
            const int *s = stats.ptr<int>(index);
            const int w = s[cv::CC_STAT_WIDTH], h = s[cv::CC_STAT_HEIGHT], area = s[cv::CC_STAT_AREA];
            if (area < 12 || area > 950 || std::min(w, h) < 5 || std::min(w, h) > 35 || std::max(w, h) > 49) {
                continue;
            }
            cv::Mat mask;
            cv::compare(groups, index, mask, cv::CMP_EQ);
            const int x = s[cv::CC_STAT_LEFT], y = s[cv::CC_STAT_TOP];
            const bool touches_border = x == 0 || y == 0 || x + w == detail.cols || y + h == detail.rows;
            if (filter_weak_border && touches_border) {
                double peak = 0;
                cv::minMaxLoc(detail, nullptr, &peak, nullptr, nullptr, mask);
                if (peak < kWeakBorderPeak) continue;
            }
            const double distance = std::hypot(centers.at<double>(index, 0) - 32,
                                               centers.at<double>(index, 1) - 32);
            const double score = cv::mean(detail, mask)[0] * std::pow(double(area), .30) / (1 + distance / 48);
            if (score > best.strength) {
                best = {cv::Rect(x, y, w, h), mask, area, score};
            }
        }
    }
    return best;
}

int reflect(int pixel)
{
    if (pixel < 0) return -pixel - 1;
    if (pixel >= kInputSide) return 2 * kInputSide - pixel - 1;
    return pixel;
}

cv::Mat center_detail(const cv::Mat &detail, const cv::Rect &box)
{
    const int side = std::max(box.width, box.height) + 6;
    cv::Mat patch(side, side, CV_8UC1), centered;
    // Centering translates only by whole or half pixels. Replicate the reference
    // bilinear samples without allocating OpenCV's other interpolation tables.
    for (int y = 0; y < side; ++y) {
        const int source_y = 2 * (y + box.y) + box.height - side;
        const int y0 = source_y >> 1, dy = source_y - 2 * y0;
        const auto *top = detail.ptr<uint8_t>(reflect(y0));
        const auto *bottom = detail.ptr<uint8_t>(reflect(y0 + 1));
        auto *row = patch.ptr<uint8_t>(y);
        for (int x = 0; x < side; ++x) {
            const int source_x = 2 * (x + box.x) + box.width - side;
            const int x0 = source_x >> 1, dx = source_x - 2 * x0;
            const int left = reflect(x0), right = reflect(x0 + 1);
            const int a = (2 - dx) * top[left] + dx * top[right];
            const int b = (2 - dx) * bottom[left] + dx * bottom[right];
            row[x] = static_cast<uint8_t>(((2 - dy) * a + dy * b + 2) / 4);
        }
    }
    cv::resize(patch, centered, cv::Size(kCenteredSide, kCenteredSide));
    cv::normalize(centered, centered, 0, 255, cv::NORM_MINMAX);
    return centered;
}

std::array<float, 4> radial_means(const cv::Mat &patch)
{
    std::array<int, 4> sum{}, count{};
    for (int y = 0; y < patch.rows; ++y) {
        for (int x = 0; x < patch.cols; ++x) {
            const double dx = x - 15.5, dy = y - 15.5;
            const double distance_squared = dx * dx + dy * dy;
            for (int ring = 0; ring < 4; ++ring) {
                const int inner = 3 * ring, outer = inner + 3;
                if (distance_squared >= inner * inner && distance_squared < outer * outer) {
                    sum[ring] += patch.at<uint8_t>(y, x);
                    ++count[ring];
                }
            }
        }
    }
    std::array<float, 4> result{};
    for (int ring = 0; ring < 4; ++ring) result[ring] = float(sum[ring]) / count[ring];
    return result;
}

double percentile(const std::vector<uint8_t> &sorted, double fraction)
{
    const double position = (sorted.size() - 1) * fraction;
    const auto lower = static_cast<size_t>(position);
    const auto upper = std::min(lower + 1, sorted.size() - 1);
    return sorted[lower] + (position - lower) * (sorted[upper] - sorted[lower]);
}
} // namespace

void describe_shape(const uint8_t *gray, float *features, bool filter_weak_border)
{
    std::fill_n(features, kShapeFeatures, 0.0f);
    static const cv::Mat background = cv::getStructuringElement(cv::MORPH_ELLIPSE, cv::Size(27, 27));
    const cv::Mat source(kInputSide, kInputSide, CV_8UC1, const_cast<uint8_t *>(gray));
    cv::Mat smooth, detail;
    cv::GaussianBlur(source, smooth, cv::Size(3, 3), 0);
    cv::morphologyEx(smooth, detail, cv::MORPH_CLOSE, background);
    cv::subtract(detail, smooth, detail);
    const Object object = locate(detail, filter_weak_border);
    if (object.mask.empty()) return;

    std::vector<std::vector<cv::Point>> contours;
    cv::findContours(object.mask, contours, cv::RETR_EXTERNAL, cv::CHAIN_APPROX_SIMPLE);
    if (contours.empty()) return;
    const auto &contour = *std::max_element(contours.begin(), contours.end(), [](const auto &a, const auto &b) {
        return cv::contourArea(a) < cv::contourArea(b);
    });
    const auto rotated = cv::minAreaRect(contour).size;
    cv::Mat filled = cv::Mat::zeros(kInputSide, kInputSide, CV_8UC1);
    cv::drawContours(filled, contours, static_cast<int>(&contour - contours.data()), cv::Scalar(1), cv::FILLED);
    const double contour_area = cv::contourArea(contour);
    const double perimeter = std::max(1.0, cv::arcLength(contour, true));
    std::vector<cv::Point> hull, corners;
    cv::convexHull(contour, hull);
    cv::approxPolyDP(contour, corners, .035 * perimeter, true);

    std::vector<uint8_t> intensities;
    intensities.reserve(object.area);
    for (int y = object.box.y; y < object.box.br().y; ++y) {
        const auto *mask = object.mask.ptr<uint8_t>(y);
        const auto *pixels = detail.ptr<uint8_t>(y);
        for (int x = object.box.x; x < object.box.br().x; ++x) {
            if (mask[x]) intensities.push_back(pixels[x]);
        }
    }
    std::sort(intensities.begin(), intensities.end());
    const cv::Mat centered = center_detail(detail, object.box);
    const auto radial = radial_means(centered);
    const int minor = std::min(object.box.width, object.box.height);
    const int major = std::max(object.box.width, object.box.height);
    const double box_area = object.box.area();
    const std::array<double, kGeometryFeatures> geometry{{
        double(minor), double(major), double(minor) / major,
        std::min(rotated.width, rotated.height) / std::max({1.0f, rotated.width, rotated.height}),
        double(object.area), object.area / box_area, contour_area / box_area,
        double(object.area) / std::max(1, cv::countNonZero(filled)),
        contour_area / std::max(1.0, cv::contourArea(hull)),
        4 * CV_PI * contour_area / (perimeter * perimeter), double(corners.size()), object.strength,
        percentile(intensities, .10), percentile(intensities, .50), percentile(intensities, .90),
        radial[0], radial[1], radial[2], radial[3],
    }};
    std::copy(geometry.begin(), geometry.end(), features);
    static const cv::HOGDescriptor hog(cv::Size(32, 32), cv::Size(16, 16), cv::Size(8, 8), cv::Size(8, 8), 9);
    std::vector<float> gradients;
    hog.compute(centered, gradients);
    if (gradients.size() == kShapeFeatures - kGeometryFeatures) {
        std::copy(gradients.begin(), gradients.end(), features + kGeometryFeatures);
    }
}

} // namespace tray

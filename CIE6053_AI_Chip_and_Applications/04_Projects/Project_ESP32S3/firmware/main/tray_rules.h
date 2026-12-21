#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>

namespace tray {
inline constexpr int expected[] = {2, 1, 3};
inline constexpr const char *labels[] = {"empty", "nut", "washer", "screw"};
inline constexpr int kContrastPixels = 64 * 64;

inline std::array<uint8_t, 256> gray_contrast_table(const uint8_t *pixels)
{
    std::array<uint16_t, 256> histogram{};
    for (int i = 0; i < kContrastPixels; ++i) ++histogram[pixels[i]];
    const auto level_at = [&histogram](int rank) {
        for (int gray = 0; gray < 256; ++gray) {
            rank -= histogram[gray];
            if (rank < 0) return gray;
        }
        return 255;
    };
    // Percentile levels use quarter-gray units so the host and board round identically.
    const int low = level_at(204) + 3 * level_at(205);
    const int high = 3 * level_at(3890) + level_at(3891);
    const int span = std::max(4 * 48, high - low);
    std::array<uint8_t, 256> table{};
    for (int gray = 0; gray < 256; ++gray) {
        const int scaled = (40 * span + 175 * (4 * gray - low)) / span;
        table[gray] = static_cast<uint8_t>(std::clamp(scaled, 0, 255));
    }
    return table;
}

inline int8_t quantize_gray(uint8_t value, float scale, int zero)
{
    const int q = int(std::lround((value / 255.0f) / scale)) + zero;
    return int8_t(std::clamp(q, -128, 127));
}

inline std::array<int8_t, 256> gray_quantization_table(float scale, int zero)
{
    std::array<int8_t, 256> table{};
    for (size_t i = 0; i < table.size(); ++i) {
        table[i] = quantize_gray(static_cast<uint8_t>(i), scale, zero);
    }
    return table;
}

enum class Slot { Ok, Missing, Wrong, Unknown };
inline constexpr const char *status_text[] = {"OK", "MISSING", "WRONG", "UNKNOWN"};

inline Slot decide(int a, float confidence_a, int b, float confidence_b,
                   int required, float threshold)
{
    if (a != b || !(confidence_a >= threshold && confidence_b >= threshold)) {
        return Slot::Unknown;
    }
    return b == required ? Slot::Ok : b == 0 ? Slot::Missing : Slot::Wrong;
}

inline const char *whole(const Slot (&status)[3])
{
    bool bad = false;
    for (Slot s : status) {
        if (s == Slot::Unknown) return "RECHECK";
        if (s != Slot::Ok) bad = true;
    }
    return bad ? "NG" : "OK";
}
}  // namespace tray

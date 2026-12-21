#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <sys/stat.h>

#include "bsp/esp32_s3_cam_ovxxxx.h"
#include "esp_camera.h"
#include "esp_console.h"
#include "esp_heap_caps.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "img_converters.h"
#include "roi_config.h"
#include "tray_rules.h"

#ifdef PARTS_HAS_MODEL
#include "model_data.h"
#include "tensorflow/lite/micro/micro_interpreter.h"
#include "tensorflow/lite/micro/micro_mutable_op_resolver.h"
#include "tensorflow/lite/schema/schema_generated.h"
#ifdef PARTS_SHAPE_PREPROCESS
#include "shape_features.h"
#include "opencv2/core/version.hpp"
#endif
#endif

namespace {
constexpr int kWidth = 320;
constexpr int kHeight = 240;
constexpr int kSide = 64;
constexpr int kPixels = kSide * kSide;
constexpr int kArenaBytes = 384 * 1024;
uint8_t patches[3][kPixels];
bool mounted = false;
bool camera_ready = false;

bool valid_rois()
{
    for (const Roi &roi : kRois) {
        if (roi.x < 0 || roi.y < 0 || roi.w < 2 || roi.h < 2 ||
            roi.x + roi.w > kWidth || roi.y + roi.h > kHeight) return false;
    }
    return true;
}

bool valid_id(const char *id)
{
    return std::strlen(id) == 7 && id[0] == 'S' && id[3] == 'P' &&
           std::strspn(id + 1, "0123456789") == 2 &&
           std::strspn(id + 4, "0123456789") == 3;
}

uint8_t gray_pixel(const camera_fb_t *frame, int x, int y)
{
    // RGB565 sensor format normally stores the most significant byte first.
    const uint8_t *p = frame->buf + 2 * (kWidth * y + x);
    const uint16_t packed = (uint16_t(p[0]) << 8) | p[1];
    const int r5 = (packed >> 11) & 31, g6 = (packed >> 5) & 63, b5 = packed & 31;
    const int r = (r5 << 3) | (r5 >> 2);
    const int g = (g6 << 2) | (g6 >> 4);
    const int b = (b5 << 3) | (b5 >> 2);
    return uint8_t((77*r + 150*g + 29*b + 128) >> 8);
}

void crop(const camera_fb_t *frame, const Roi &r, uint8_t *dst)
{
    for (int y = 0; y < kSide; ++y) {
        const float sy = std::clamp((y + 0.5f)*r.h/kSide - 0.5f, 0.0f, float(r.h-1));
        const int y0 = int(sy), y1 = std::min(y0+1, r.h-1);
        const float fy = sy - y0;
        for (int x = 0; x < kSide; ++x) {
            const float sx = std::clamp((x + 0.5f)*r.w/kSide - 0.5f, 0.0f, float(r.w-1));
            const int x0 = int(sx), x1 = std::min(x0+1, r.w-1);
            const float fx = sx - x0;
            const float a = (1-fx)*gray_pixel(frame, r.x+x0, r.y+y0)
                          + fx*gray_pixel(frame, r.x+x1, r.y+y0);
            const float b = (1-fx)*gray_pixel(frame, r.x+x0, r.y+y1)
                          + fx*gray_pixel(frame, r.x+x1, r.y+y1);
            dst[y*kSide+x] = uint8_t(std::lround((1-fy)*a + fy*b));
        }
    }
}

camera_fb_t *take_frame(bool discard_queued = true)
{
    if (!camera_ready) return nullptr;
    // Discard the frame possibly queued before the operator changed the tray.
    if (discard_queued) {
        camera_fb_t *old = esp_camera_fb_get();
        if (old == nullptr) return nullptr;
        esp_camera_fb_return(old);
    }
    camera_fb_t *frame = esp_camera_fb_get();
    if (frame && (frame->width != kWidth || frame->height != kHeight ||
                  frame->format != PIXFORMAT_RGB565 || frame->len != 2*kWidth*kHeight)) {
        std::printf("ERR frame: %zu x %zu, %zu bytes, fmt=%d\n",
                    frame->width, frame->height, frame->len, int(frame->format));
        esp_camera_fb_return(frame);
        return nullptr;
    }
    return frame;
}

bool mount_card()
{
    if (mounted) return true;
    esp_err_t rc = bsp_sdcard_mount();
    mounted = rc == ESP_OK;
    if (!mounted) std::printf("ERR sd mount: %s\n", esp_err_to_name(rc));
    return mounted;
}

void make_path(char *out, size_t size, const char *id, char slot)
{
    std::snprintf(out, size, "%s/%s%c.PGM", BSP_SD_MOUNT_POINT, id, slot);
}

bool path_exists(const char *path)
{
    struct stat info;
    return stat(path, &info) == 0;
}

bool write_pgm(const char *path, const uint8_t *data)
{
    FILE *file = std::fopen(path, "wb");
    if (!file) return false;
    bool ok = std::fprintf(file, "P5\n64 64\n255\n") > 0;
    ok = ok && std::fwrite(data, 1, kPixels, file) == kPixels;
    int rc = std::fclose(file);
    return ok && rc == 0;
}

bool read_pgm(const char *path, uint8_t *dest)
{
    FILE *file = std::fopen(path, "rb");
    if (!file) return false;
    constexpr char header[] = "P5\n64 64\n255\n";
    char buf[sizeof(header)-1];
    bool ok = std::fread(buf, 1, sizeof(buf), file) == sizeof(buf) &&
              std::memcmp(buf, header, sizeof(buf)) == 0 &&
              std::fread(dest, 1, kPixels, file) == kPixels && std::fgetc(file) == EOF;
    std::fclose(file);
    return ok;
}

bool take_patches()
{
    camera_fb_t *frame = take_frame();
    if (!frame) return false;
    for (int i = 0; i < 3; ++i) crop(frame, kRois[i], patches[i]);
    esp_camera_fb_return(frame);
    return true;
}

void stream_hex_row(const uint8_t *row, int width)
{
    constexpr char digits[] = "0123456789abcdef";
    char hex[2*kWidth+1];
    for (int x = 0; x < width; ++x) {
        hex[2*x] = digits[row[x] >> 4];
        hex[2*x+1] = digits[row[x] & 15];
    }
    hex[2*width] = '\0';
    std::puts(hex);
}

int grab(int argc, char **)
{
    if (argc != 1 || !valid_rois()) return 1;
    camera_fb_t *frame = take_frame();
    if (!frame) {
        std::puts("ERR grab: no camera frame");
        return 1;
    }
    for (int i = 0; i < 3; ++i) crop(frame, kRois[i], patches[i]);

    std::printf("FRAME F %d %d\n", kWidth, kHeight);
    uint8_t row[kWidth];
    for (int y = 0; y < kHeight; ++y) {
        for (int x = 0; x < kWidth; ++x) row[x] = gray_pixel(frame, x, y);
        stream_hex_row(row, kWidth);
    }
    esp_camera_fb_return(frame);

    for (int i = 0; i < 3; ++i) {
        std::printf("FRAME %c %d %d\n", 'A'+i, kSide, kSide);
        for (int y = 0; y < kSide; ++y) stream_hex_row(patches[i]+y*kSide, kSide);
    }
    std::puts("GRAB_DONE");
    return 0;
}

int live(int argc, char **)
{
    if (argc != 1 || !valid_rois()) return 1;
    camera_fb_t *frame = take_frame(false);
    if (!frame) {
        std::puts("ERR live: no camera frame");
        return 1;
    }
    uint8_t *jpeg = nullptr;
    size_t size = 0;
    const bool encoded = frame2jpg(frame, 75, &jpeg, &size);
    esp_camera_fb_return(frame);
    if (!encoded) {
        std::puts("ERR live: JPEG conversion failed");
        return 1;
    }

    std::printf("LIVE %u", unsigned(size));
    for (const Roi &roi : kRois) std::printf(" %d %d %d %d", roi.x, roi.y, roi.w, roi.h);
    std::puts("");
    for (size_t offset = 0; offset < size; offset += kWidth) {
        stream_hex_row(jpeg + offset, int(std::min(size - offset, size_t(kWidth))));
    }
    std::free(jpeg);
    std::puts("LIVE_DONE");
    return 0;
}

int preview(int argc, char **argv)
{
    if (argc != 2 || !valid_id(argv[1]) || !mount_card()) return 1;
    char path[64];
    make_path(path, sizeof(path), argv[1], 'F');
    if (path_exists(path)) return 1;
    camera_fb_t *frame = take_frame();
    if (!frame) return 1;
    FILE *file = std::fopen(path, "wb");
    bool ok = file && std::fprintf(file, "P5\n320 240\n255\n") > 0;
    uint8_t row[kWidth];
    for (int y = 0; ok && y < kHeight; ++y) {
        for (int x = 0; x < kWidth; ++x) row[x] = gray_pixel(frame, x, y);
        ok = std::fwrite(row, 1, kWidth, file) == kWidth;
    }
    if (file && std::fclose(file) != 0) ok = false;
    esp_camera_fb_return(frame);
    if (ok) std::printf("SAVED %s\n", path);
    else std::remove(path);
    return ok ? 0 : 1;
}

int snap(int argc, char **argv)
{
    if (argc != 2 || !valid_id(argv[1]) || !mount_card() || !valid_rois()) return 1;
    char paths[3][64];
    for (int i = 0; i < 3; ++i) {
        make_path(paths[i], sizeof(paths[i]), argv[1], char('A'+i));
        if (path_exists(paths[i])) {
            std::printf("ERR file exists: %s\n", paths[i]);
            return 1;
        }
    }
    if (!take_patches()) return 1;
    for (int i = 0; i < 3; ++i) {
        if (!write_pgm(paths[i], patches[i])) {
            for (int j = 0; j <= i; ++j) std::remove(paths[j]);
            return 1;
        }
    }
    std::printf("SAVED %s A B C\n", argv[1]);
    return 0;
}

int unmount(int, char **)
{
    if (!mounted) {
        std::puts("SD_UNMOUNTED");
        return 0;
    }
    esp_err_t rc = bsp_sdcard_unmount();
    if (rc == ESP_OK) {
        mounted = false;
        std::puts("SD_UNMOUNTED");
    }
    return rc == ESP_OK ? 0 : 1;
}

bool read_saved_patches(const char *id)
{
    if (!valid_id(id) || !mount_card()) return false;
    char path[64];
    for (int i = 0; i < 3; ++i) {
        make_path(path, sizeof(path), id, char('A'+i));
        if (!read_pgm(path, patches[i])) {
            std::printf("ERR PGM: %s\n", path);
            return false;
        }
    }
    return true;
}

int fetch(int argc, char **argv)
{
    if (argc != 2 || !read_saved_patches(argv[1])) return 1;
    for (int i = 0; i < 3; ++i) {
        std::printf("FRAME %c %d %d\n", 'A'+i, kSide, kSide);
        for (int y = 0; y < kSide; ++y) stream_hex_row(patches[i]+y*kSide, kSide);
    }
    std::puts("FETCH_DONE");
    return 0;
}

#ifdef PARTS_HAS_MODEL
tflite::MicroInterpreter *model = nullptr;
TfLiteTensor *input = nullptr;
TfLiteTensor *output = nullptr;
bool is_int8 = false;
#ifndef PARTS_SHAPE_PREPROCESS
std::array<int8_t, 256> gray_to_int8{};
#endif

bool init_model()
{
    const tflite::Model *graph = tflite::GetModel(kModel);
    if (graph->version() != TFLITE_SCHEMA_VERSION) return false;
    static tflite::MicroMutableOpResolver<6> resolver;
    if (resolver.AddConv2D() != kTfLiteOk || resolver.AddMaxPool2D() != kTfLiteOk ||
        resolver.AddAveragePool2D() != kTfLiteOk || resolver.AddReshape() != kTfLiteOk ||
        resolver.AddFullyConnected() != kTfLiteOk || resolver.AddSoftmax() != kTfLiteOk) return false;
    uint8_t *arena = static_cast<uint8_t *>(
        heap_caps_aligned_alloc(16, kArenaBytes, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT));
    if (!arena) return false;
    static tflite::MicroInterpreter runner(graph, resolver, arena, kArenaBytes);
    if (runner.AllocateTensors() != kTfLiteOk) return false;
    input = runner.input(0);
    output = runner.output(0);
    if (!input || !output || output->dims->size != 2 ||
        output->dims->data[0] != 1 || output->dims->data[1] != 4 ||
        input->type != output->type) return false;
    is_int8 = input->type == kTfLiteInt8;
#ifdef PARTS_SHAPE_PREPROCESS
    if (!is_int8 || input->dims->size != 2 || input->dims->data[0] != 1 ||
        input->dims->data[1] != tray::kShapeFeatures) return false;
#else
    if (input->dims->size != 4 || input->dims->data[0] != 1 || input->dims->data[1] != kSide ||
        input->dims->data[2] != kSide || input->dims->data[3] != 1) return false;
#endif
    if (is_int8 && (input->params.scale <= 0 || output->params.scale <= 0)) return false;
    if (!is_int8 && input->type != kTfLiteFloat32) return false;
#ifndef PARTS_SHAPE_PREPROCESS
    if (is_int8) {
        gray_to_int8 = tray::gray_quantization_table(input->params.scale, input->params.zero_point);
    }
#endif
    model = &runner;
    std::printf("MODEL %s file=%u arena_reserved=%d arena_used=%u\n",
                is_int8 ? "INT8" : "FP32", unsigned(sizeof(kModel)), kArenaBytes,
                unsigned(runner.arena_used_bytes()));
    std::printf("QUANT in=(%.8f,%d) out=(%.8f,%d)\n",
                input->params.scale, int(input->params.zero_point),
                output->params.scale, int(output->params.zero_point));
#if defined(PARTS_SHAPE_PREPROCESS)
    std::printf("PREPROCESS shape opencv=%s weak_border=%d\n", CV_VERSION, int(kFilterWeakBorder));
#elif defined(PARTS_CONTRAST_PREPROCESS)
    std::puts("PREPROCESS contrast");
#else
    std::puts("PREPROCESS raw");
#endif
    return true;
}

struct Prediction {
    int id;
    float confidence;
    float probabilities[4];
    int raw[4];
    int64_t invoke_us;
};

void prepare_input(const uint8_t *gray)
{
#ifdef PARTS_SHAPE_PREPROCESS
    static_assert(sizeof(kShapeMean) / sizeof(float) == tray::kShapeFeatures);
    static_assert(sizeof(kShapeScale) / sizeof(float) == tray::kShapeFeatures);
    std::array<float, tray::kShapeFeatures> features{};
    tray::describe_shape(gray, features.data(), kFilterWeakBorder);
    for (int i = 0; i < tray::kShapeFeatures; ++i) {
        const float normalized = std::clamp((features[i] - kShapeMean[i]) / kShapeScale[i], -6.f, 6.f);
        const int quantized = int(std::floor(normalized / input->params.scale + .5f)) + input->params.zero_point;
        input->data.int8[i] = static_cast<int8_t>(std::clamp(quantized, -128, 127));
    }
#else
#ifdef PARTS_CONTRAST_PREPROCESS
    static_assert(kPixels == tray::kContrastPixels);
    const auto contrast = tray::gray_contrast_table(gray);
    const auto pixel = [&](int i) { return contrast[gray[i]]; };
#else
    const auto pixel = [&](int i) { return gray[i]; };
#endif
    if (is_int8) {
        for (int i = 0; i < kPixels; ++i) input->data.int8[i] = gray_to_int8[pixel(i)];
    } else {
        for (int i = 0; i < kPixels; ++i) input->data.f[i] = pixel(i) / 255.0f;
    }
#endif
}

bool predict(const uint8_t *gray, Prediction &p)
{
    prepare_input(gray);
    int64_t t0 = esp_timer_get_time();
    if (model->Invoke() != kTfLiteOk) return false;
    p.invoke_us = esp_timer_get_time() - t0;
    p.id = 0;
    for (int i = 0; i < 4; ++i) {
        if (is_int8) {
            p.raw[i] = output->data.int8[i];
            p.probabilities[i] = (p.raw[i] - output->params.zero_point)*output->params.scale;
        } else {
            p.probabilities[i] = output->data.f[i];
        }
        if (p.probabilities[i] > p.probabilities[p.id]) p.id = i;
    }
    p.confidence = p.probabilities[p.id];
    return true;
}

int inspect(int argc, char **)
{
    if (argc != 1 || !model || !valid_rois()) return 1;
    Prediction p[2][3]{};
    int64_t start = esp_timer_get_time();
    for (int i = 0; i < 2; ++i) {
        if (i) vTaskDelay(pdMS_TO_TICKS(kVerifyHoldMs));
        if (!take_patches()) return 1;
        for (int slot = 0; slot < 3; ++slot) if (!predict(patches[slot], p[i][slot])) return 1;
    }
    tray::Slot status[3];
    for (int i = 0; i < 3; ++i) {
        const Prediction &a = p[0][i], &b = p[1][i];
        status[i] = tray::decide(a.id, a.confidence, b.id, b.confidence,
                                 tray::expected[i], kMinConfidence);
    }
    const char *tray_status = tray::whole(status);
    int64_t latency_us = esp_timer_get_time() - start;
    for (int i = 0; i < 3; ++i) {
        const Prediction &a = p[0][i], &b = p[1][i];
        std::printf("SLOT %c expected=%s got=%s status=%s confidence=%.3f\n",
                    char('A'+i), tray::labels[tray::expected[i]],
                    status[i] != tray::Slot::Unknown ? tray::labels[b.id] : "unknown",
                    tray::status_text[static_cast<int>(status[i])], std::min(a.confidence,b.confidence));
    }
    std::printf("TRAY %s latency_us=%lld threshold=%.2f\n", tray_status,
                (long long)latency_us, kMinConfidence);
    return 0;
}

bool load_patches(int argc, char **argv)
{
    return argc == 2 && model && read_saved_patches(argv[1]);
}

#ifdef PARTS_SHAPE_PREPROCESS
int shape_inputs(int argc, char **argv)
{
    if (!load_patches(argc, argv)) return 1;
    for (int i = 0; i < 3; ++i) {
        prepare_input(patches[i]);
        std::printf("SHAPE_INPUT %s%c\n", argv[1], 'A' + i);
        const auto *encoded = reinterpret_cast<const uint8_t *>(input->data.int8);
        for (int offset = 0; offset < tray::kShapeFeatures; offset += kWidth) {
            stream_hex_row(encoded + offset, std::min(kWidth, tray::kShapeFeatures - offset));
        }
    }
    std::puts("SHAPE_INPUT_DONE");
    return 0;
}
#endif

int replay(int argc, char **argv)
{
    if (!load_patches(argc, argv)) return 1;
    for (int i = 0; i < 3; ++i) {
        Prediction p{};
        if (!predict(patches[i], p)) return 1;
        std::printf("REPLAY %s%c top=%s probs=%.5f,%.5f,%.5f,%.5f", argv[1], char('A'+i),
                    tray::labels[p.id], p.probabilities[0], p.probabilities[1],
                    p.probabilities[2], p.probabilities[3]);
        if (is_int8) std::printf(" raw=%d,%d,%d,%d", p.raw[0],p.raw[1],p.raw[2],p.raw[3]);
        std::puts("");
    }
    return 0;
}

int bench(int argc, char **argv)
{
    if (!load_patches(argc, argv)) return 1;
    static int64_t durations[100][4];
    for (int round = -10; round < 100; ++round) {
        Prediction p[3]{};
        int64_t start = esp_timer_get_time();
        for (int i = 0; i < 3; ++i) if (!predict(patches[i], p[i])) return 1;
        int64_t finish = esp_timer_get_time();
        if (round >= 0) {
            for (int i = 0; i < 3; ++i) durations[round][i] = p[i].invoke_us;
            durations[round][3] = finish - start;
        }
        vTaskDelay(1);
    }
    std::puts("BENCH,round,A_us,B_us,C_us,three_roi_us");
    for (int i = 0; i < 100; ++i) {
        std::printf("BENCH,%d,%lld,%lld,%lld,%lld\n", i+1, (long long)durations[i][0],
                    (long long)durations[i][1], (long long)durations[i][2], (long long)durations[i][3]);
    }
    return 0;
}
#endif

void add_cmd(const char *name, const char *help, esp_console_cmd_func_t handler)
{
    esp_console_cmd_t cmd{};
    cmd.command = name;
    cmd.help = help;
    cmd.func = handler;
    ESP_ERROR_CHECK(esp_console_cmd_register(&cmd));
}
}  // namespace

extern "C" void app_main()
{
    esp_err_t rc = bsp_io_expander_init();
    if (rc == ESP_OK) {
        camera_config_t cfg = BSP_CAMERA_DEFAULT_CONFIG;
        cfg.pixel_format = PIXFORMAT_RGB565;
        cfg.frame_size = FRAMESIZE_QVGA;
        cfg.fb_count = 1;
        cfg.grab_mode = CAMERA_GRAB_WHEN_EMPTY;
        cfg.fb_location = CAMERA_FB_IN_PSRAM;
        rc = esp_camera_init(&cfg);
    }
    if (rc == ESP_OK) {
        camera_ready = true;
        for (int i = 0; i < 8; ++i) {
            camera_fb_t *frame = esp_camera_fb_get();
            if (frame) esp_camera_fb_return(frame);
        }
        sensor_t *sensor = esp_camera_sensor_get();
        std::printf("CAMERA QVGA RGB565 PID=0x%02x\n", sensor ? unsigned(sensor->id.PID) : 0);
    } else {
        std::printf("ERR camera init %s\n", esp_err_to_name(rc));
    }
    esp_console_repl_t *repl = nullptr;
    esp_console_repl_config_t config = ESP_CONSOLE_REPL_CONFIG_DEFAULT();
    config.prompt = "tray>";
    config.task_stack_size = 12*1024;
    esp_console_dev_usb_serial_jtag_config_t hw = ESP_CONSOLE_DEV_USB_SERIAL_JTAG_CONFIG_DEFAULT();
    ESP_ERROR_CHECK(esp_console_new_repl_usb_serial_jtag(&hw, &config, &repl));
    esp_console_register_help_command();
    add_cmd("grab", "Send full frame and three ROIs to pc/usb_capture.py", grab);
    add_cmd("live", "Send a color preview frame to pc/camera_gui.py", live);
    add_cmd("preview", "Save full gray frame: preview S00P001", preview);
    add_cmd("snap", "Save all three ROIs: snap S01P001", snap);
    add_cmd("fetch", "Read SD ROIs over USB: fetch S01P001", fetch);
    add_cmd("unmount", "Close the microSD filesystem before power-off", unmount);
#ifdef PARTS_HAS_MODEL
    if (init_model()) {
        add_cmd("inspect", "Check the live tray using two frames", inspect);
        add_cmd("replay", "Show raw scores for saved test ROIs: replay S09P001", replay);
        add_cmd("bench", "Time 100 rounds using saved ROIs: bench S09P001", bench);
#ifdef PARTS_SHAPE_PREPROCESS
        add_cmd("shape_inputs", "Show quantized shape inputs from SD: shape_inputs S09P001", shape_inputs);
#endif
    } else {
        std::puts("ERR model allocation, operator or tensor check failed");
    }
#endif
    std::printf("HEAP internal_free=%u psram_free=%u\n",
                unsigned(heap_caps_get_free_size(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT)),
                unsigned(heap_caps_get_free_size(MALLOC_CAP_SPIRAM)));
    ESP_ERROR_CHECK(esp_console_start_repl(repl));
}

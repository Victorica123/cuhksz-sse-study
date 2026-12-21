#include "tray_rules.h"
#include <cassert>
#include <cstring>

int main()
{
    using namespace tray;
    constexpr float threshold = .80f;
    assert(decide(2, .9f, 2, .9f, 2, threshold) == Slot::Ok);
    assert(decide(0, .9f, 0, .9f, 1, threshold) == Slot::Missing);
    assert(decide(1, .9f, 1, .9f, 2, threshold) == Slot::Wrong);
    assert(decide(1, .9f, 2, .9f, 2, threshold) == Slot::Unknown);
    assert(decide(2, .79f, 2, .9f, 2, threshold) == Slot::Unknown);
    assert(decide(2, threshold, 2, threshold, 2, threshold) == Slot::Ok);
    Slot ok[] = {Slot::Ok, Slot::Ok, Slot::Ok};
    Slot ng[] = {Slot::Ok, Slot::Missing, Slot::Wrong};
    Slot recheck[] = {Slot::Wrong, Slot::Unknown, Slot::Ok};
    assert(std::strcmp(whole(ok), "OK") == 0);
    assert(std::strcmp(whole(ng), "NG") == 0);
    assert(std::strcmp(whole(recheck), "RECHECK") == 0);
    const auto uniform = gray_quantization_table(1 / 255.0f, -128);
    for (int pixel = 0; pixel < 256; ++pixel) {
        assert(uniform[pixel] == pixel - 128);
    }
    for (float scale : {0.0037216456f, 1 / 512.0f, 1 / 128.0f}) {
        const auto table = gray_quantization_table(scale, -128);
        for (int pixel = 0; pixel < 256; ++pixel) {
            const int previous = int(std::lround((pixel / 255.0f) / scale)) - 128;
            assert(table[pixel] == std::clamp(previous, -128, 127));
        }
    }
    assert(quantize_gray(255, 1 / 512.0f, -128) == 127);
}

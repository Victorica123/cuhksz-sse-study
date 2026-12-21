#pragma once

#include <cstdint>

namespace tray {

constexpr int kShapeFeatures = 343;
void describe_shape(const uint8_t *gray, float *features, bool filter_weak_border);

} // namespace tray

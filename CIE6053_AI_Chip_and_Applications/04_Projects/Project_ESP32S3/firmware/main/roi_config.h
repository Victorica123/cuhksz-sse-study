#pragma once

struct Roi {
    int x, y, w, h;
};

// Coordinates are in the 320x240 preview, with the origin at upper left.
constexpr Roi kRois[] = {{54, 89, 64, 74}, {135, 104, 62, 61}, {206, 96, 62, 68}};
constexpr float kMinConfidence = 0.80f;
constexpr int kVerifyHoldMs = 100;

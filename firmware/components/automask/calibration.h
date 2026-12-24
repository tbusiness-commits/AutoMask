// Ratios from lines on the screen: the masks are moved to the 16:9 and 2.39 lines of the test picture and the
// eight positions are kept. Everything else follows from them. Plain C++, tested on a PC.
//
// For a picture of width W, a ratio r leaves bars of W/2 x (9/16 - 1/r) at the top and the bottom. So the position
// of a mask is a straight line in 1/r: two known points on it give every ratio, without knowing W.
#pragma once
#include "motion.h"

namespace automask {

constexpr float WIDE = 16.0f / 9.0f;
// The 2.39 box of web/test.png is 3840 x 1608 pixels (1920 x 804 in HD), the size of most 2.39 films
constexpr float LINE_RATIO = 3840.0f / 1608.0f;
constexpr float bar_share(float ratio) { return 1.0f / WIDE - 1.0f / ratio; }   // both bars together, in picture widths

struct Calibration {
  float wide[CORNERS];    // mm from park where each end is at the 16:9 line
  float scope[CORNERS];   // the same for the 2.39 line

  float at(int corner, float ratio) const {
    return wide[corner] + (scope[corner] - wide[corner]) * bar_share(ratio) / bar_share(LINE_RATIO);
  }
  float travel(int bar) const {   // from line to line, middle of the bar
    return (scope[bar * 2] - wide[bar * 2] + scope[bar * 2 + 1] - wide[bar * 2 + 1]) / 2;
  }
  float width() const { return (travel(0) + travel(1)) / bar_share(LINE_RATIO); }

  // Why these positions can't be right, or nullptr when they are fine
  const char *wrong_wide() const {
    for (float p : wide)
      if (!(p >= 0 && p <= 60)) return "That is too far in for the white 16:9 line";
    return nullptr;
  }
  const char *wrong() const {
    if (const char *w = wrong_wide()) return w;
    for (int c = 0; c < CORNERS; c++) {
      float t = scope[c] - wide[c];
      if (!(t >= 80 && t <= 290)) return "The yellow 2.39 line can't be there. Check which line the masks are at";   // screens of 50 to 200 in
    }
    float b = travel(0), t = travel(1);
    if ((b > t ? b - t : t - b) > 0.08f * (b + t) / 2) return "Top and bottom moved different distances. Check that both are at the yellow line";
    return nullptr;
  }
};

}  // namespace automask

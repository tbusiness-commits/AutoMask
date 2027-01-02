// The guided line set-up: jogging, and the ratios worked out from the two saved lines. Build and run: tests/run.sh
#include "../components/automask/calibration.h"
#include "sim.h"

// A picture of width w whose edges are not quite where the CAD says: shifted, turned a little, one side larger.
struct Picture {
  double w, off[4], grow[2];
  double edge(int c, double r) const { return 7 + off[c] + w / 2 * (9.0 / 16 - 1 / r) * grow[bar_of(c)]; }
};

int main() {
  printf("ratios from two lines\n");
  for (Picture p : {Picture{2519, {0, 0, 0, 0}, {1, 1}}, Picture{2519, {1.5, -0.5, 3, 2}, {1, 1}}, Picture{2470, {4, 4.8, 1, 0.2}, {1.02, 0.98}},
                    Picture{2989, {1, 1, 1, 1}, {1, 1}}, Picture{640, {1, 1.5, 0, 0.5}, {1, 1}}}) {   // the last one is the small test version
    Calibration k;
    for (int c = 0; c < 4; c++) { k.wide[c] = p.edge(c, 16.0 / 9); k.scope[c] = p.edge(c, 3840.0 / 1608); }
    CHECK(k.wrong() == nullptr, "%s", k.wrong());
    for (double r : {1.7778, 1.85, 2.0, 2.2, 2.35, 2.39, 2.76})
      for (int c = 0; c < 4; c++) CHECK(near(k.at(c, r), p.edge(c, r), 0.01), "ratio %.2f corner %d: %.3f, should be %.3f", r, c, k.at(c, r), p.edge(c, r));
    CHECK(near(k.width(), p.w, 0.5), "width %.1f, should be %.0f", k.width(), p.w);
  }
  { // How much a sloppy hand matters: 0.5 mm too far at the yellow line on both masks
    Calibration k; Picture p{2519, {0, 0, 0, 0}, {1, 1}};
    for (int c = 0; c < 4; c++) { k.wide[c] = p.edge(c, 16.0 / 9); k.scope[c] = p.edge(c, 3840.0 / 1608) + 0.5; }
    printf("  0.5 mm off at the 2.39 line: 1.85 is %.2f mm off, 2.39 %.2f, 2.76 %.2f, width %.1f mm\n", k.at(0, 1.85) - p.edge(0, 1.85),
           k.at(0, 2.39) - p.edge(0, 2.39), k.at(0, 2.76) - p.edge(0, 2.76), k.width() - p.w);
    CHECK(k.at(0, 2.76) - p.edge(0, 2.76) < 0.75, "x"); }

  printf("wrong lines are refused\n");
  { Calibration k{}; CHECK(k.wrong(), "all zero, as after Forget");
    for (int c = 0; c < 4; c++) { k.wide[c] = 7; k.scope[c] = 188; } CHECK(!k.wrong(), "good one");
    k.scope[TL] = k.scope[TR] = 160; CHECK(k.wrong(), "top at another line");
    for (float &s : k.scope) s = 20;
    CHECK(k.wrong(), "white line saved twice");
    for (float &s : k.wide) s = 188;
    CHECK(k.wrong_wide(), "yellow line saved as the white one");
    k.wide[0] = NAN; CHECK(k.wrong(), "damaged settings"); }

  printf("the whole procedure on the simulated masking\n");
  { Rig r; Picture p{2495, {1.2, 0.6, 2.4, 3.0}, {1, 1}}; Calibration k;
    r.m.go_to(4, 4); r.until(State::READY); r.ms(50);
    auto line = [&](double ratio, float *save) {
      // As on the page: both ends of a bar together first, then each end by itself
      auto left = [&](int c) { return p.edge(c, ratio) - r.sim.pos[c]; };
      for (int bar = 0; bar < 2; bar++) {
        int a = bar * 2, b = a + 1;
        float both[4]{}; both[a] = both[b] = 0.2f;
        while (std::fmin(left(a), left(b)) > 0.1) {
          CHECK(r.m.jog(both), "bar %d", bar);
          r.ms(std::fmin(left(a), left(b)) > 2 ? 60 : 400);   // quick taps while it is still far away
        }
        for (int c : {a, b})
          while (left(c) > 0.1) {
            float one[4]{}; one[c] = 0.2f;
            CHECK(r.m.jog(one), "corner %d", c);
            r.ms(400);
          }
        for (int c : {a, b}) CHECK(near(left(c), 0, 0.13), "corner %d at %.2f, line at %.2f", c, r.sim.pos[c], p.edge(c, ratio));
      }
      CHECK(r.m.settled(), "x");
      for (int c = 0; c < 4; c++) save[c] = r.m.position(c);
    };
    line(16.0 / 9, k.wide);
    float to[4]; for (int c = 0; c < 4; c++) to[c] = k.wide[c] + 2519 * bar_share(LINE_RATIO) / 2 - 5;
    r.m.go_to(to); r.until(State::READY); r.ms(50);
    line(3840.0 / 1608, k.scope);
    CHECK(k.wrong() == nullptr, "%s", k.wrong());
    printf("  picture is 2495 mm wide, found %.0f\n", k.width());
    CHECK(near(k.width(), 2495, 5), "%.1f", k.width());
    for (double ratio : {1.85, 2.0, 2.2, 2.39}) {
      for (int c = 0; c < 4; c++) to[c] = k.at(c, ratio);
      r.m.go_to(to); r.until(State::READY); r.ms(50);
      for (int c = 0; c < 4; c++) CHECK(near(r.sim.pos[c], p.edge(c, ratio), 0.2), "ratio %.2f corner %d: %.2f, should be %.2f", ratio, c, r.sim.pos[c], p.edge(c, ratio));
    }
    r.m.go_to(0, 0); r.until(State::READY); r.ms(400);
    for (int c = 0; c < 4; c++) CHECK(near(r.sim.pos[c], 0, 0.06), "parks level: %.2f", r.sim.pos[c]);
    CHECK(r.m.state() == State::READY, "%s", state_text(r.m.state())); }

  printf("jogging: limits, taps in a row, stop, not without homing\n");
  { Rig r; float in5[4]{5, 5, 0, 0}, out5[4]{-5, -5, 0, 0}, one[4]{0, 0, 4, 0};
    CHECK(!r.m.jog(in5), "needs homing first"); r.m.go_to(4, 4); CHECK(!r.m.jog(in5), "homing"); r.until(State::READY); r.ms(400);
    for (int i = 0; i < 6; i++) { CHECK(r.m.jog(in5), "tap %d", i); r.ms(35); }
    CHECK(!r.m.settled(), "still moving"); r.until(State::READY); r.ms(200); r.until(State::READY); r.ms(200);
    CHECK(near(r.sim.pos[0], 34, 0.06) && near(r.sim.pos[2], 4, 0.06), "%.2f %.2f", r.sim.pos[0], r.sim.pos[2]);
    CHECK(r.m.jog(one), "x"); r.ms(1000); CHECK(!r.m.jog(one), "8 mm crooked"); CHECK(near(r.sim.pos[2] - r.sim.pos[3], 4, 0.06), "x");
    for (int i = 0; i < 9; i++) { r.m.jog(out5); r.ms(600); } CHECK(near(r.sim.pos[0], 0, 0.06), "soft limit %.2f", r.sim.pos[0]);
    r.m.go_to(180, 180); r.ms(900); r.m.stop(); CHECK(!r.m.jog(in5), "stopping"); r.ms(700);
    double at = r.sim.pos[0]; CHECK(r.m.jog(in5), "after a stop"); r.ms(1000); CHECK(near(r.sim.pos[0], at + 5, 0.06), "%.2f from %.2f", r.sim.pos[0], at); }

  printf("%d checks, %d failed\n", checks, fails);
  return fails ? 1 : 0;
}

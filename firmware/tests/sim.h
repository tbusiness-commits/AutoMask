// A simulated masking for the tests: four corners with bumpers, hall sensors that switch at slightly different
// places, lost steps and obstacles.
#pragma once
#include "../components/automask/motion.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <vector>
using namespace automask;

static int fails = 0, checks = 0;
#define CHECK(c, ...) do { checks++; if (!(c)) { fails++; printf("  FAIL line %d: %s  ", __LINE__, #c); printf(__VA_ARGS__); printf("\n"); } } while (0)

struct Sim : Hal {
  std::deque<Pulse> q;
  int32_t done[4]{};
  double pos[4]{120, 118, 60, 63};                 // real position, mm inward from park
  double on_at[4]{2.3, 2.8, 2.6, 2.4};             // where each sensor switches on; lets go 1.2 mm further
  bool sensor[4]{}, broken[4]{}, stuck[4]{};
  double wall = 1e9;                               // obstacle, mm
  bool on = false;
  double t_us = 0, next_us = 0;
  double last_step[4]{-1e9, -1e9, -1e9, -1e9};
  double min_gap = 1e9, max_err = 0, vmax = 0;
  std::vector<double> gaps;
  bool home_sensor(int c) override { return broken[c] ? false : stuck[c] ? true : sensor[c]; }
  int32_t steps_done(int c) override { return done[c]; }
  void push(const Pulse &p) override { q.push_back(p); }
  void drop_queue() override { q.clear(); next_us = t_us; }
  void motors(bool e) override { on = e; }
  double lead() { double s = 0; for (auto &p : q) s += p.dt_us; return s; }
  void run_until(double t) {
    while (!q.empty() && next_us + q.front().dt_us <= t) {
      Pulse p = q.front(); q.pop_front();
      next_us += p.dt_us; t_us = next_us;
      for (int c = 0; c < 4; c++) if (p.step >> c & 1) {
        int d = (p.dir >> c & 1) ? 1 : -1;
        done[c] += d;
        double n = pos[c] + d / 80.0;
        if (on && n > -2.2 && n < wall) pos[c] = n;
        double gap = t_us - last_step[c];
        if (gap < min_gap) min_gap = gap;
        last_step[c] = t_us;
      }
      for (int c = 0; c < 4; c++) {
        if (pos[c] <= on_at[c]) sensor[c] = true;
        if (pos[c] >= on_at[c] + 1.2) sensor[c] = false;
      }
    }
    t_us = t;
  }
};

struct Rig {
  Sim sim; Motion m{&sim}; double t = 0;
  Rig() { for (int c = 0; c < 4; c++) m.set.home_offset[c] = sim.on_at[c]; m.drivers(true); }
  void ms(int n) { for (int i = 0; i < n; i++) { t += 1000; while (sim.lead() < 40000) m.tick(); sim.run_until(t); } }
  int until(State s, int max = 60000) { int i = 0; for (; i < max && m.state() != s; i++) ms(1); return i; }
};
static bool near(double a, double b, double e) { return std::fabs(a - b) <= e; }

// Runs the motion core against a simulated masking: four corners with bumpers, hall sensors that switch at
// slightly different places, lost steps and obstacles. Build and run: tests/run.sh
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

int main() {
  printf("homing and a move to 2.39\n");
  { Rig r; r.m.go_to(192.2f, 192.2f);
    CHECK(r.m.state() == State::HOMING, "%s", state_text(r.m.state()));
    int n = r.until(State::READY); r.ms(50);
    for (int c = 0; c < 4; c++) CHECK(near(r.sim.pos[c], 192.2, 0.06), "corner %d at %.3f", c, r.sim.pos[c]);
    printf("  from an unknown position: %.1f s\n", n / 1000.0);
    r.m.go_to(0, 0); n = r.until(State::READY); r.ms(400);
    printf("  2.39 to 16:9: %.2f s, shortest pulse gap %.0f us\n", n / 1000.0, r.sim.min_gap);
    CHECK(n > 2000 && n < 2700, "%d ms", n);
    CHECK(r.sim.min_gap > 100, "%.1f", r.sim.min_gap);
    for (int c = 0; c < 4; c++) CHECK(near(r.sim.pos[c], 0, 0.06), "corner %d at %.3f", c, r.sim.pos[c]);
    CHECK(r.m.state() == State::READY && r.m.homed(), "%s", state_text(r.m.state())); }

  printf("top and bottom to different places, both ends of a bar stay level\n");
  { Rig r; r.m.home(); r.until(State::READY); r.ms(400); r.m.go_to(150, 40); double worst = 0;
    while (r.m.state() == State::MOVING) { r.ms(1); worst = std::fmax(worst, std::fabs(r.sim.pos[0] - r.sim.pos[1])); }
    r.ms(50); CHECK(worst < 0.1, "%.3f", worst);
    CHECK(near(r.sim.pos[BL], 150, 0.06) && near(r.sim.pos[TR], 40, 0.06), "%.2f %.2f", r.sim.pos[0], r.sim.pos[3]); }

  printf("new target and stop in the middle of a move\n");
  { Rig r; r.m.home(); r.until(State::READY); r.ms(400); r.m.go_to(190, 190); r.ms(900);
    double prev = r.sim.pos[0]; double jump = 0, pv = 0; r.m.go_to(50, 50);
    for (int i = 0; i < 6000; i += 5) { r.ms(5); double v = (r.sim.pos[0] - prev) / 0.005; if (i) jump = std::fmax(jump, std::fabs(v - pv)); pv = v; prev = r.sim.pos[0]; }
    CHECK(near(r.sim.pos[0], 50, 0.06), "%.2f", r.sim.pos[0]); CHECK(jump < 8, "speed jump %.1f mm/s", jump);
    r.m.go_to(190, 190); r.ms(700); r.m.stop(); r.ms(600); double p = r.sim.pos[2]; r.ms(500);
    CHECK(r.m.state() == State::READY && p == r.sim.pos[2] && p > 55 && p < 185, "%s %.1f", state_text(r.m.state()), p);
    r.m.go_to(0, 0); r.until(State::READY); r.ms(300); CHECK(near(r.sim.pos[2], 0, 0.06), "%.2f", r.sim.pos[2]); }

  printf("start parked on the sensors, on the bumpers, and past the sensors' switching point\n");
  for (double at : {0.0, -2.0, 2.9, 4.5, 250.0}) { Rig r; for (int c = 0; c < 4; c++) { r.sim.pos[c] = at; r.sim.sensor[c] = at < 2.5; }
    r.m.go_to(100, 100); r.until(State::READY); r.ms(50);
    for (int c = 0; c < 4; c++) CHECK(near(r.sim.pos[c], 100, 0.06), "start %.1f corner %d at %.3f", at, c, r.sim.pos[c]); }

  printf("bar starts crooked: 8 mm gets squared, 25 mm is refused\n");
  { Rig r; r.sim.pos[0] = 60; r.sim.pos[1] = 68; r.m.home(); r.until(State::READY); r.ms(50); CHECK(near(r.sim.pos[0], r.sim.pos[1], 0.06), "%.2f %.2f", r.sim.pos[0], r.sim.pos[1]); }
  { Rig r; r.sim.pos[0] = 60; r.sim.pos[1] = 85; r.m.home(); r.until(State::FAULT); CHECK(r.m.fault() == Fault::BAR_CROOKED && r.m.fault_corner() == BR, "%s", fault_text(r.m.fault())); }

  printf("sensor missing, sensor stuck\n");
  { Rig r; r.sim.pos[2] = r.sim.pos[3] = 5; r.sim.broken[2] = r.sim.broken[3] = true; r.m.home(); r.until(State::FAULT); CHECK(r.m.fault() == Fault::SENSOR_NOT_FOUND, "%s", fault_text(r.m.fault())); }
  { Rig r; r.sim.stuck[1] = true; r.m.home(); r.until(State::FAULT); CHECK(r.m.fault() == Fault::SENSOR_STUCK && r.m.fault_corner() == 1, "%s %d", fault_text(r.m.fault()), r.m.fault_corner()); }

  printf("blocked: stops, backs off, homes on the next command\n");
  { Rig r; r.m.home(); r.until(State::READY); r.ms(400); r.sim.wall = 100; r.m.go_to(190, 190); while (r.sim.pos[0] < 99.9) r.ms(1); r.ms(20);
    r.m.blocked(BL); r.until(State::FAULT); r.ms(50); CHECK(r.m.fault() == Fault::BLOCKED, "%s", fault_text(r.m.fault()));
    CHECK(r.sim.pos[0] < 90 && r.sim.pos[0] > 80, "%.1f", r.sim.pos[0]); r.sim.wall = 1e9;
    r.m.go_to(190, 190); CHECK(r.m.state() == State::HOMING, "%s", state_text(r.m.state())); r.until(State::READY); r.ms(50); CHECK(near(r.sim.pos[0], 190, 0.06), "%.2f", r.sim.pos[0]); }

  printf("lost steps are found at the next park\n");
  { Rig r; r.m.home(); r.until(State::READY); r.ms(400); r.sim.wall = 150; r.m.go_to(190, 190); r.until(State::READY); r.ms(50); r.sim.wall = 1e9;
    for (int c = 0; c < 4; c++) r.sim.pos[c] += 47;   // 40 mm out one way, 7 the other: real position is off
    r.m.go_to(0, 0); r.until(State::READY); r.until(State::HOMING, 2000); CHECK(r.m.state() == State::HOMING, "%s", state_text(r.m.state()));
    r.until(State::READY); r.ms(400); for (int c = 0; c < 4; c++) CHECK(near(r.sim.pos[c], 0, 0.06), "%.2f", r.sim.pos[c]); }

  printf("motors go off after a while at 16:9 and wake up again\n");
  { Rig r; r.m.set.rest_after_ms = 3000; r.m.home(); r.until(State::RESTING); r.ms(400); CHECK(!r.sim.on, "motors on"); CHECK(near(r.sim.pos[0], -1.9, 0.06), "%.2f", r.sim.pos[0]);
    r.m.go_to(100, 100); int n = r.until(State::READY); r.ms(50); printf("  wake, home and move to 100 mm: %.1f s\n", n / 1000.0); CHECK(near(r.sim.pos[0], 100, 0.06), "%.2f", r.sim.pos[0]);
    r.ms(5000); CHECK(r.m.state() == State::READY && r.sim.on, "must hold while masked"); }

  printf("nudge, drivers, limits, command while homing\n");
  { Rig r; double p = r.sim.pos[1]; r.m.nudge(BR, 5); r.until(State::UNHOMED); r.ms(50); CHECK(near(r.sim.pos[1] - p, 5, 0.03) && r.sim.pos[0] == 120, "%.2f", r.sim.pos[1] - p);
    r.m.nudge(BR, 5); r.ms(250); r.m.go_to(80, 80); r.until(State::READY); r.ms(50); CHECK(near(r.sim.pos[1], 80, 0.06), "%.2f", r.sim.pos[1]);
    r.m.go_to(9999, -50); r.until(State::READY); r.ms(50); CHECK(near(r.sim.pos[0], 290, 0.06) && near(r.sim.pos[2], 0, 0.06), "%.1f %.1f", r.sim.pos[0], r.sim.pos[2]);
    r.m.go_to(100, 100); r.ms(500); r.m.drivers(false); CHECK(r.m.state() == State::OFF && !r.sim.on && r.m.fault() == Fault::DRIVER, "x"); r.m.go_to(5, 5); CHECK(r.m.state() == State::OFF, "x");
    r.m.drivers(true); CHECK(r.m.state() == State::UNHOMED && !r.m.homed(), "x");
    r.m.go_to(30, 30); r.ms(800); r.m.go_to(60, 60); r.until(State::READY); r.ms(50); CHECK(near(r.sim.pos[0], 60, 0.06), "%.2f", r.sim.pos[0]);
    r.m.home(); r.ms(700); r.m.stop(); r.ms(50); p = r.sim.pos[0]; r.ms(500); CHECK(r.m.state() == State::UNHOMED && p == r.sim.pos[0], "x"); }

  printf("levelling one end while the mask is out\n");
  { Rig r; r.m.go_to(100, 100); r.until(State::READY); r.ms(50); r.m.set_home_offset(TL, r.m.set.home_offset[TL] - 1.5f); r.until(State::READY); r.ms(50);
    CHECK(near(r.sim.pos[TL], 101.5, 0.06) && near(r.sim.pos[TR], 100, 0.06), "%.2f %.2f", r.sim.pos[2], r.sim.pos[3]); }

  printf("%d checks, %d failed\n", checks, fails);
  return fails ? 1 : 0;
}

#include "motion.h"
#include <cmath>
#include <algorithm>

namespace automask {

static constexpr float STOP_TIME = 0.25f;      // s, smooth stop
static constexpr float JOG_ACCEL = 200.0f;     // mm/s2 while homing
static constexpr float RETREAT = 15.0f;        // mm, back off after hitting something
static constexpr float RETREAT_SPEED = 20.0f;
static constexpr float CLEAR_MAX = 15.0f;      // a sensor must let go within this
static constexpr float CLEAR_EXTRA = 2.0f;
static constexpr float CROOKED_MAX = 15.0f;    // one end finds its sensor this much before the other
static constexpr float SKEW_MAX = 5.0f;        // jogging may set one end of a bar this much ahead of the other
static constexpr uint32_t ENABLE_WAIT = 200;   // ms, StealthChop measures the motor at standstill
static constexpr uint32_t PARK_CHECK_WAIT = 150;

const char *state_text(State s) {
  switch (s) {
    case State::OFF: return "Drivers off";
    case State::UNHOMED: return "Needs homing";
    case State::HOMING: return "Homing";
    case State::READY: return "Ready";
    case State::MOVING: return "Moving";
    case State::FAULT: return "Fault";
    case State::RESTING: return "Resting, motors off";
  }
  return "";
}

const char *fault_text(Fault f) {
  switch (f) {
    case Fault::NONE: return "";
    case Fault::SENSOR_NOT_FOUND: return "home sensor not found";
    case Fault::SENSOR_STUCK: return "home sensor stays on";
    case Fault::BAR_CROOKED: return "other end reached its sensor much earlier";
    case Fault::BLOCKED: return "something blocked the mask";
    case Fault::PARK_CHECK: return "not at its sensor when parked";
    case Fault::DRIVER: return "motor driver problem";
  }
  return "";
}

// ---------------------------------------------------------------- pulses

// Send the pulses that take every motor from plan_ to target over the next ms. The speed hardly changes within
// 1 ms, so each pulse is placed on a straight line between the two.
void Motion::emit_(const double *target) {
  struct Item { float t; uint8_t bit; };
  Item items[CORNERS * 32];
  int n = 0;
  uint8_t dir = 0;
  for (int c = 0; c < CORNERS; c++) {
    double a = plan_[c], b = target[c];
    bool in = b > a;
    if (in) dir |= 1 << c;
    while (n < (int) (sizeof(items) / sizeof(items[0]))) {
      // The motor steps when the plan passes the half way point to the next whole step.
      double edge = in ? sent_[c] + 0.5 : sent_[c] - 0.5;
      if (in ? b < edge : (a == b || b > edge)) break;
      double f = (edge - a) / (b - a);
      items[n++] = {(float) (std::min(1.0, std::max(0.0, f)) * TICK_US), (uint8_t) (1 << c)};
      sent_[c] += in ? 1 : -1;
    }
    plan_[c] = b;
  }
  std::sort(items, items + n, [](const Item &x, const Item &y) { return x.t < y.t; });
  uint32_t last = 0;
  for (int i = 0; i < n;) {
    uint8_t bits = items[i].bit;
    float t = items[i].t;
    int j = i + 1;
    // Pulses within 3 us of each other go out together
    while (j < n && items[j].t - t < 3.0f && !(bits & items[j].bit)) bits |= items[j++].bit;
    uint32_t at = (uint32_t) t;
    hal_->push({(uint16_t) (at - last), bits, dir});
    last = at;
    i = j;
  }
  hal_->push({(uint16_t) (TICK_US - last), 0, dir});   // keeps the queue on time, also when nothing moves
}

// After drop_queue(): carry on from where the motors really are.
void Motion::sync_plan_() {
  for (int c = 0; c < CORNERS; c++) {
    sent_[c] = hal_->steps_done(c);
    plan_[c] = sent_[c];
    jog_v_[c] = jog_target_v_[c] = 0;
  }
}

// ---------------------------------------------------------------- coordinated moves

void Motion::start_move_(const double *target, float speed) {
  float len = 0;
  for (int c = 0; c < CORNERS; c++) {
    from_[c] = plan_[c];
    dist_[c] = target[c] - plan_[c];
    len = std::max(len, (float) (std::fabs(dist_[c]) / set.steps_per_mm));
  }
  // The speed follows a smooth S up to v over ta, and the same back down. Peak acceleration = 1.5 v / ta.
  float a = std::max(10.0f, set.accel);
  float v = std::max(1.0f, speed);
  if (1.5f * v * v / a > len) v = std::sqrt(len * a / 1.5f);   // too short to reach full speed
  move_len_ = len;
  move_v_ = std::max(v, 0.01f);
  move_ta_ = 1.5f * move_v_ / a;
  move_time_ = len > 0 ? len / move_v_ + move_ta_ : 0;
  move_t_ = 0;
  rate_ = 1;
  stopping_ = false;
  cruise_ = false;
}

static float ramp_dist(float t, float ta, float v) {   // distance covered t into the speed ramp
  float u = t / ta;
  return v * ta * (u * u * u - 0.5f * u * u * u * u);
}

bool Motion::run_move_(double *out) {
  if (stopping_) rate_ = std::max(0.0f, rate_ - DT / STOP_TIME);
  move_t_ += DT * rate_;
  float t = move_t_, s;
  bool done = t >= move_time_;
  cruise_ = !done && !stopping_ && move_v_ > 0.6f * set.speed && t > move_ta_ + 0.05f && t < move_time_ - move_ta_;
  if (done)
    s = move_len_;
  else if (t < move_ta_)
    s = ramp_dist(t, move_ta_, move_v_);
  else if (t < move_time_ - move_ta_)
    s = move_v_ * (t - move_ta_ / 2);
  else
    s = move_len_ - ramp_dist(move_time_ - t, move_ta_, move_v_);
  double f = move_len_ > 0 ? (double) s / move_len_ : 1.0;
  for (int c = 0; c < CORNERS; c++) out[c] = done ? from_[c] + dist_[c] : from_[c] + dist_[c] * f;
  return done || (stopping_ && rate_ <= 0);
}

// ---------------------------------------------------------------- homing

// Each corner runs at its own speed. Returns true when all stand still.
bool Motion::run_jog_(double *out) {
  bool still = true;
  for (int c = 0; c < CORNERS; c++) {
    float d = jog_target_v_[c] - jog_v_[c], m = JOG_ACCEL * DT;
    jog_v_[c] += std::min(m, std::max(-m, d));
    if (jog_v_[c] != 0) still = false;
    out[c] = plan_[c] + (double) jog_v_[c] * DT * set.steps_per_mm;
  }
  return still;
}

void Motion::read_sensors_() {
  for (int c = 0; c < CORNERS; c++) {
    bool now = hal_->home_sensor(c);
    if (now == sens_[c]) {
      sens_count_[c] = 0;
      continue;
    }
    if (sens_count_[c]++ == 0) sens_first_[c] = hal_->steps_done(c);
    if (sens_count_[c] >= 4) {
      sens_[c] = now;
      sens_edge_[c] = sens_first_[c];   // where it first changed, not where we became sure
      sens_count_[c] = 0;
    }
  }
}

void Motion::start_homing_() {
  homed_ = false;
  state_ = State::HOMING;
  phase_ = Phase::ENABLE;
  wait_ms_ = ENABLE_WAIT;
  hal_->motors(true);
  for (int c = 0; c < CORNERS; c++) jog_target_v_[c] = 0;
}

void Motion::homing_(double *out) {
  bool still = run_jog_(out);
  auto next = [&](Phase p) {
    phase_ = p;
    for (int c = 0; c < CORNERS; c++) {
      phase_from_[c] = plan_[c];
      phase_done_[c] = false;
    }
  };
  auto moved = [&](int c) { return (float) ((plan_[c] - phase_from_[c]) / set.steps_per_mm); };

  switch (phase_) {
    case Phase::ENABLE:
      next(Phase::CLEAR);
      break;

    case Phase::CLEAR:
    case Phase::BACK_OFF: {
      // Move inward until the sensor lets go, both ends of a bar together. A bar that is clear stays put.
      bool all = true;
      for (int c = 0; c < CORNERS; c++) {
        int o = other_end(c);
        if (!phase_done_[c]) {
          float since_off = (float) ((plan_[c] - sens_edge_[c]) / set.steps_per_mm);
          float since_off_o = (float) ((plan_[o] - sens_edge_[o]) / set.steps_per_mm);
          bool started = moved(c) > 0.01f;
          bool clear = !sens_[c] && !sens_[o] &&
                       (started ? std::min(since_off, since_off_o) > CLEAR_EXTRA || moved(c) > CLEAR_MAX : true);
          if (clear) {
            phase_done_[c] = true;
          } else if (moved(c) > CLEAR_MAX) {
            fail_(Fault::SENSOR_STUCK, sens_[c] ? c : o);
            return;
          }
        }
        jog_target_v_[c] = phase_done_[c] ? 0 : set.seek_speed / 2;
        all = all && phase_done_[c];
      }
      if (all && still) next(phase_ == Phase::CLEAR ? Phase::SEEK : Phase::TOUCH);
      break;
    }

    case Phase::SEEK:
    case Phase::TOUCH: {
      float v = phase_ == Phase::SEEK ? set.seek_speed : set.touch_speed;
      float limit = phase_ == Phase::SEEK ? set.max_travel + 20.0f : CLEAR_MAX * 2;
      bool all = true;
      for (int c = 0; c < CORNERS; c++) {
        if (sens_[c]) phase_done_[c] = true;
        jog_target_v_[c] = phase_done_[c] ? 0 : -v;
        all = all && phase_done_[c];
      }
      for (int c = 0; c < CORNERS; c++) {
        if (phase_done_[c]) continue;
        if (-moved(c) > limit) {
          fail_(Fault::SENSOR_NOT_FOUND, c);
          return;
        }
        int o = other_end(c);
        if (phase_done_[o] && moved(o) - moved(c) > CROOKED_MAX) {
          fail_(Fault::BAR_CROOKED, c);
          return;
        }
      }
      if (all && still) {
        if (phase_ == Phase::SEEK) {
          next(Phase::BACK_OFF);
        } else {
          for (int c = 0; c < CORNERS; c++) zero_[c] = sens_edge_[c] - (double) set.home_offset[c] * set.steps_per_mm;
          next(Phase::SETTLE);
        }
      }
      break;
    }

    case Phase::SETTLE:
      homed_ = true;
      if (!pending_)
        for (float &w : want_) w = 0;
      pending_ = false;
      begin_targets_(set.speed);
      break;
  }
}

// ---------------------------------------------------------------- commands

void Motion::fail_(Fault f, int corner) {
  fault_ = f;
  fault_corner_ = corner;
  state_ = State::FAULT;
  homed_ = false;
  pending_ = false;
  want_home_ = false;
  // Soft stop is not needed: at homing speed the queue holds well under 1 mm
  hal_->drop_queue();
  sync_plan_();
}

void Motion::begin_targets_(float speed) {
  double t[CORNERS];
  for (int c = 0; c < CORNERS; c++) {
    float mm = std::min(set.max_travel, std::max(0.0f, want_[c]));
    t[c] = to_steps_(c, mm);
  }
  to_park_ = std::all_of(want_, want_ + CORNERS, [](float w) { return w <= 0; });
  to_rest_ = retreat_ = nudge_ = false;
  checked_park_ = false;
  start_move_(t, speed);
  state_ = State::MOVING;
}

void Motion::go_to(float bottom_mm, float top_mm) {
  const float mm[CORNERS] = {bottom_mm, bottom_mm, top_mm, top_mm};
  go_to(mm);
}

void Motion::go_to(const float *mm) {
  if (state_ == State::OFF) return;
  // The same command twice: already on the way
  if (state_ == State::MOVING && homed_ && !stopping_ && !to_rest_ && std::equal(mm, mm + CORNERS, want_)) return;
  std::copy(mm, mm + CORNERS, want_);
  fault_ = Fault::NONE;
  fault_corner_ = -1;
  rehomes_ = 0;
  idle_ms_ = 0;
  if (state_ == State::MOVING) {   // stop smoothly first; tick() then carries on to the new target
    pending_ = true;
    if (!retreat_) stopping_ = true;
    return;
  }
  if (state_ == State::HOMING) {
    pending_ = true;
    return;
  }
  if (homed_ && state_ == State::READY) {
    begin_targets_(set.speed);
    return;
  }
  pending_ = true;
  start_homing_();
}

bool Motion::jog(const float *mm) {
  // From where it stands, or from where it is already going. Not while it is coming to a stop for good.
  bool under_way = state_ == State::MOVING && !retreat_ && !nudge_ && !to_rest_ && (!stopping_ || pending_);
  if (!homed_ || want_home_ || (state_ != State::READY && !under_way)) return false;
  float to[CORNERS];
  for (int c = 0; c < CORNERS; c++) {
    float from = under_way || pending_ ? want_[c] : position(c);
    to[c] = std::min(set.max_travel, std::max(0.0f, from + mm[c]));
  }
  if (std::fabs(to[BL] - to[BR]) > SKEW_MAX || std::fabs(to[TL] - to[TR]) > SKEW_MAX) return false;
  go_to(to);
  return true;
}

void Motion::home() {
  if (state_ == State::OFF || state_ == State::HOMING) return;
  for (float &w : want_) w = 0;
  fault_ = Fault::NONE;
  fault_corner_ = -1;
  rehomes_ = 0;
  idle_ms_ = 0;
  if (state_ == State::MOVING) {
    pending_ = true;
    want_home_ = true;
    stopping_ = true;
    return;
  }
  pending_ = true;
  start_homing_();
}

void Motion::stop() {
  pending_ = false;
  want_home_ = false;
  if (state_ == State::MOVING && !retreat_) stopping_ = true;
  if (state_ == State::HOMING) {
    hal_->drop_queue();
    sync_plan_();
    state_ = State::UNHOMED;
  }
}

void Motion::nudge(int corner, float mm) {
  if (corner < 0 || corner >= CORNERS || state_ == State::OFF || busy()) return;
  hal_->motors(true);
  wait_ms_ = ENABLE_WAIT;
  double t[CORNERS];
  for (int c = 0; c < CORNERS; c++) t[c] = plan_[c];
  t[corner] += (double) std::min(10.0f, std::max(-10.0f, mm)) * set.steps_per_mm;
  homed_ = false;
  fault_ = Fault::NONE;
  fault_corner_ = -1;
  start_move_(t, 10.0f);
  nudge_ = true;
  to_park_ = to_rest_ = retreat_ = pending_ = false;
  state_ = State::MOVING;
}

void Motion::blocked(int corner) {
  if (state_ != State::MOVING || retreat_ || nudge_) return;
  hal_->drop_queue();
  sync_plan_();
  double t[CORNERS];
  float longest = 0;
  for (int c = 0; c < CORNERS; c++) longest = std::max(longest, (float) (std::fabs(plan_[c] - from_[c]) / set.steps_per_mm));
  double f = longest > 0 ? std::min(1.0f, RETREAT / longest) : 0;
  for (int c = 0; c < CORNERS; c++) t[c] = plan_[c] + (from_[c] - plan_[c]) * f;
  start_move_(t, RETREAT_SPEED);
  retreat_ = true;
  pending_ = false;
  want_home_ = false;
  homed_ = false;
  fault_ = Fault::BLOCKED;
  fault_corner_ = corner;
}

void Motion::set_home_offset(int corner, float mm) {
  float change = mm - set.home_offset[corner];
  if (change == 0) return;
  set.home_offset[corner] = mm;
  if (!homed_) return;
  zero_[corner] -= (double) change * set.steps_per_mm;
  if (state_ == State::READY) begin_targets_(20.0f);   // take that end to its new place
}

void Motion::drivers(bool ok) {
  if (ok) {
    if (state_ == State::OFF || fault_ == Fault::DRIVER) {
      fault_ = Fault::NONE;
      fault_corner_ = -1;
      state_ = State::UNHOMED;
      homed_ = false;
    }
    return;
  }
  hal_->drop_queue();
  sync_plan_();
  hal_->motors(false);
  homed_ = false;
  pending_ = false;
  want_home_ = false;
  if (state_ != State::OFF) fault_ = Fault::DRIVER;
  state_ = State::OFF;
}

// ---------------------------------------------------------------- 1 ms

void Motion::tick() {
  read_sensors_();
  double out[CORNERS];
  for (int c = 0; c < CORNERS; c++) out[c] = plan_[c];

  if (wait_ms_ > 0) {
    wait_ms_--;
  } else if (state_ == State::HOMING) {
    homing_(out);
    if (state_ != State::HOMING)   // it ended or failed: this ms stands still
      for (int c = 0; c < CORNERS; c++) out[c] = plan_[c];
  } else if (state_ == State::MOVING) {
    if (run_move_(out)) {
      bool cut_short = stopping_;
      stopping_ = cruise_ = false;
      if (retreat_) {
        retreat_ = false;
        state_ = State::FAULT;
      } else if (nudge_) {
        nudge_ = false;
        state_ = State::UNHOMED;
      } else if (to_rest_ && !cut_short) {
        state_ = State::RESTING;
        homed_ = false;
        wait_ms_ = PARK_CHECK_WAIT;    // let the queue run dry before the motors go off
      } else {
        state_ = State::READY;
        idle_ms_ = 0;
        checked_park_ = cut_short || !to_park_;
        if (pending_) wait_ms_ = 20;
      }
      // A new target came in while a move without a valid zero was running
      if ((pending_ || want_home_) && !homed_ && state_ != State::RESTING) {
        want_home_ = false;
        pending_ = true;
        fault_ = Fault::NONE;
        fault_corner_ = -1;
        start_homing_();
      }
    }
  } else if (state_ == State::READY) {
    idle_ms_++;
    if (want_home_) {
      want_home_ = false;
      start_homing_();
    } else if (pending_) {
      pending_ = false;
      begin_targets_(set.speed);
    } else if (!checked_park_ && idle_ms_ >= PARK_CHECK_WAIT) {
      // Parked: every magnet has to be at its sensor. If not, steps were lost somewhere. Home once more.
      checked_park_ = true;
      int bad = -1;
      for (int c = 0; c < CORNERS; c++)
        if (!sens_[c]) bad = c;
      if (bad >= 0) {
        if (rehomes_++ == 0)
          start_homing_();
        else
          fail_(Fault::PARK_CHECK, bad);
      }
    } else if (checked_park_ && to_park_ && set.rest_after_ms && idle_ms_ >= set.rest_after_ms &&
               std::fabs(position(BL)) < 0.1f && std::fabs(position(TL)) < 0.1f) {
      double t[CORNERS];
      for (int c = 0; c < CORNERS; c++) t[c] = to_steps_(c, -set.rest_drop);
      start_move_(t, 2.0f);
      to_rest_ = true;
      state_ = State::MOVING;
    }
  } else if (state_ == State::RESTING) {
    hal_->motors(false);
  }
  emit_(out);
}

}  // namespace automask

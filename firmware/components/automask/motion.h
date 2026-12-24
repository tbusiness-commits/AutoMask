// Motion core for the masking: plans moves, homes the four corners and turns both into step pulses.
// Plain C++ with no ESP32 or ESPHome code in it, so tests/test_motion.cpp can run it on a PC.
//
// Units: mm and s. Position 0 is parked at 16:9; positive is toward the middle of the picture.
#pragma once
#include <cstdint>
#include <cstddef>

namespace automask {

// Corners, left and right as seen from the seats.
enum Corner : uint8_t { BL = 0, BR = 1, TL = 2, TR = 3 };
constexpr int CORNERS = 4;
constexpr int bar_of(int corner) { return corner >> 1; }     // 0 = bottom bar, 1 = top bar
constexpr int other_end(int corner) { return corner ^ 1; }   // the other end of the same bar

// One entry of the pulse queue: wait dt_us after the previous entry, then step the motors in `step`
// (bit n = corner n) in the direction given by `dir` (bit set = inward).
struct Pulse {
  uint16_t dt_us;
  uint8_t step;
  uint8_t dir;
};

// What the core needs from the hardware.
class Hal {
 public:
  virtual ~Hal() = default;
  virtual bool home_sensor(int corner) = 0;     // true = magnet at the sensor
  virtual int32_t steps_done(int corner) = 0;   // steps really sent to the motor so far (+ = inward)
  virtual void push(const Pulse &p) = 0;        // add to the pulse queue
  virtual void drop_queue() = 0;                // drop everything still queued, at once
  virtual void motors(bool on) = 0;             // enable line of all four drivers
};

struct Settings {
  float steps_per_mm = 80.0f;     // 200 steps x 16 microsteps / 40 mm per turn (20T GT2)
  float max_travel = 290.0f;      // soft limit; the track has 293
  float speed = 100.0f;           // mm/s
  float accel = 300.0f;           // mm/s2, peak
  float seek_speed = 20.0f;       // looking for the sensors
  float touch_speed = 4.0f;       // second, exact pass
  float rest_drop = 1.9f;         // before the motors switch off, the bars settle this far outward onto the bumpers
  uint32_t rest_after_ms = 600000;  // motors off after this long at 16:9. 0 = never
  float home_offset[CORNERS] = {2.5f, 2.5f, 2.5f, 2.5f};  // where each sensor switches, mm inward from park
};

enum class State : uint8_t { OFF, UNHOMED, HOMING, READY, MOVING, FAULT, RESTING };
enum class Fault : uint8_t { NONE, SENSOR_NOT_FOUND, SENSOR_STUCK, BAR_CROOKED, BLOCKED, PARK_CHECK, DRIVER };

const char *state_text(State s);
const char *fault_text(Fault f);

class Motion {
 public:
  explicit Motion(Hal *hal) : hal_(hal) {}

  Settings set;

  // Plan the next 1 ms of motion. Call it often enough to stay a few ms ahead of the pulse queue.
  void tick();

  // ---- commands ----
  void go_to(const float *mm);                 // one place per corner. Homes first if needed
  void go_to(float bottom_mm, float top_mm);
  bool jog(const float *mm);                   // move on from here by this much. Needs a valid home
  void home();                                 // home, then stay parked
  void stop();                                 // smooth stop, stay there
  void nudge(int corner, float mm);            // set-up only: move one motor a little, no homing needed
  void blocked(int corner);                    // a motor hit something: stop now and back off
  void set_home_offset(int corner, float mm);  // takes effect at once, also while a mask is out
  void drivers(bool ok);                       // drivers answer and are set up (false = fault, motors off)

  // ---- status ----
  State state() const { return state_; }
  Fault fault() const { return fault_; }
  int fault_corner() const { return fault_corner_; }
  bool homed() const { return homed_; }
  bool settled() const { return state_ == State::READY && homed_ && !pending_ && !want_home_; }
  bool cruising() const { return state_ == State::MOVING && !retreat_ && !nudge_ && cruise_; }
  float position(int corner) const { return to_mm_(corner, plan_[corner]); }
  bool busy() const { return state_ == State::HOMING || state_ == State::MOVING; }

 protected:
  static constexpr float DT = 0.001f;
  static constexpr uint32_t TICK_US = 1000;

  enum class Phase : uint8_t { ENABLE, CLEAR, SEEK, BACK_OFF, TOUCH, SETTLE };

  float to_mm_(int c, double steps) const { return (float) ((steps - zero_[c]) / set.steps_per_mm); }
  double to_steps_(int c, float mm) const { return zero_[c] + (double) mm * set.steps_per_mm; }
  void emit_(const double *target);
  void sync_plan_();
  void read_sensors_();
  void start_move_(const double *target_steps, float speed);
  bool run_move_(double *out);
  bool run_jog_(double *out);
  void start_homing_();
  void homing_(double *out);
  void fail_(Fault f, int corner);
  void begin_targets_(float speed);

  Hal *hal_;
  State state_{State::OFF};
  Fault fault_{Fault::NONE};
  int fault_corner_{-1};
  bool homed_{false};
  uint32_t wait_ms_{0};       // hold still this long (drivers settling)
  uint32_t idle_ms_{0};

  // planned position in microsteps
  double plan_[CORNERS]{};
  int32_t sent_[CORNERS]{};   // whole steps handed to the queue
  double zero_[CORNERS]{};    // microstep count at park

  // coordinated move: every corner starts and stops together
  double from_[CORNERS]{}, dist_[CORNERS]{};
  float move_len_{0}, move_v_{0}, move_ta_{0}, move_t_{0}, move_time_{0};
  float rate_{1};             // 1 = running, ramps to 0 on a stop
  bool stopping_{false}, cruise_{false}, retreat_{false}, nudge_{false}, to_park_{false}, to_rest_{false};
  bool checked_park_{false};
  uint8_t rehomes_{0};

  // independent moves while homing
  float jog_v_[CORNERS]{}, jog_target_v_[CORNERS]{};

  // sensors
  uint8_t sens_count_[CORNERS]{};
  bool sens_[CORNERS]{};
  int32_t sens_edge_[CORNERS]{};   // steps_done when the sensor last changed
  int32_t sens_first_[CORNERS]{};

  // homing
  Phase phase_{Phase::ENABLE};
  double phase_from_[CORNERS]{};
  bool phase_done_[CORNERS]{};

  bool pending_{false};
  bool want_home_{false};
  float want_[CORNERS]{};
};

}  // namespace automask

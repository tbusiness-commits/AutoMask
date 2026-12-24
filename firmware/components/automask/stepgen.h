// Sends the pulse queue to the drivers from a hardware timer, so Wi-Fi and the web page can't disturb the motion.
#pragma once
#include "motion.h"
#include "driver/gptimer.h"
#include "freertos/FreeRTOS.h"

namespace automask {

class StepGen {
 public:
  bool begin(const uint8_t *step_pins, const uint8_t *dir_pins, uint8_t invert_mask, int enable_pin);
  void push(const Pulse &p);
  void flush();
  void motors(bool on);
  int32_t steps_done(int c) const { return done_[c]; }
  uint32_t queued_us() const { return queued_us_; }
  bool has_room() const { return ((head_ - tail_) & (SIZE - 1)) < SIZE - 160; }
  void watchdog();                 // restarts the timer should it ever miss its alarm
  uint32_t underruns() const { return underruns_; }

 protected:
  static constexpr uint32_t SIZE = 2048;
  static bool on_alarm_(gptimer_handle_t timer, const gptimer_alarm_event_data_t *ev, void *arg);
  void run_(uint64_t now);

  Pulse q_[SIZE];
  volatile uint32_t head_{0}, tail_{0};
  volatile uint32_t queued_us_{0};
  volatile int32_t done_[CORNERS]{};
  volatile uint32_t underruns_{0};
  uint64_t due_{0};
  bool dry_{true};
  uint32_t step_lo_[16], step_hi_[16], dir_lo_[16], dir_hi_[16];   // GPIO bits for every combination of corners
  uint32_t step_all_lo_{0}, step_all_hi_{0}, dir_all_lo_{0}, dir_all_hi_{0};
  uint8_t invert_{0};
  int enable_pin_{-1};
  gptimer_handle_t timer_{nullptr};
  portMUX_TYPE mux_ = portMUX_INITIALIZER_UNLOCKED;
};

}  // namespace automask

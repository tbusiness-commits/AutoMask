#include "stepgen.h"
#include "driver/gpio.h"
#include "esp_attr.h"
#include "esp_rom_sys.h"
#include "soc/gpio_struct.h"

namespace automask {

static void add_bit(int pin, uint32_t &lo, uint32_t &hi) {
  if (pin < 32)
    lo |= 1UL << pin;
  else
    hi |= 1UL << (pin - 32);
}

bool StepGen::begin(const uint8_t *step_pins, const uint8_t *dir_pins, uint8_t invert_mask, int enable_pin) {
  invert_ = invert_mask;
  enable_pin_ = enable_pin;
  gpio_set_level((gpio_num_t) enable_pin, 1);   // off (active low)
  gpio_reset_pin((gpio_num_t) enable_pin);
  gpio_set_level((gpio_num_t) enable_pin, 1);
  gpio_set_direction((gpio_num_t) enable_pin, GPIO_MODE_OUTPUT);
  for (int m = 0; m < 16; m++) {
    step_lo_[m] = step_hi_[m] = dir_lo_[m] = dir_hi_[m] = 0;
    for (int c = 0; c < CORNERS; c++) {
      if (!(m >> c & 1)) continue;
      add_bit(step_pins[c], step_lo_[m], step_hi_[m]);
      add_bit(dir_pins[c], dir_lo_[m], dir_hi_[m]);
    }
  }
  step_all_lo_ = step_lo_[15];
  step_all_hi_ = step_hi_[15];
  dir_all_lo_ = dir_lo_[15];
  dir_all_hi_ = dir_hi_[15];
  for (int c = 0; c < CORNERS; c++) {
    for (int pin : {(int) step_pins[c], (int) dir_pins[c]}) {
      gpio_reset_pin((gpio_num_t) pin);
      gpio_set_level((gpio_num_t) pin, 0);
      gpio_set_direction((gpio_num_t) pin, GPIO_MODE_OUTPUT);
    }
  }
  gptimer_config_t cfg = {};
  cfg.clk_src = GPTIMER_CLK_SRC_DEFAULT;
  cfg.direction = GPTIMER_COUNT_UP;
  cfg.resolution_hz = 1000000;
  cfg.intr_priority = 3;
  if (gptimer_new_timer(&cfg, &timer_) != ESP_OK) return false;
  gptimer_event_callbacks_t cb = {};
  cb.on_alarm = on_alarm_;
  if (gptimer_register_event_callbacks(timer_, &cb, this) != ESP_OK) return false;
  if (gptimer_enable(timer_) != ESP_OK || gptimer_start(timer_) != ESP_OK) return false;
  gptimer_alarm_config_t a = {};
  a.alarm_count = 1000;
  due_ = 1000;
  return gptimer_set_alarm_action(timer_, &a) == ESP_OK;
}

void StepGen::motors(bool on) { gpio_set_level((gpio_num_t) enable_pin_, on ? 0 : 1); }

void StepGen::push(const Pulse &p) {
  portENTER_CRITICAL(&mux_);
  uint32_t next = (head_ + 1) & (SIZE - 1);
  if (next != tail_) {
    q_[head_] = p;
    head_ = next;
    queued_us_ = queued_us_ + p.dt_us;
  }
  portEXIT_CRITICAL(&mux_);
}

void StepGen::flush() {
  portENTER_CRITICAL(&mux_);
  tail_ = head_;
  queued_us_ = 0;
  portEXIT_CRITICAL(&mux_);
}

void StepGen::watchdog() {
  uint64_t now = 0;
  gptimer_get_raw_count(timer_, &now);
  portENTER_CRITICAL(&mux_);
  bool late = now > due_ + 2000;
  if (late) due_ = now + 50;
  portEXIT_CRITICAL(&mux_);
  if (late) {
    gptimer_alarm_config_t a = {};
    a.alarm_count = now + 50;
    gptimer_set_alarm_action(timer_, &a);
  }
}

bool IRAM_ATTR StepGen::on_alarm_(gptimer_handle_t timer, const gptimer_alarm_event_data_t *ev, void *arg) {
  (void) timer;
  static_cast<StepGen *>(arg)->run_(ev->count_value);
  return false;
}

// due_ is when the next look at the queue is owed. While dry_ is false, that is the moment q_[tail_] goes out.
void IRAM_ATTR StepGen::run_(uint64_t now) {
  portENTER_CRITICAL_ISR(&mux_);
  for (int guard = 0; guard < 64; guard++) {
    if (!dry_ && tail_ != head_) {
      Pulse p = q_[tail_];
      tail_ = (tail_ + 1) & (SIZE - 1);
      queued_us_ = queued_us_ - p.dt_us;
      if (p.step) {
        uint8_t d = (p.dir ^ invert_) & 15;
        GPIO.out_w1ts = dir_lo_[d];
        GPIO.out_w1tc = dir_all_lo_ & ~dir_lo_[d];
        GPIO.out1_w1ts.val = dir_hi_[d];
        GPIO.out1_w1tc.val = dir_all_hi_ & ~dir_hi_[d];
        GPIO.out_w1ts = step_lo_[p.step];
        GPIO.out1_w1ts.val = step_hi_[p.step];
        for (int c = 0; c < CORNERS; c++)
          if (p.step >> c & 1) done_[c] = done_[c] + ((p.dir >> c & 1) ? 1 : -1);
        esp_rom_delay_us(1);
        GPIO.out_w1tc = step_all_lo_;
        GPIO.out1_w1tc.val = step_all_hi_;
      }
    }
    if (tail_ == head_) {      // nothing to do: look again soon
      if (!dry_) underruns_ = underruns_ + 1;
      dry_ = true;
      due_ = now + 500;
      break;
    }
    if (dry_) due_ = now;      // start again from here
    dry_ = false;
    due_ += q_[tail_].dt_us;
    gptimer_get_raw_count(timer_, &now);
    if (due_ > now + 4) break;
  }
  gptimer_alarm_config_t a;
  a.alarm_count = due_;
  a.reload_count = 0;
  a.flags.auto_reload_on_alarm = 0;
  gptimer_get_raw_count(timer_, &now);
  if (a.alarm_count < now + 4) a.alarm_count = now + 4;
  gptimer_set_alarm_action(timer_, &a);
  portEXIT_CRITICAL_ISR(&mux_);
}

}  // namespace automask

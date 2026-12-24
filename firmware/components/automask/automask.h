#pragma once
#include "calibration.h"
#include "motion.h"
#include "stepgen.h"
#include "tmc2209.h"
#include "esphome/core/automation.h"
#include "esphome/core/component.h"
#include "esphome/core/preferences.h"
#include "esphome/components/uart/uart.h"
#include "esphome/components/web_server_base/web_server_base.h"
#include "freertos/semphr.h"
#include <string>

namespace esphome::automask_component {

using namespace ::automask;

class AutoMask final : public Component, public uart::UARTDevice, public AsyncWebHandler, public Hal {
 public:
  // The lock has to exist before setup(): saved settings are restored earlier than that
  AutoMask() : lock_(xSemaphoreCreateMutexStatic(&lock_mem_)) {}

  // ---- from the YAML ----
  void set_corner(int c, uint8_t step, uint8_t dir, bool inverted, uint8_t sensor, uint8_t address, float run, float hold) {
    step_[c] = step;
    dir_[c] = dir;
    if (inverted) invert_ |= 1 << c;
    sensor_[c] = sensor;
    addr_[c] = address;
    run_[c] = run;
    hold_[c] = hold;
  }
  void set_enable_pin(uint8_t pin) { enable_pin_ = pin; }
  void set_rsense(float r) { rsense_ = r; }
  void set_screen(float w, float park_gap) {
    width_ = w;
    park_gap_ = park_gap;
  }
  void set_limits(float max_travel, float rest_min) {
    motion_.set.max_travel = max_travel;
    motion_.set.rest_after_ms = (uint32_t) (rest_min * 60000);
  }
  void set_web_base(web_server_base::WebServerBase *b) { web_ = b; }
  void set_page(const uint8_t *data, size_t len) {
    page_ = data;
    page_len_ = len;
  }
  void set_test_picture(const uint8_t *data, size_t len) {
    picture_ = data;
    picture_len_ = len;
  }
  Trigger<> *on_change() { return &change_; }
  Trigger<> *on_lines_saved() { return &lines_saved_; }

  // ---- commands (web page, Home Assistant) ----
  void select(const std::string &option);        // "16:9", "2.39" ... or "Custom"
  void set_ratio(float ratio);                   // any ratio, 1.78 to 2.76
  void set_custom_ratio(float ratio);            // the slider; moves only while "Custom" is selected
  void home();
  void stop();
  void nudge(int corner);

  // ---- ratios from the lines of the test picture ----
  void lines_start();                            // go close to the 16:9 line
  void lines_jog(int corners, float mm);         // corners: bit n = corner n
  void lines_save();                             // this is the line; go on to the next one, or finish
  void lines_cancel();
  void lines_forget();                           // back to the screen size of the YAML file

  // ---- settings ----
  void set_speed(float mm_s);
  void set_trim(int bar, float mm);              // + = further into the picture
  void set_overlap(float mm);                    // how far a mask goes past the edge of the film's picture
  void set_level(int corner, float mm);          // + = that end further into the picture
  void set_stall_level(int level) { stall_level_ = level; }
  void set_home_at_boot(bool on) { home_at_boot_ = on; }

  // ---- status ----
  std::string status();
  std::string option() const { return option_; }
  float ratio() const { return ratio_; }
  float bar_inset(int bar);                      // mm the bar covers of the picture, 0 when parked
  std::string picture_size();
  bool moving() { return shown_.busy; }
  bool problem() { return shown_.fault != Fault::NONE || !driver_note_.empty(); }
  int load(int corner) const { return low_load_[corner]; }

  // ---- ESPHome ----
  void setup() override;
  void loop() override;
  void dump_config() override;
  void on_shutdown() override;
  float get_setup_priority() const override { return setup_priority::WIFI; }   // before web_server adds its page

  // ---- web ----
  bool canHandle(AsyncWebServerRequest *request) const override;
  void handleRequest(AsyncWebServerRequest *request) override;

  // ---- Hal, called from the motion task ----
  bool home_sensor(int c) override;
  int32_t steps_done(int c) override { return gen_.steps_done(c); }
  void push(const Pulse &p) override { gen_.push(p); }
  void drop_queue() override { gen_.flush(); }
  void motors(bool on) override { gen_.motors(on); }

 protected:
  static void task_(void *arg);
  float target_mm_(int corner) const;
  std::string lines_json_();
  void apply_(bool only_if_out = false);
  bool write_(int c, uint8_t reg, uint32_t value);
  bool read_(int c, uint8_t reg, uint32_t *value);
  bool configure_(int c);
  void check_driver_(int c);
  void drivers_failed_(int c, const char *why);
  template<typename F> void locked_(F &&f) {
    xSemaphoreTake(lock_, portMAX_DELAY);
    f();
    xSemaphoreGive(lock_);
  }

  struct Snap {
    State state{State::OFF};
    Fault fault{Fault::NONE};
    int corner{-1};
    bool busy{false}, cruising{false};
    float pos[CORNERS]{};
    bool operator==(const Snap &o) const {
      if (state != o.state || fault != o.fault || corner != o.corner || busy != o.busy) return false;
      for (int c = 0; c < CORNERS; c++)
        if ((int) (pos[c] * 2) != (int) (o.pos[c] * 2)) return false;
      return true;
    }
  };

  Motion motion_{this};
  StepGen gen_;
  StaticSemaphore_t lock_mem_;
  SemaphoreHandle_t lock_;
  Snap snap_, shown_;
  uint32_t shown_at_{0};
  Trigger<> change_, lines_saved_;
  web_server_base::WebServerBase *web_{nullptr};
  const uint8_t *page_{nullptr};
  size_t page_len_{0};
  const uint8_t *picture_{nullptr};
  size_t picture_len_{0};

  uint8_t step_[CORNERS]{}, dir_[CORNERS]{}, sensor_[CORNERS]{}, addr_[CORNERS]{}, invert_{0}, enable_pin_{0};
  float run_[CORNERS]{}, hold_[CORNERS]{};
  float rsense_{0.11f};
  float width_{0}, park_gap_{7}, overlap_{3.5};

  Calibration lines_{}, new_lines_{};
  bool lines_set_{false};
  uint8_t lines_step_{0};                        // 0 = not busy with it, 1 = at the 16:9 line, 2 = at the 2.39 line
  const char *lines_note_{""};
  ESPPreferenceObject lines_store_;

  std::string option_;
  float ratio_{0}, custom_{2.39f};
  float trim_[2]{}, level_[CORNERS]{};
  int stall_level_{0};
  bool home_at_boot_{false}, booted_{false};

  bool drivers_ok_{false};
  std::string driver_note_;
  uint32_t next_check_{2000};
  int check_corner_{0};
  uint8_t misses_[CORNERS]{}, low_count_[CORNERS]{};
  int low_load_[CORNERS]{};
  bool was_cruising_{false}, note_changed_{false};
};

}  // namespace esphome::automask_component

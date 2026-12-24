#include "automask.h"
#include "esphome/core/application.h"
#include "esphome/core/hal.h"
#include "esphome/core/log.h"
#include "driver/gpio.h"
#include "freertos/task.h"
#include <cmath>
#include <cstdlib>
#include <cstring>
#ifdef USE_CAPTIVE_PORTAL
#include "esphome/components/captive_portal/captive_portal.h"
#endif

namespace esphome::automask_component {

static const char *const TAG = "automask";
static const char *const CORNER_NAME[CORNERS] = {"bottom left", "bottom right", "top left", "top right"};
static constexpr uint32_t LEAD_US = 40000;   // motion planned ahead: covers the pauses when settings are saved to flash
static constexpr float SENSOR_AT = 2.5f;     // mm inward from park where the hall sensors switch (EST from the CAD model)
static constexpr float SHORT_WIDE = 3.0f, SHORT_SCOPE = 5.0f;   // mm the masks stop before the place where a line should be

// ---------------------------------------------------------------- start

void AutoMask::setup() {
  lines_store_ = global_preferences->make_preference<Calibration>(fnv1_hash("automask_lines_1"));
  lines_set_ = lines_store_.load(&lines_) && lines_.wrong() == nullptr;
  for (int c = 0; c < CORNERS; c++) {
    auto pin = (gpio_num_t) sensor_[c];
    gpio_reset_pin(pin);
    gpio_set_direction(pin, GPIO_MODE_INPUT);
    if (sensor_[c] < 34) gpio_pullup_en(pin);   // 34 to 39 have no pull-up inside: the board has one
  }
  if (!gen_.begin(step_, dir_, invert_, enable_pin_)) {
    ESP_LOGE(TAG, "No hardware timer free");
    this->mark_failed();
    return;
  }
  xTaskCreatePinnedToCore(task_, "motion", 4096, this, 18, nullptr, 1);
  web_->init();
  web_->add_handler(this);
}

void AutoMask::task_(void *arg) {
  auto *self = static_cast<AutoMask *>(arg);
  TickType_t wake = xTaskGetTickCount();
  while (true) {
    self->locked_([self]() {
      while (self->gen_.queued_us() < LEAD_US && self->gen_.has_room()) self->motion_.tick();
      Snap &s = self->snap_;
      s.state = self->motion_.state();
      s.fault = self->motion_.fault();
      s.corner = self->motion_.fault_corner();
      s.busy = self->motion_.busy();
      s.cruising = self->motion_.cruising();
      for (int c = 0; c < CORNERS; c++) s.pos[c] = self->motion_.position(c);
    });
    self->gen_.watchdog();
    if (xTaskDelayUntil(&wake, 1) == pdFALSE) wake = xTaskGetTickCount();
  }
}

bool AutoMask::home_sensor(int c) { return gpio_get_level((gpio_num_t) sensor_[c]) == 0; }   // A3144 pulls low at the magnet

void AutoMask::on_shutdown() {
  locked_([this]() { motion_.stop(); });
  delay(400);   // let a move end smoothly before a restart
}

void AutoMask::dump_config() {
  ESP_LOGCONFIG(TAG, "AutoMask: picture %s", this->picture_size().c_str());
  for (int c = 0; c < CORNERS; c++)
    ESP_LOGCONFIG(TAG, "  %s: step GPIO%u, dir GPIO%u%s, sensor GPIO%u, driver address %u, %.2f A run, %.2f A hold",
                  CORNER_NAME[c], step_[c], dir_[c], (invert_ >> c & 1) ? " (inverted)" : "", sensor_[c], addr_[c], run_[c],
                  hold_[c]);
}

// ---------------------------------------------------------------- commands

float AutoMask::target_mm_(int corner) const {
  if (ratio_ <= WIDE + 0.005f) return 0;   // 16:9 or narrower: parked out of sight
  float edge = lines_set_ ? lines_.at(corner, ratio_) : park_gap_ + width_ * bar_share(ratio_) / 2;
  return edge + overlap_ + trim_[bar_of(corner)];
}

void AutoMask::apply_(bool only_if_out) {
  if (only_if_out && (ratio_ <= WIDE + 0.005f || lines_step_)) return;
  float mm[CORNERS];
  for (int c = 0; c < CORNERS; c++) mm[c] = target_mm_(c);
  locked_([&]() {
    if (only_if_out && !motion_.homed()) return;
    motion_.go_to(mm);
  });
}

void AutoMask::set_ratio(float r) {
  if (!(r >= 1.0f && r <= 2.8f)) {
    ESP_LOGW(TAG, "Ratio %.2f is out of range", r);
    return;
  }
  ratio_ = r;
  lines_step_ = 0;   // choosing a ratio ends the line set-up
  ESP_LOGI(TAG, "Going to %.2f", r);
  apply_();
}

void AutoMask::select(const std::string &option) {
  option_ = option;
  if (option == "Custom")
    set_ratio(custom_);
  else if (option == "16:9")
    set_ratio(WIDE);
  else
    set_ratio((float) atof(option.c_str()));
}

void AutoMask::set_custom_ratio(float r) {
  custom_ = r;
  if (option_ == "Custom") set_ratio(r);
}

void AutoMask::home() {
  option_ = "16:9";
  ratio_ = WIDE;
  lines_step_ = 0;
  locked_([this]() { motion_.home(); });
}

void AutoMask::stop() {
  locked_([this]() { motion_.stop(); });
}

void AutoMask::nudge(int c) {
  locked_([&]() { motion_.nudge(c, 5.0f); });
}

void AutoMask::set_speed(float v) {
  locked_([&]() { motion_.set.speed = std::min(120.0f, std::max(10.0f, v)); });
}

void AutoMask::set_trim(int bar, float mm) {
  if (trim_[bar] == mm) return;
  trim_[bar] = mm;
  apply_(true);
}

void AutoMask::set_overlap(float mm) {
  if (overlap_ == mm) return;
  overlap_ = mm;
  apply_(true);
}

void AutoMask::set_level(int c, float mm) {
  level_[c] = mm;
  // The sensor is taken to sit further out, so the same number of mm lands further in
  locked_([&]() { motion_.set_home_offset(c, SENSOR_AT - mm); });
}

// ---------------------------------------------------------------- ratios from the lines of the test picture

void AutoMask::lines_start() {
  float mm[CORNERS];
  for (int c = 0; c < CORNERS; c++) mm[c] = std::max(0.0f, (lines_set_ ? lines_.wide[c] : park_gap_) - SHORT_WIDE);
  lines_note_ = "";
  lines_step_ = 1;
  locked_([&]() { motion_.go_to(mm); });
}

void AutoMask::lines_jog(int corners, float mm) {
  if (!lines_step_ || !std::isfinite(mm)) return;
  mm = std::min(10.0f, std::max(-10.0f, mm));
  float by[CORNERS];
  for (int c = 0; c < CORNERS; c++) by[c] = (corners >> c & 1) ? mm : 0;
  bool ok = false;
  locked_([&]() { ok = motion_.jog(by); });
  lines_note_ = ok ? "" : "That move is not possible now. One end can be 5 mm ahead of the other at most";
}

void AutoMask::lines_save() {
  if (!lines_step_) return;
  bool still = false;
  float at[CORNERS];
  locked_([&]() {
    still = motion_.settled();
    for (int c = 0; c < CORNERS; c++) at[c] = motion_.position(c);
  });
  if (!still) {
    lines_note_ = "Wait until the masks stand still, then save again";
    return;
  }
  if (lines_step_ == 1) {
    std::copy(at, at + CORNERS, new_lines_.wide);
    if (const char *w = new_lines_.wrong_wide()) {
      lines_note_ = w;
      return;
    }
    float mm[CORNERS];
    for (int c = 0; c < CORNERS; c++)
      mm[c] = at[c] - SHORT_SCOPE + (lines_set_ ? lines_.scope[c] - lines_.wide[c] : width_ * bar_share(LINE_RATIO) / 2);
    lines_note_ = "";
    lines_step_ = 2;
    locked_([&]() { motion_.go_to(mm); });
    return;
  }
  std::copy(at, at + CORNERS, new_lines_.scope);
  if (const char *w = new_lines_.wrong()) {
    lines_note_ = w;
    return;
  }
  lines_ = new_lines_;
  lines_set_ = true;
  if (!lines_store_.save(&lines_) || !global_preferences->sync()) ESP_LOGE(TAG, "The lines could not be stored");
  ESP_LOGI(TAG, "Lines saved. Picture %s", this->picture_size().c_str());
  lines_note_ = "";
  lines_saved_.trigger();   // the YAML sets the trims back to 0
  note_changed_ = true;
  this->select("2.39");
}

void AutoMask::lines_cancel() {
  if (!lines_step_) return;
  lines_note_ = "";
  this->select("16:9");
}

void AutoMask::lines_forget() {
  lines_set_ = false;
  Calibration none{};       // fails wrong(), so it is not used after a restart either
  lines_store_.save(&none);
  global_preferences->sync();
  lines_note_ = "";
  note_changed_ = true;
  apply_(true);
}

// ---------------------------------------------------------------- status

std::string AutoMask::picture_size() {
  float w = lines_set_ ? lines_.width() : width_;
  char s[80];
  snprintf(s, sizeof(s), "%.1f in, %.0f x %.0f mm (%s)", w / 25.4f / 0.8716f, w, w / WIDE,
           lines_set_ ? "from the lines" : "typed in");
  return s;
}

std::string AutoMask::lines_json_() {
  bool still = false;
  float p[CORNERS];
  locked_([&]() {
    still = motion_.settled();
    for (int c = 0; c < CORNERS; c++) p[c] = motion_.position(c);
  });
  char s[256];
  snprintf(s, sizeof(s), R"({"step":%d,"set":%s,"still":%s,"at":[%.1f,%.1f,%.1f,%.1f],"note":"%s"})", lines_step_,
           lines_set_ ? "true" : "false", still ? "true" : "false", p[0], p[1], p[2], p[3], lines_note_);
  return s;
}

float AutoMask::bar_inset(int bar) {
  int l = bar * 2, r = l + 1;
  float edge = lines_set_ ? (lines_.wide[l] + lines_.wide[r]) / 2 : park_gap_;
  float mm = (shown_.pos[l] + shown_.pos[r]) / 2 - edge;
  return mm < 0 ? 0 : mm;
}

std::string AutoMask::status() {
  const Snap &s = shown_;
  if (s.state == State::OFF) return driver_note_.empty() ? "Starting" : driver_note_;
  if (s.fault != Fault::NONE) {
    std::string t = "Stopped: ";
    t += fault_text(s.fault);
    if (s.corner >= 0) t += std::string(", ") + CORNER_NAME[s.corner];
    return t;
  }
  return state_text(s.state);
}

// ---------------------------------------------------------------- drivers

bool AutoMask::read_(int c, uint8_t reg, uint32_t *value) {
  uint8_t msg[4], buf[128];   // room for the echo of everything we just wrote
  size_t n = 0;
  uint8_t b;
  while (this->available() && this->read_byte(&b)) {
  }
  tmc::read_msg(msg, addr_[c], reg);
  this->write_array(msg, 4);
  this->flush();
  uint32_t start = millis();
  while (millis() - start < 15) {
    while (n < sizeof(buf) && this->available() && this->read_byte(&b)) buf[n++] = b;
    if (tmc::parse_reply(buf, n, reg, value)) return true;
    delay(1);
  }
  return false;
}

bool AutoMask::write_(int c, uint8_t reg, uint32_t value) {
  uint8_t msg[8];
  tmc::write_msg(msg, addr_[c], reg, value);
  this->write_array(msg, 8);
  this->flush();
  return true;
}

bool AutoMask::configure_(int c) {
  uint32_t before, after, id;
  // SENDDELAY 2: needed when several drivers share the wire
  write_(c, tmc::NODECONF, 0x200);
  if (!read_(c, tmc::IOIN, &id) || (id >> 24) != 0x21) return false;
  if (!read_(c, tmc::IFCNT, &before)) return false;
  tmc::Current i = tmc::current(run_[c], hold_[c], rsense_);
  write_(c, tmc::GCONF, 0x1C0);                    // StealthChop, UART instead of the PDN pin, microsteps from the register
  write_(c, tmc::CHOPCONF, 0x14010053 | (i.vsense ? 1UL << 17 : 0));   // 16 microsteps, smoothed to 256
  write_(c, tmc::PWMCONF, 0xC10D0024);             // automatic StealthChop tuning, 35 kHz
  write_(c, tmc::TPWMTHRS, 0);                     // stay in StealthChop at any speed
  write_(c, tmc::TPOWERDOWN, 20);
  write_(c, tmc::IHOLD_IRUN, 8UL << 16 | (uint32_t) i.irun << 8 | i.ihold);
  write_(c, tmc::GSTAT, 7);                        // clear the "was reset" flag
  if (!read_(c, tmc::IFCNT, &after)) return false;
  return (uint8_t) (after - before) == 7;          // the driver counts every write it understood
}

void AutoMask::drivers_failed_(int c, const char *why) {
  driver_note_ = std::string("Driver ") + CORNER_NAME[c] + ": " + why;
  note_changed_ = true;
  ESP_LOGE(TAG, "%s", driver_note_.c_str());
  drivers_ok_ = false;
  locked_([this]() { motion_.drivers(false); });
}

void AutoMask::check_driver_(int c) {
  uint32_t gstat, status;
  if (!read_(c, tmc::GSTAT, &gstat) || !read_(c, tmc::DRV_STATUS, &status)) {
    if (++misses_[c] >= 3) drivers_failed_(c, "no answer. Is the 24 V on?");
    return;
  }
  misses_[c] = 0;
  if (gstat & 1)
    drivers_failed_(c, "lost its 24 V for a moment");
  else if (status & 0x02)
    drivers_failed_(c, "too hot");
  else if (status & 0x3C)
    drivers_failed_(c, "short circuit in the motor wires");
}

// ---------------------------------------------------------------- loop

void AutoMask::loop() {
  uint32_t now = millis();
  Snap s;
  locked_([&]() { s = snap_; });

  if (!drivers_ok_ && (int32_t) (now - next_check_) >= 0) {
    next_check_ = now + 5000;
    int bad = -1;
    for (int c = 0; c < CORNERS && bad < 0; c++)
      if (!configure_(c)) bad = c;
    if (bad >= 0) {
      driver_note_ = std::string("Driver ") + CORNER_NAME[bad] + ": no answer. Is the 24 V on?";
      note_changed_ = true;
      ESP_LOGW(TAG, "%s", driver_note_.c_str());
    } else {
      ESP_LOGI(TAG, "All four drivers are set up");
      drivers_ok_ = true;
      driver_note_.clear();
      for (auto &m : misses_) m = 0;
      locked_([this]() { motion_.drivers(true); });
      if (home_at_boot_ && !booted_) this->home();
      booted_ = true;
    }
  } else if (drivers_ok_ && s.cruising) {
    if (!was_cruising_)
      for (int c = 0; c < CORNERS; c++) {
        low_load_[c] = 1023;
        low_count_[c] = 0;
      }
    for (int c = 0; c < CORNERS; c++) {
      uint32_t sg;
      if (!read_(c, tmc::SG_RESULT, &sg)) continue;
      sg &= 0x3FF;
      low_load_[c] = std::min(low_load_[c], (int) sg);
      low_count_[c] = (int) sg < stall_level_ ? low_count_[c] + 1 : 0;
      if (stall_level_ > 0 && low_count_[c] >= 2) {
        ESP_LOGW(TAG, "Blocked at %s (load reading %u)", CORNER_NAME[c], (unsigned) sg);
        locked_([&]() { motion_.blocked(c); });
        break;
      }
    }
  } else if (drivers_ok_ && !s.busy && (int32_t) (now - next_check_) >= 0) {
    next_check_ = now + 1000;
    check_driver_(check_corner_);
    check_corner_ = (check_corner_ + 1) % CORNERS;
  }
  if (was_cruising_ && !s.cruising)
    ESP_LOGI(TAG, "Lowest load readings: %d %d %d %d, step queue ran dry %u times", low_load_[0], low_load_[1], low_load_[2],
             low_load_[3], (unsigned) gen_.underruns());
  was_cruising_ = s.cruising;

  if (lines_step_) {
    // A stop while homing, a fault or a driver problem: the masks no longer know where they are
    bool lost = false;
    locked_([&]() { lost = !motion_.busy() && motion_.state() != State::READY; });
    if (lost) {
      lines_step_ = 0;
      lines_note_ = "The masks lost their place, nothing was saved. Start again";
    }
  }

  bool big = s.state != shown_.state || s.fault != shown_.fault || s.busy != shown_.busy || note_changed_;
  note_changed_ = false;
  if (big || (!(s == shown_) && now - shown_at_ >= 200)) {
    if (s.state != shown_.state) ESP_LOGI(TAG, "%s", this->status().c_str());
    shown_ = s;
    shown_at_ = now;
    change_.trigger();
  }
}

// ---------------------------------------------------------------- web page

bool AutoMask::canHandle(AsyncWebServerRequest *request) const {
#ifdef USE_CAPTIVE_PORTAL
  // While the Wi-Fi set-up page is up, "/" belongs to it
  if (captive_portal::global_captive_portal != nullptr && captive_portal::global_captive_portal->is_active()) return false;
#endif
  char buf[AsyncWebServerRequest::URL_BUF_SIZE];
  auto url = request->url_to(buf);
  if (request->method() == HTTP_POST) return url == "/lines";
  return request->method() == HTTP_GET && (url == "/" || url == "/lines" || url == "/test.png");
}

void AutoMask::handleRequest(AsyncWebServerRequest *request) {
  char buf[AsyncWebServerRequest::URL_BUF_SIZE];
  auto url = request->url_to(buf);
  if (request->method() == HTTP_POST) {
    // This runs in the web server's task, so hand the work to the main loop
    std::string what = request->arg("do");
    if (what == "start") {
      this->defer([this]() { this->lines_start(); });
    } else if (what == "save") {
      this->defer([this]() { this->lines_save(); });
    } else if (what == "cancel") {
      this->defer([this]() { this->lines_cancel(); });
    } else if (what == "forget") {
      this->defer([this]() { this->lines_forget(); });
    } else if (what == "jog") {
      int corners = atoi(request->arg("corners").c_str());
      float mm = (float) atof(request->arg("mm").c_str());
      this->defer([this, corners, mm]() { this->lines_jog(corners, mm); });
    } else {
      request->send(400);
      return;
    }
    request->send(200);
    return;
  }
  if (url == "/lines") {
    request->send(200, "application/json", this->lines_json_().c_str());
    return;
  }
  if (url == "/test.png") {
    request->send(request->beginResponse(200, "image/png", picture_, picture_len_));
    return;
  }
  auto *r = request->beginResponse(200, "text/html; charset=utf-8", page_, page_len_);
  r->addHeader("Content-Encoding", "gzip");
  request->send(r);
}

}  // namespace esphome::automask_component

#include "tmc2209.h"
#include <cmath>

namespace automask::tmc {

uint8_t crc(const uint8_t *d, size_t n) {
  uint8_t c = 0;
  for (size_t i = 0; i < n; i++) {
    uint8_t b = d[i];
    for (int j = 0; j < 8; j++) {
      c = ((c >> 7) ^ (b & 1)) ? (uint8_t) ((c << 1) ^ 0x07) : (uint8_t) (c << 1);
      b >>= 1;
    }
  }
  return c;
}

void write_msg(uint8_t *o, uint8_t addr, uint8_t reg, uint32_t v) {
  o[0] = 0x05;
  o[1] = addr;
  o[2] = reg | 0x80;
  o[3] = v >> 24;
  o[4] = v >> 16;
  o[5] = v >> 8;
  o[6] = v;
  o[7] = crc(o, 7);
}

void read_msg(uint8_t *o, uint8_t addr, uint8_t reg) {
  o[0] = 0x05;
  o[1] = addr;
  o[2] = reg;
  o[3] = crc(o, 3);
}

bool parse_reply(const uint8_t *d, size_t n, uint8_t reg, uint32_t *value) {
  for (size_t i = 0; i + 8 <= n; i++) {
    if ((d[i] & 0x0F) != 0x05 || d[i + 1] != 0xFF || d[i + 2] != reg || crc(d + i, 7) != d[i + 7]) continue;
    *value = (uint32_t) d[i + 3] << 24 | (uint32_t) d[i + 4] << 16 | (uint32_t) d[i + 5] << 8 | d[i + 6];
    return true;
  }
  return false;
}

Current current(float run, float hold, float rsense) {
  auto scale = [&](float amps, float vfs) {
    float cs = 32.0f * 1.41421f * amps * (rsense + 0.02f) / vfs - 1.0f;
    return cs < 0 ? 0.0f : cs > 31 ? 31.0f : std::round(cs);
  };
  Current c;
  c.vsense = scale(run, 0.325f) < 16;   // small currents use the finer range
  float vfs = c.vsense ? 0.180f : 0.325f;
  c.irun = (uint8_t) scale(run, vfs);
  c.ihold = (uint8_t) scale(hold, vfs);
  return c;
}

}  // namespace automask::tmc

// The TMC2209 messages on the shared single wire UART, and the register values we use. Plain C++, tested on a PC.
#pragma once
#include <cstdint>
#include <cstddef>

namespace automask::tmc {

constexpr uint8_t GCONF = 0x00, GSTAT = 0x01, IFCNT = 0x02, NODECONF = 0x03, IOIN = 0x06, IHOLD_IRUN = 0x10,
                  TPOWERDOWN = 0x11, TPWMTHRS = 0x13, SG_RESULT = 0x41, CHOPCONF = 0x6C, DRV_STATUS = 0x6F, PWMCONF = 0x70;

uint8_t crc(const uint8_t *d, size_t n);
void write_msg(uint8_t *out8, uint8_t addr, uint8_t reg, uint32_t value);
void read_msg(uint8_t *out4, uint8_t addr, uint8_t reg);
// Finds the answer to a read in what came back. Our own request is heard too (one wire), so skip it.
bool parse_reply(const uint8_t *d, size_t n, uint8_t reg, uint32_t *value);

struct Current {
  uint8_t irun, ihold;
  bool vsense;
};
// Run and hold current in A RMS, for 0.11 ohm sense resistors.
Current current(float run, float hold, float rsense);

}  // namespace automask::tmc

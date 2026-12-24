// The driver messages against known good ones, and an answer picked out of the echo of our own request.
#include "../components/automask/tmc2209.h"
#include <cstdio>
#include <cstring>
#include <vector>
using namespace automask::tmc;
int main() {
  int bad = 0;
  uint8_t m[8];
  read_msg(m, 0, IOIN);
  bad += memcmp(m, "\x05\x00\x06\x6F", 4) != 0;
  read_msg(m, 0, GCONF);
  bad += memcmp(m, "\x05\x00\x00\x48", 4) != 0;
  std::vector<uint8_t> in = {0x00, 0x05, 0x00, 0x06, 0x6F, 0x05, 0xFF, 0x06, 0x21, 0x00, 0x00, 0x41};
  in.push_back(crc(&in[5], 7));
  uint32_t v = 0;
  bad += !parse_reply(in.data(), in.size(), IOIN, &v) || v != 0x21000041;
  bad += parse_reply(in.data(), in.size() - 1, IOIN, &v);        // not complete yet
  in[9] ^= 1;
  bad += parse_reply(in.data(), in.size(), IOIN, &v);            // damaged
  for (float a : {1.3f, 0.8f}) {
    Current c = current(a, a / 2, 0.11f);
    float vfs = c.vsense ? 0.18f : 0.325f, amps = (c.irun + 1) / 32.0f * vfs / 0.13f / 1.41421f;
    printf("  %.2f A asked, %.2f A set (IRUN %d, IHOLD %d)\n", a, amps, c.irun, c.ihold);
    bad += amps < a * 0.97f || amps > a * 1.03f;
  }
  printf("driver messages: %d failed\n", bad);
  return bad != 0;
}

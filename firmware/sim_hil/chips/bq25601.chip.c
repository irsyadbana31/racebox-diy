#include "wokwi-api.h"
#include <stdio.h>
#include <stdlib.h>
typedef struct {
  uint8_t reg[12], addr;
  bool pointer;
  uint64_t kick;
  bool expired;
} chip_t;
static bool connect(void *u, uint32_t a, bool read) {
  (void)a;
  chip_t *s = u;
  if (!read)
    s->pointer = true;
  return true;
}
static uint8_t read_reg(void *u) {
  chip_t *s = u;
  return s->reg[s->addr++ % 12];
}
static bool write_reg(void *u, uint8_t v) {
  chip_t *s = u;
  if (s->pointer) {
    s->addr = v;
    s->pointer = false;
    return true;
  }
  unsigned r = s->addr++ % 12;
  s->reg[r] = v;
  if (r == 0)
    printf("BQ IINDPM %s raw=%02x\n", (v & 31) == 0x13 ? "PASS" : "MARGIN",
           v & 31);
  if (r == 2)
    printf("BQ ICHG %s raw=%02x\n", (v & 63) == 0x19 ? "PASS" : "FAIL", v & 63);
  if (r == 5)
    printf("BQ WATCHDOG %s\n", (v & 0x30) == 0x10 ? "PASS" : "FAIL");
  if (r == 1 && (v & 0x40)) {
    s->reg[r] &= ~0x40;
    s->kick = get_sim_nanos();
    s->expired = false;
    printf("BQ watchdog kick\n");
  }
  if (r == 7 && (v & 0x20))
    printf("BQ BATFET_DIS asserted (register only)\n");
  return true;
}
static void tick(void *u) {
  chip_t *s = u;
  if ((s->reg[5] & 0x30) == 0x10 && !s->expired &&
      get_sim_nanos() - s->kick >= 40000000000ULL) {
    s->expired = true;
    // REG00 IINDPM is not reset by watchdog; REG02 is.
    s->reg[2] = 0xa2;
    s->reg[1] = 0x1a;
    s->reg[5] = 0x9f;
    s->reg[9] |= 0x80;
    printf("BQ WATCHDOG EXPIRED: 2.04 A ICHG default restored (register only)\n");
  }
}
void chip_init(void) {
  chip_t *s = calloc(1, sizeof(*s));
  // PSEL high after source detection (500 mA), POR policy registers.
  s->reg[0] = 0x04;
  s->reg[1] = 0x1a;
  s->reg[2] = 0xa2;
  s->reg[5] = 0x9f;
  s->reg[7] = 0x4c;
  s->kick = get_sim_nanos();
  i2c_config_t c = {.address = 0x6b,
                    .scl = pin_init("SCL", INPUT_PULLUP),
                    .sda = pin_init("SDA", INPUT_PULLUP),
                    .connect = connect,
                    .read = read_reg,
                    .write = write_reg,
                    .user_data = s};
  i2c_init(&c);
  timer_config_t t = {.callback = tick, .user_data = s};
  timer_start(timer_init(&t), 1000000, true);
}

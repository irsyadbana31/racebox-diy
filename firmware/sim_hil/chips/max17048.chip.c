#include "wokwi-api.h"
#include <stdlib.h>
typedef struct {
  uint8_t addr;
  bool pointer;
  uint16_t word, soc;
  uint32_t tick;
} chip_t;
static bool connect(void *u, uint32_t a, bool read) {
  (void)a;
  chip_t *s = u;
  if (!read)
    s->pointer = true;
  return true;
}
static bool wr(void *u, uint8_t v) {
  chip_t *s = u;
  if (s->pointer) {
    s->addr = v;
    s->pointer = false;
  }
  return true;
}
static uint8_t rd(void *u) {
  chip_t *s = u;
  switch (s->addr++) {
  case 2:
    return s->word >> 8;
  case 3:
    return s->word;
  case 4:
    return s->soc >> 8;
  case 5:
    return s->soc;
  default:
    return 0;
  }
}
static void tick(void *u) {
  chip_t *s = u;
  if (s->tick < 80)
    s->tick++;
  s->word = 0xcd00 - ((0xcd00 - 0x9380) * s->tick / 80);
  s->soc = (100 - s->tick) * 256;
}
void chip_init(void) {
  chip_t *s = calloc(1, sizeof(*s));
  s->word = 0xcd00;
  s->soc = 100 * 256;
  i2c_config_t c = {.address = 0x36,
                    .scl = pin_init("SCL", INPUT_PULLUP),
                    .sda = pin_init("SDA", INPUT_PULLUP),
                    .connect = connect,
                    .read = rd,
                    .write = wr,
                    .user_data = s};
  i2c_init(&c);
  timer_config_t t = {.callback = tick, .user_data = s};
  timer_start(timer_init(&t), 250000, true);
}

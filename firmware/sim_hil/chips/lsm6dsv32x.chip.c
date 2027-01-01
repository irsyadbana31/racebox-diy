#include "wokwi-api.h"
#include <stdio.h>
#include <stdlib.h>
typedef struct {
  spi_dev_t spi;
  pin_t cs, other, irq;
  uint8_t reg[128], byte, addr;
  bool first, read;
  unsigned sample;
} chip_t;
static void done(void *u, uint8_t *b, uint32_t n) {
  chip_t *s = u;
  if (!n || pin_read(s->cs))
    return;
  if (s->first) {
    s->read = (*b & 128) != 0;
    s->addr = *b & 127;
    s->first = false;
  } else if (!s->read) {
    s->reg[s->addr] = *b;
    if (s->addr == 2)
      printf("IMU OIS_PU_DIS %s\n", (*b & 0x80) ? "PASS" : "FAIL");
    s->addr = (s->addr + 1) & 127;
  } else
    s->addr = (s->addr + 1) & 127;
  s->byte = s->read ? s->reg[s->addr] : 0;
  spi_start(s->spi, &s->byte, 1);
}
static void cs(void *u, pin_t p, uint32_t v) {
  (void)p;
  chip_t *s = u;
  if (v)
    spi_stop(s->spi);
  else {
    if (!pin_read(s->other))
      printf("FAIL SPI3 CS overlap\n");
    s->first = true;
    s->byte = 0;
    spi_start(s->spi, &s->byte, 1);
  }
}
static void tick(void *u) {
  chip_t *s = u;
  if (!(s->reg[0x10] & 15) || !(s->reg[0x11] & 15) || !(s->reg[0x0d] & 3))
    return;
  unsigned k = s->sample++;
  int16_t raw[6] = {(int16_t)(k % 200 - 100),  12,
                    (int16_t)(k % 300 - 150),  200,
                    (int16_t)(k % 1000 - 500), 1000};
  for (int i = 0; i < 6; i++) {
    s->reg[0x22 + 2 * i] = raw[i];
    s->reg[0x23 + 2 * i] = raw[i] >> 8;
  }
  pin_write(s->irq, 1);
}
static void low(void *u) {
  chip_t *s = u;
  pin_write(s->irq, 0);
}
void chip_init(void) {
  chip_t *s = calloc(1, sizeof(*s));
  s->reg[0x0f] = 0x70;
  s->reg[2] = 0x23;
  s->reg[0x12] = 0x44;
  s->cs = pin_init("CS", INPUT_PULLUP);
  s->other = pin_init("OTHER_CS", INPUT_PULLUP);
  s->irq = pin_init("INT1", OUTPUT_LOW);
  spi_config_t c = {.sck = pin_init("SCK", INPUT),
                    .mosi = pin_init("MOSI", INPUT),
                    .miso = pin_init("MISO", INPUT),
                    .mode = 0,
                    .done = done,
                    .user_data = s};
  s->spi = spi_init(&c);
  pin_watch_config_t w = {.edge = BOTH, .pin_change = cs, .user_data = s};
  pin_watch(s->cs, &w);
  timer_config_t t = {.callback = tick, .user_data = s},
                 l = {.callback = low, .user_data = s};
  timer_start(timer_init(&t), 8333, true);
  timer_start(timer_init(&l), 4166, true);
}

#include "wokwi-api.h"
#include <stdio.h>
#include <stdlib.h>
typedef struct {
  spi_dev_t spi;
  pin_t cs, other, irq;
  uint8_t byte, stage;
  bool rearm, pressed;
  uint16_t sample;
  unsigned presses;
} chip_t;
static void done(void *u, uint8_t *b, uint32_t n) {
  chip_t *s = u;
  if (!n || pin_read(s->cs))
    return;
  if (!s->stage) {
    uint8_t cmd = *b;
    s->rearm = (cmd & 1) == 0;
    unsigned chan = (cmd >> 4) & 7;
    s->sample = (uint16_t)((chan * 300 + 100 * s->presses + 500) & 4095);
    pin_write(s->irq, 0);
    s->byte = (s->sample << 3) >> 8;
    s->stage = 1;
  } else if (s->stage == 1) {
    s->byte = (s->sample << 3) & 255;
    s->stage = 2;
  } else {
    s->byte = 0;
    s->stage = 3;
  }
  spi_start(s->spi, &s->byte, 1);
}
static void cs(void *u, pin_t p, uint32_t v) {
  (void)p;
  chip_t *s = u;
  if (v) {
    spi_stop(s->spi);
    if (!s->pressed && s->rearm)
      pin_write(s->irq, 1);
  } else {
    if (!pin_read(s->other))
      printf("FAIL SPI3 CS overlap\n");
    s->stage = 0;
    s->byte = 0;
    spi_start(s->spi, &s->byte, 1);
  }
}
static void tick(void *u) {
  chip_t *s = u;
  s->pressed = !s->pressed;
  if (s->pressed) {
    s->presses++;
    if (s->rearm) {
      pin_write(s->irq, 0);
      printf("TOUCH press %u\n", s->presses);
    } else
      printf("TOUCH not rearmed (PD0=1)\n");
  } else if (s->rearm)
    pin_write(s->irq, 1);
}
void chip_init(void) {
  chip_t *s = calloc(1, sizeof(*s));
  s->rearm = true;
  s->cs = pin_init("CS", INPUT_PULLUP);
  s->other = pin_init("OTHER_CS", INPUT_PULLUP);
  s->irq = pin_init("IRQ", OUTPUT_HIGH);
  spi_config_t c = {.sck = pin_init("SCK", INPUT),
                    .mosi = pin_init("MOSI", INPUT),
                    .miso = pin_init("MISO", INPUT),
                    .mode = 0,
                    .done = done,
                    .user_data = s};
  s->spi = spi_init(&c);
  pin_watch_config_t w = {.edge = BOTH, .pin_change = cs, .user_data = s};
  pin_watch(s->cs, &w);
  timer_config_t t = {.callback = tick, .user_data = s};
  timer_start(timer_init(&t), 500000, true);
}

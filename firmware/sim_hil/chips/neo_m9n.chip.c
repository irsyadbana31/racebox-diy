#include "wokwi-api.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct {
  uart_dev_t uart;
  pin_t rst, pps;
  uint32_t epoch;
  uint8_t frame[100], rx[256];
  unsigned used;
  bool reset;
  timer_t pps_off;
} chip_t;
static void rx(void *u, uint8_t x) {
  chip_t *s = u;
  if (s->used >= sizeof s->rx)
    s->used = 0;
  s->rx[s->used++] = x;
  if (s->used >= 4 && s->rx[s->used - 4] == 0xb5 &&
      s->rx[s->used - 3] == 0x62 && s->rx[s->used - 2] == 2 &&
      s->rx[s->used - 1] == 0x41)
    printf("FAIL GNSS RXM-PMREQ observed\n");
}
static void put32(uint8_t *b, int32_t x) {
  for (int i = 0; i < 4; i++)
    b[i] = (uint32_t)x >> (8 * i);
}
static void tick(void *u) {
  chip_t *s = u;
  if (!pin_read(s->rst))
    return;
  uint32_t n = s->epoch++ * 40;
  memset(s->frame, 0, sizeof s->frame);
  uint8_t *b = s->frame;
  b[0] = 0xb5;
  b[1] = 0x62;
  b[2] = 1;
  b[3] = 7;
  b[4] = 92;
  put32(b + 6, n);
  b[26] = 3;
  b[27] = 1;
  b[29] = 14;
  put32(b + 30, 1068000000 + (int32_t)(s->epoch % 400) * 100);
  put32(b + 34, -62000000 + (int32_t)(s->epoch % 400) * 60);
  put32(b + 66, 15000);
  put32(b + 70, (int32_t)(s->epoch % 360) * 100000);
  for (int i = 2; i < 98; i++) {
    b[98] += b[i];
    b[99] += b[98];
  }
  if (s->epoch == 8)
    b[99] ^= 1;
  if (!uart_write(s->uart, b, sizeof s->frame))
    printf("FAIL GNSS TX buffer busy\n");
}
static void pps_up(void *u) {
  chip_t *s = u;
  if (pin_read(s->rst)) {
    pin_write(s->pps, 1);
    timer_start(s->pps_off, 100000, false);
  }
}
static void pps_down(void *u) {
  chip_t *s = u;
  pin_write(s->pps, 0);
}
static void reset(void *u, pin_t p, uint32_t v) {
  (void)p;
  chip_t *s = u;
  printf("GNSS RESET %s\n", v ? "released" : "asserted");
  if (!v) {
    s->epoch = 0;
    pin_write(s->pps, 0);
  }
}
void chip_init(void) {
  chip_t *s = calloc(1, sizeof(*s));
  s->rst = pin_init("RST", INPUT_PULLUP);
  s->pps = pin_init("PPS", OUTPUT_LOW);
  uint32_t baud = attr_read(attr_init("baud", 38400));
  printf("GNSS fixture baud %u\n", (unsigned)baud);
  uart_config_t c = {.rx = pin_init("RX", INPUT),
                     .tx = pin_init("TX", INPUT_PULLUP),
                     .baud_rate = baud,
                     .rx_data = rx,
                     .user_data = s};
  s->uart = uart_init(&c);
  pin_watch_config_t w = {.edge = BOTH, .pin_change = reset, .user_data = s};
  pin_watch(s->rst, &w);
  timer_config_t t = {.callback = tick, .user_data = s},
                 p = {.callback = pps_up, .user_data = s},
                 l = {.callback = pps_down, .user_data = s};
  timer_start(timer_init(&t), 40000, true);
  timer_start(timer_init(&p), 1000000, true);
  s->pps_off = timer_init(&l);
}

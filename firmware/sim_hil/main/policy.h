#pragma once
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
enum {
  BQ_INPUT_MASK = 0x1f,
  BQ_CHARGE_MASK = 0x3f,
  BQ_WD_MASK = 0x30,
  BQ_WD_40S = 0x10,
  BQ_WD_RST = 0x40,
  BQ_BATFET_DIS = 0x20,
  MAX_UVP_THRESHOLD = 0x9600
};
uint8_t bq_input_limit(bool approved_source);
uint8_t bq_charge_limit(void);
uint8_t masked(uint8_t original, uint8_t mask, uint8_t val);
bool uvp_should_cut(bool read_ok, uint16_t vcell);
uint32_t vcell_uv(uint16_t vcell);
typedef struct {
  uint8_t buf[1024];
  size_t used;
  unsigned valid_ubx, bad, backup, nmea;
} gnss_parser_t;
void gnss_feed(gnss_parser_t *p, const uint8_t *data, size_t len);
typedef struct {
  uint16_t hi, lo;
} led_bit_t;
enum { LED_FRAME_BITS = 120, LED_RESET_TICKS = 2500 }; // 10 MHz ticks, 250 us
void led_encode_grb(const uint8_t grb[15], led_bit_t out[120]);
typedef struct {
  int stable;
  unsigned pending;
} debounce_t;
bool debounce_update(debounce_t *state, int sample, unsigned threshold);

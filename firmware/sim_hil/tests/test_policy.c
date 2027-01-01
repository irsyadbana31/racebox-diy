#include "policy.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
static void feed(gnss_parser_t *p, uint8_t cls, uint8_t id, int corrupt) {
  uint8_t b[100] = {0xb5, 0x62, cls, id, 92, 0};
  for (int i = 6; i < 98; i++)
    b[i] = i;
  for (int i = 2; i < 98; i++) {
    b[98] += b[i];
    b[99] += b[98];
  }
  if (corrupt)
    b[99] ^= 1;
  gnss_feed(p, b, 17);
  gnss_feed(p, b + 17, 83);
}
int main(void) {
  assert(bq_input_limit(true) == 0x13 && bq_input_limit(false) != 0x13);
  assert(bq_charge_limit() == 0x19);
  assert(masked(0xe0, 0x1f, 0x13) == 0xf3);
  assert(masked(0xcf, 0x30, 0x10) == 0xdf);
  assert(vcell_uv(0xcd00) == 4100000 && vcell_uv(0x9600) == 3000000 &&
         vcell_uv(0x9380) == 2950000);
  assert(!uvp_should_cut(true, 0x9601) && uvp_should_cut(true, 0x9600) &&
         uvp_should_cut(true, 0x95ff) && !uvp_should_cut(false, 0x9380));
  puts("PASS charger masked limit, allowed-source vs restricted, exact UVP "
       "boundary, failed gauge read");
  gnss_parser_t p = {0};
  feed(&p, 1, 7, 0);
  feed(&p, 1, 7, 1);
  feed(&p, 1, 7, 0);
  assert(p.valid_ubx == 2 && p.bad == 1 && p.backup == 0);
  // Negative control observes backup command; does not transmit one.
  feed(&p, 2, 0x41, 0);
  assert(p.backup == 1);
  const char n[] = "$GPRMC,1*56\r\n";
  unsigned ck = 0;
  for (int i = 1; n[i] != '*'; i++)
    ck ^= n[i];
  char frame[32];
  snprintf(frame, sizeof frame, "$GPRMC,1*%02X\r\n", ck);
  gnss_feed(&p, (uint8_t *)frame, strlen(frame));
  assert(p.nmea == 1);
  puts("PASS UBX split, corrupt, recovery, forbidden command detection, NMEA "
       "checksum");
  uint8_t grb[15] = {0x80, 0x01, 0xa5, 0x33, 0x44, 0x55, 0x66, 0x77,
                     0x88, 0x99, 0xaa, 0xbb, 0xcc, 0xdd, 0xee};
  led_bit_t bits[120];
  led_encode_grb(grb, bits);
  for (int i = 0; i < 120; i++) {
    bool one = (grb[i / 8] >> (7 - i % 8)) & 1;
    assert(bits[i].hi == (one ? 7 : 3));
    assert(bits[i].lo == (one ? 6 : 10));
    assert(bits[i].hi + bits[i].lo >= 12);
  }
  assert(LED_RESET_TICKS > 2000);
  memset(grb, 0, sizeof grb);
  led_encode_grb(grb, bits);
  for (int i = 0; i < 120; i++)
    assert(bits[i].hi == 3 && bits[i].lo == 10);
  puts("PASS actual 120-bit GRB encoder, zero frame, Rev B/0 >200us reset");
  debounce_t d = {.stable = 1};
  assert(!debounce_update(&d, 0, 4));
  assert(!debounce_update(&d, 1, 4));
  for (int i = 0; i < 3; i++)
    assert(!debounce_update(&d, 0, 4));
  assert(debounce_update(&d, 0, 4) && d.stable == 0);
  for (int i = 0; i < 3; i++)
    assert(!debounce_update(&d, 1, 4));
  assert(debounce_update(&d, 1, 4) && d.stable == 1);
  puts("PASS debounce bounce rejection, press and release");
}

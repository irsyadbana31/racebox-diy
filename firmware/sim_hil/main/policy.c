#include "policy.h"
#include <string.h>
uint8_t bq_input_limit(bool approved_source) {
  return approved_source ? 0x13 : 0x00;
} // 100mA conservative test case, not ship policy
uint8_t bq_charge_limit(void) { return 0x19; }
uint8_t masked(uint8_t original, uint8_t mask, uint8_t val) {
  return (original & ~mask) | (val & mask);
}
bool uvp_should_cut(bool read_ok, uint16_t vcell) {
  return read_ok && vcell <= MAX_UVP_THRESHOLD;
}
uint32_t vcell_uv(uint16_t vcell) { return ((uint32_t)vcell * 625u) / 8u; }
static int hex(int c) {
  return c >= '0' && c <= '9'   ? c - '0'
         : c >= 'A' && c <= 'F' ? c - 'A' + 10
         : c >= 'a' && c <= 'f' ? c - 'a' + 10
                                : -1;
}
static void drop(gnss_parser_t *p, size_t n) {
  memmove(p->buf, p->buf + n, p->used - n);
  p->used -= n;
}
void gnss_feed(gnss_parser_t *p, const uint8_t *data, size_t len) {
  for (size_t k = 0; k < len; k++) {
    if (p->used == sizeof p->buf) {
      drop(p, 1);
      p->bad++;
    }
    p->buf[p->used++] = data[k];
    while (p->used) {
      uint8_t *b = p->buf;
      if (b[0] == 0xb5) {
        if (p->used < 2)
          break;
        if (b[1] != 0x62) {
          drop(p, 1);
          continue;
        }
        if (p->used < 6)
          break;
        size_t sz = (size_t)b[4] + ((size_t)b[5] << 8), total = sz + 8;
        if (total > sizeof p->buf) {
          p->bad++;
          drop(p, 1);
          continue;
        }
        if (p->used < total)
          break;
        uint8_t a = 0, c = 0;
        for (size_t j = 2; j < total - 2; j++) {
          a += b[j];
          c += a;
        }
        if (a == b[total - 2] && c == b[total - 1]) {
          p->valid_ubx++;
          if (b[2] == 2 && b[3] == 0x41)
            p->backup++;
        } else
          p->bad++;
        drop(p, total);
      } else if (b[0] == '$') {
        uint8_t *e = memchr(b, '\n', p->used);
        if (!e)
          break;
        size_t n = (size_t)(e - b) + 1;
        uint8_t *s = memchr(b, '*', n);
        if (s && s + 2 < e) {
          unsigned v = 0;
          for (uint8_t *q = b + 1; q < s; q++)
            v ^= *q;
          int hi = hex(s[1]), lo = hex(s[2]);
          if (hi >= 0 && lo >= 0 && v == (unsigned)(hi * 16 + lo))
            p->nmea++;
          else
            p->bad++;
        } else
          p->bad++;
        drop(p, n);
      } else
        drop(p, 1);
    }
  }
}
void led_encode_grb(const uint8_t grb[15], led_bit_t out[120]) {
  size_t n = 0;
  for (size_t j = 0; j < 15; j++)
    for (int i = 7; i >= 0; i--) {
      bool one = (grb[j] >> i) & 1;
      out[n++] = (led_bit_t){one ? 7 : 3, one ? 6 : 10};
    }
}
bool debounce_update(debounce_t *s, int sample, unsigned threshold) {
  if (sample == s->stable) {
    s->pending = 0;
    return false;
  }
  if (++s->pending < threshold)
    return false;
  s->stable = sample;
  s->pending = 0;
  return true;
}

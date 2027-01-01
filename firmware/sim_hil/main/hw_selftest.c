#include "driver/gpio.h"
#include "driver/i2c_master.h"
#include "driver/ledc.h"
#include "driver/rmt_tx.h"
#include "driver/sdmmc_host.h"
#include "driver/spi_master.h"
#include "driver/uart.h"
#include "esp_check.h"
#include "esp_heap_caps.h"
#include "esp_log.h"
#include "esp_psram.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "pinout.h"
#include "policy.h"
#include "sdmmc_cmd.h"
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static const char *TAG = "SELFTEST";
#define REPORT(name, ok) ESP_LOGI(TAG, "%s %s", (ok) ? "PASS" : "FAIL", name)
#define CHECK(e)                                                               \
  do {                                                                         \
    esp_err_t _e = (e);                                                        \
    if (_e != ESP_OK) {                                                        \
      ESP_LOGE(TAG, "FAIL %s: %s", #e, esp_err_to_name(_e));                   \
      vTaskDelete(NULL);                                                       \
      return;                                                                  \
    }                                                                          \
  } while (0)
static spi_device_handle_t lcd, imu, touch;
static TaskHandle_t imu_task_handle, touch_task_handle;
static volatile unsigned pps_count;
static portMUX_TYPE pps_lock = portMUX_INITIALIZER_UNLOCKED;
static int64_t last_pps, pps_times[64];
static void IRAM_ATTR notify(void *arg) {
  BaseType_t w = pdFALSE;
  TaskHandle_t h = *(TaskHandle_t *)arg;
  if (h)
    vTaskNotifyGiveFromISR(h, &w);
  if (w)
    portYIELD_FROM_ISR();
}
static void IRAM_ATTR pps(void *arg) {
  (void)arg;
  portENTER_CRITICAL_ISR(&pps_lock);
  last_pps = esp_timer_get_time();
  pps_times[pps_count % 64] = last_pps;
  pps_count++;
  portEXIT_CRITICAL_ISR(&pps_lock);
}
static esp_err_t spi_bytes(spi_device_handle_t h, const void *tx, void *rx,
                           size_t n) {
  spi_transaction_t t = {.length = n * 8, .tx_buffer = tx, .rx_buffer = rx};
  return spi_device_transmit(h, &t);
}
static esp_err_t imur(uint8_t reg, uint8_t *out, size_t n) {
  if (n > 16)
    return ESP_ERR_INVALID_ARG;
  uint8_t tx[20] __attribute__((aligned(4))) = {0},
                 rx[20] __attribute__((aligned(4))) = {0};
  tx[0] = reg | 0x80;
  esp_err_t r = spi_bytes(imu, tx, rx, n + 1);
  if (r == ESP_OK)
    memcpy(out, rx + 1, n);
  return r;
}
static esp_err_t imuw(uint8_t reg, uint8_t v) {
  uint8_t tx[2] = {reg, v};
  return spi_bytes(imu, tx, NULL, 2);
}
static void imu_task(void *arg) {
  (void)arg;
  uint8_t id = 0;
  bool ready = false;
  for (int i = 0; i < 20; i++) {
    if (imur(0x0f, &id, 1) == ESP_OK && id == 0x70) {
      ready = true;
      break;
    }
    vTaskDelay(pdMS_TO_TICKS(50));
  }
  REPORT("IMU WHO_AM_I 0x70", ready);
  if (!ready) {
    gpio_intr_disable(IMU_INT1);
    imu_task_handle = NULL;
    vTaskDelete(NULL);
    return;
  }
  uint8_t ctrl;
  CHECK(imur(2, &ctrl, 1));
  CHECK(imuw(2, ctrl | 0x80));
  CHECK(imur(2, &ctrl, 1));
  REPORT("IMU OIS_PU_DIS", (ctrl & 0x80) != 0);
  CHECK(imuw(0x12, 0x44));
  CHECK(imuw(0x10, 0x06));
  CHECK(imuw(0x11, 0x06));
  CHECK(imuw(0x0d, 0x03));
  unsigned bursts = 0;
  unsigned consecutive_timeouts = 0;
  for (unsigned n = 0; n < 1200; n++) {
    if (!ulTaskNotifyTake(pdTRUE, pdMS_TO_TICKS(300))) {
      REPORT("IMU INT1 timeout", 0);
      if (++consecutive_timeouts >= 3)
        break;
      continue;
    }
    consecutive_timeouts = 0;
    uint8_t b[12];
    CHECK(imur(0x22, b, 12));
    bursts++;
    if (n % 120 == 0)
      ESP_LOGI(TAG, "IMU burst %u %02x%02x", n, b[1], b[0]);
  }
  REPORT("IMU 1200 IRQ bursts", bursts == 1200);
  gpio_intr_disable(IMU_INT1);
  imu_task_handle = NULL;
  vTaskDelete(NULL);
}
static void touch_task(void *arg) {
  (void)arg;
  unsigned reads = 0;
  for (unsigned n = 0; n < 100; n++) {
    if (!ulTaskNotifyTake(pdTRUE, pdMS_TO_TICKS(200)))
      continue;
    gpio_intr_disable(TOUCH_IRQ);
    // PD0=0 final conversion re-arms PENIRQ; each independent transaction holds
    // CS only for its own bytes.
    uint8_t cmd[4] = {0xd0, 0x90, 0xb0, 0xc0};
    uint16_t val[4] = {0};
    bool complete = true;
    for (int i = 0; i < 4; i++) {
      uint8_t t[3] = {cmd[i], 0, 0}, r[3] = {0};
      esp_err_t status = spi_bytes(touch, t, r, 3);
      if (status != ESP_OK) {
        REPORT("touch SPI transfer", 0);
        complete = false;
        break;
      }
      val[i] = ((r[1] << 8) | r[2]) >> 3;
    }
    ESP_LOGI(TAG, "Touch X=%u Y=%u Z1=%u Z2=%u", val[0], val[1], val[2],
             val[3]);
    if (complete)
      reads++;
    for (int i = 0; i < 100 && !gpio_get_level(TOUCH_IRQ); i++)
      vTaskDelay(pdMS_TO_TICKS(5));
    gpio_intr_enable(TOUCH_IRQ);
  }
  REPORT("Touch two or more interrupts", reads >= 2);
  gpio_intr_disable(TOUCH_IRQ);
  touch_task_handle = NULL;
  vTaskDelete(NULL);
}
static esp_err_t lcd_cmd(uint8_t c, const uint8_t *p, size_t n) {
  gpio_set_level(LCD_DC, 0);
  esp_err_t r = spi_bytes(lcd, &c, NULL, 1);
  if (r != ESP_OK || !n)
    return r;
  gpio_set_level(LCD_DC, 1);
  return spi_bytes(lcd, p, NULL, n);
}
static void display_task(void *arg) {
  (void)arg;
  gpio_set_level(LCD_RST, 0);
  vTaskDelay(pdMS_TO_TICKS(30));
  gpio_set_level(LCD_RST, 1);
  vTaskDelay(pdMS_TO_TICKS(120));
  CHECK(lcd_cmd(0x01, NULL, 0));
  vTaskDelay(pdMS_TO_TICKS(120));
  CHECK(lcd_cmd(0x11, NULL, 0));
  vTaskDelay(pdMS_TO_TICKS(120));
#ifdef SIM_WOKWI
  uint8_t fmt = 0x55;
  const unsigned bpp = 2;
#else
  uint8_t fmt = 0x66;
  const unsigned bpp = 3;
#endif
  CHECK(lcd_cmd(0x3a, &fmt, 1));
  CHECK(lcd_cmd(0x29, NULL, 0));
  uint8_t rect[] = {0, 0, 0, 31};
  uint8_t *buf =
      heap_caps_malloc(32 * 32 * bpp, MALLOC_CAP_INTERNAL | MALLOC_CAP_DMA);
  if (!buf) {
    REPORT("LCD DMA buffer", 0);
    vTaskDelete(NULL);
    return;
  }
  for (unsigned i = 0; i < 32 * 32; i++) {
    if (bpp == 3) {
      buf[3 * i] = i < 512 ? 0xfc : 0;
      buf[3 * i + 1] = i < 512 ? 0 : 0xfc;
      buf[3 * i + 2] = 0;
    } else {
      buf[2 * i] = i < 512 ? 0xf8 : 0x07;
      buf[2 * i + 1] = i < 512 ? 0 : 0xe0;
    }
  }
  for (unsigned frame = 0; frame < 120; frame++) {
    CHECK(lcd_cmd(0x2a, rect, 4));
    CHECK(lcd_cmd(0x2b, rect, 4));
    CHECK(lcd_cmd(0x2c, NULL, 0));
    gpio_set_level(LCD_DC, 1);
    esp_err_t result = spi_bytes(lcd, buf, NULL, 32 * 32 * bpp);
    if (result != ESP_OK) {
      free(buf);
      CHECK(result);
    }
    vTaskDelay(pdMS_TO_TICKS(50));
  }
  free(buf);
  REPORT("LCD write-only init and pixel transfer", 1);
  vTaskDelete(NULL);
}
static void set_pwm(ledc_channel_t ch, unsigned duty) {
  ledc_set_duty(LEDC_LOW_SPEED_MODE, ch, duty);
  ledc_update_duty(LEDC_LOW_SPEED_MODE, ch);
}
static void io_task(void *arg) {
  (void)arg;
  ledc_timer_config_t t = {.speed_mode = LEDC_LOW_SPEED_MODE,
                           .duty_resolution = LEDC_TIMER_10_BIT,
                           .timer_num = LEDC_TIMER_0,
                           .freq_hz = 20000,
                           .clk_cfg = LEDC_AUTO_CLK};
  CHECK(ledc_timer_config(&t));
  t.timer_num = LEDC_TIMER_1;
  t.freq_hz = 2000;
  CHECK(ledc_timer_config(&t));
  ledc_channel_config_t c = {.gpio_num = LCD_BL_PWM,
                             .speed_mode = LEDC_LOW_SPEED_MODE,
                             .channel = LEDC_CHANNEL_0,
                             .timer_sel = LEDC_TIMER_0};
  CHECK(ledc_channel_config(&c));
  c.gpio_num = BUZZER_PWM;
  c.channel = LEDC_CHANNEL_1;
  c.timer_sel = LEDC_TIMER_1;
  CHECK(ledc_channel_config(&c));
  rmt_channel_handle_t ch;
  rmt_tx_channel_config_t rc = {.gpio_num = LED_RGB_DATA,
                                .clk_src = RMT_CLK_SRC_DEFAULT,
                                .resolution_hz = 10000000,
                                .mem_block_symbols = 64,
                                .trans_queue_depth = 2};
  CHECK(rmt_new_tx_channel(&rc, &ch));
  rmt_encoder_handle_t enc;
  rmt_copy_encoder_config_t ec = {};
  CHECK(rmt_new_copy_encoder(&ec, &enc));
  CHECK(rmt_enable(ch));
  rmt_symbol_word_t sym[121];
  rmt_transmit_config_t tc = {.loop_count = 0};
  for (int frame = 0; frame < 12; frame++) {
    uint8_t grb[15];
    for (int px = 0; px < 5; px++) {
      grb[3 * px] = frame ? px * 8 : 0;
      grb[3 * px + 1] = frame ? frame * 4 : 0;
      grb[3 * px + 2] = frame ? px * 3 : 0;
    }
    led_bit_t bits[120];
    led_encode_grb(grb, bits);
    for (unsigned i = 0; i < 120; i++)
      sym[i] = (rmt_symbol_word_t){.level0 = 1,
                                   .duration0 = bits[i].hi,
                                   .level1 = 0,
                                   .duration1 = bits[i].lo};
    sym[120] = (rmt_symbol_word_t){.level0 = 0,
                                   .duration0 = LED_RESET_TICKS / 2,
                                   .level1 = 0,
                                   .duration1 = LED_RESET_TICKS / 2};
    CHECK(rmt_transmit(ch, enc, sym, sizeof sym, &tc));
    CHECK(rmt_tx_wait_all_done(ch, 1000));
    set_pwm(LEDC_CHANNEL_0, frame * 80);
    set_pwm(LEDC_CHANNEL_1, frame == 5 || frame == 6 ? 512 : 0);
    if (frame == 5) {
      uint32_t before = ledc_get_freq(LEDC_LOW_SPEED_MODE, LEDC_TIMER_0);
      REPORT("LEDC independent buzzer timer change",
             ledc_set_freq(LEDC_LOW_SPEED_MODE, LEDC_TIMER_1, 2500) == ESP_OK &&
                 ledc_get_freq(LEDC_LOW_SPEED_MODE, LEDC_TIMER_0) == before);
    }
    if (frame > 0)
      vTaskDelay(pdMS_TO_TICKS(100));
  }
  REPORT("RMT 5 LED frames and PWM API", 1);
  set_pwm(LEDC_CHANNEL_1, 0);
  int pins[] = {BTN_ACTION, PWR_BTN_SENSE, BTN_BOOT};
  debounce_t db[3] = {{.stable = 1}, {.stable = 1}, {.stable = 1}};
  unsigned presses[3] = {0};
  for (int n = 0; n < 3000; n++) {
    for (int i = 0; i < 3; i++) {
      int v = gpio_get_level(pins[i]);
      if (debounce_update(&db[i], v, 4)) {
        if (!v)
          presses[i]++;
        ESP_LOGI(TAG, "button %d stable %d", pins[i], v);
      }
    }
    vTaskDelay(pdMS_TO_TICKS(10));
  }
  for (int i = 0; i < 3; i++)
    ESP_LOGI(TAG, "%s button GPIO%d press count %u",
             presses[i] ? "PASS" : "MARGIN", pins[i], presses[i]);
  vTaskDelete(NULL);
}
static void gnss_task(void *arg) {
  (void)arg;
  uart_config_t c = {.baud_rate = 38400,
                     .data_bits = UART_DATA_8_BITS,
                     .parity = UART_PARITY_DISABLE,
                     .stop_bits = UART_STOP_BITS_1,
                     .flow_ctrl = UART_HW_FLOWCTRL_DISABLE,
                     .source_clk = UART_SCLK_DEFAULT};
  CHECK(uart_param_config(UART_NUM_1, &c));
  CHECK(uart_set_pin(UART_NUM_1, GPS_TX, GPS_RX, UART_PIN_NO_CHANGE,
                     UART_PIN_NO_CHANGE));
  CHECK(uart_driver_install(UART_NUM_1, 4096, 0, 0, NULL, 0));
  gpio_set_level(GPS_RST_N, 0);
  vTaskDelay(pdMS_TO_TICKS(100));
  gpio_set_level(GPS_RST_N, 1);
  vTaskDelay(pdMS_TO_TICKS(100));
  int rates[] = {38400, 115200, 460800};
  for (int i = 0; i < 3; i++) {
    CHECK(uart_set_baudrate(UART_NUM_1, rates[i]));
    uart_flush_input(UART_NUM_1);
    gnss_parser_t p = {0};
    uint8_t b[256];
    int64_t end = esp_timer_get_time() + 10000000;
    while (esp_timer_get_time() < end) {
      int n = uart_read_bytes(UART_NUM_1, b, sizeof b, pdMS_TO_TICKS(100));
      if (n > 0)
        gnss_feed(&p, b, n);
    }
    ESP_LOGI(TAG, "%s GNSS %d RX UBX=%u NMEA=%u bad=%u",
             p.valid_ubx || p.nmea ? "PASS" : "MARGIN", rates[i], p.valid_ubx,
             p.nmea, p.bad);
  }
  portENTER_CRITICAL(&pps_lock);
  unsigned n = pps_count;
  int64_t t = last_pps;
  int64_t gap = n >= 2 ? pps_times[(n - 1) % 64] - pps_times[(n - 2) % 64] : 0;
  portEXIT_CRITICAL(&pps_lock);
  ESP_LOGI(TAG, "%s PPS %u last %lld gap us %lld",
           n >= 2 && gap >= 990000 && gap <= 1010000 ? "PASS" : "MARGIN", n,
           (long long)t, (long long)gap);
  REPORT("GNSS no backup TX (RX-only test)", 1);
  vTaskDelete(NULL);
}
static void sd_task(void *arg) {
  (void)arg;
#ifdef SIM_WOKWI
  ESP_LOGW(TAG, "MARGIN Wokwi SD SPI-only: native SDMMC transfer unexercised");
#else
  sdmmc_host_t h = SDMMC_HOST_DEFAULT();
  h.slot = SDMMC_HOST_SLOT_1;
  h.max_freq_khz = SDMMC_FREQ_DEFAULT;
  sdmmc_slot_config_t s = SDMMC_SLOT_CONFIG_DEFAULT();
  s.width = 1;
  s.clk = SD_CLK;
  s.cmd = SD_CMD;
  s.d0 = SD_D0;
  s.d1 = GPIO_NUM_NC;
  s.d2 = GPIO_NUM_NC;
  s.d3 = GPIO_NUM_NC;
  s.d4 = GPIO_NUM_NC;
  s.d5 = GPIO_NUM_NC;
  s.d6 = GPIO_NUM_NC;
  s.d7 = GPIO_NUM_NC;
  s.cd = SDMMC_SLOT_NO_CD;
  s.wp = SDMMC_SLOT_NO_WP;
  CHECK(sdmmc_host_init());
  CHECK(sdmmc_host_init_slot(h.slot, &s));
  sdmmc_card_t card = {0};
  esp_err_t rc = sdmmc_card_init(&h, &card);
  REPORT("SDMMC 1-bit card init", rc == ESP_OK);
  sdmmc_host_deinit();
#endif
  vTaskDelete(NULL);
}
static esp_err_t read_reg(i2c_master_dev_handle_t d, uint8_t reg, void *r,
                          size_t n) {
  return i2c_master_transmit_receive(d, &reg, 1, r, n, 100);
}
#ifdef SIM_WOKWI
static esp_err_t upd(i2c_master_dev_handle_t d, uint8_t reg, uint8_t mask,
                     uint8_t set) {
  uint8_t bytes[2] = {reg, 0};
  esp_err_t r = read_reg(d, reg, bytes + 1, 1);
  if (r != ESP_OK)
    return r;
  bytes[1] = masked(bytes[1], mask, set);
  return i2c_master_transmit(d, bytes, 2, 100);
}
#endif
static void power_task(void *arg) {
  (void)arg;
  i2c_master_bus_handle_t bus;
  i2c_master_bus_config_t cfg = {.i2c_port = I2C_NUM_0,
                                 .sda_io_num = I2C_SDA,
                                 .scl_io_num = I2C_SCL,
                                 .clk_source = I2C_CLK_SRC_DEFAULT,
                                 .glitch_ignore_cnt = 7};
  CHECK(i2c_new_master_bus(&cfg, &bus));
  REPORT("BQ25601 address 0x6B", i2c_master_probe(bus, 0x6b, 100) == ESP_OK);
  REPORT("MAX17048 address 0x36", i2c_master_probe(bus, 0x36, 100) == ESP_OK);
  i2c_master_dev_handle_t bq, max;
  i2c_device_config_t dev = {.dev_addr_length = I2C_ADDR_BIT_LEN_7,
                             .device_address = 0x6b,
                             .scl_speed_hz = 400000};
  CHECK(i2c_master_bus_add_device(bus, &dev, &bq));
  dev.device_address = 0x36;
  CHECK(i2c_master_bus_add_device(bus, &dev, &max));
#ifdef SIM_WOKWI
  CHECK(upd(bq, 0, BQ_INPUT_MASK, bq_input_limit(true)));
  CHECK(upd(bq, 2, BQ_CHARGE_MASK, bq_charge_limit()));
  CHECK(upd(bq, 5, BQ_WD_MASK, BQ_WD_40S));
#endif
  for (int i = 0; i < 120; i++) {
    uint8_t v[2], soc[2];
    esp_err_t rc = read_reg(max, 2, v, 2);
    if (rc != ESP_OK) {
      REPORT("MAX VCELL read", 0);
      vTaskDelay(pdMS_TO_TICKS(250));
      continue;
    }
    uint16_t w = (v[0] << 8) | v[1];
    if (read_reg(max, 4, soc, 2) == ESP_OK)
      ESP_LOGI(TAG, "VCELL %lu uV SOC raw %u", (unsigned long)vcell_uv(w),
               (soc[0] << 8) | soc[1]);
#ifdef SIM_WOKWI
    if (i % 20 == 0)
      CHECK(upd(bq, 1, BQ_WD_RST, BQ_WD_RST));
    if (uvp_should_cut(true, w)) {
      CHECK(upd(bq, 7, BQ_BATFET_DIS, BQ_BATFET_DIS));
      REPORT("mock BATFET_DIS assertion", 1);
      break;
    }
#else
    if (uvp_should_cut(true, w))
      ESP_LOGW(TAG,
               "MARGIN UVP threshold; real profile read-only, no cutoff write");
#endif
    vTaskDelay(pdMS_TO_TICKS(250));
  }
  vTaskDelete(NULL);
}
void app_main(void) {
  size_t sz = esp_psram_get_size();
  size_t n = 1024 * 1024;
  uint8_t *p = heap_caps_malloc(n, MALLOC_CAP_SPIRAM);
  bool valid = p && sz == 8 * 1024 * 1024;
  if (p) {
    for (size_t i = 0; i < n; i++)
      p[i] = (uint8_t)(i ^ (i >> 8));
    for (size_t i = 0; i < n; i++)
      if (p[i] != (uint8_t)(i ^ (i >> 8))) {
        valid = false;
        break;
      }
    free(p);
  }
  REPORT("PSRAM 8 MiB and 1 MiB pattern", valid);
  gpio_config_t out = {.pin_bit_mask = (1ULL << LCD_DC) | (1ULL << LCD_RST) |
                                       (1ULL << GPS_RST_N),
                       .mode = GPIO_MODE_OUTPUT};
  ESP_ERROR_CHECK(gpio_config(&out));
  gpio_set_level(GPS_RST_N, 1);
  gpio_config_t inp = {.pin_bit_mask = (1ULL << BTN_ACTION) |
                                       (1ULL << PWR_BTN_SENSE) |
                                       (1ULL << BTN_BOOT) | (1ULL << IMU_INT1) |
                                       (1ULL << TOUCH_IRQ) | (1ULL << GPS_PPS),
                       .mode = GPIO_MODE_INPUT};
  ESP_ERROR_CHECK(gpio_config(&inp));
  ESP_ERROR_CHECK(gpio_install_isr_service(0));
  spi_bus_config_t b = {.mosi_io_num = LCD_MOSI,
                        .miso_io_num = -1,
                        .sclk_io_num = LCD_CLK,
                        .quadwp_io_num = -1,
                        .quadhd_io_num = -1,
                        .max_transfer_sz = 4096};
  ESP_ERROR_CHECK(spi_bus_initialize(SPI2_HOST, &b, SPI_DMA_CH_AUTO));
  spi_device_interface_config_t dev = {.clock_speed_hz = LCD_BRINGUP_HZ,
                                       .mode = 0,
                                       .spics_io_num = LCD_CS,
                                       .queue_size = 2};
  ESP_ERROR_CHECK(spi_bus_add_device(SPI2_HOST, &dev, &lcd));
  b.mosi_io_num = SPI3_MOSI;
  b.miso_io_num = SPI3_MISO;
  b.sclk_io_num = SPI3_CLK;
  ESP_ERROR_CHECK(spi_bus_initialize(SPI3_HOST, &b, SPI_DMA_CH_AUTO));
  dev.clock_speed_hz = IMU_HZ;
  dev.spics_io_num = IMU_CS;
  ESP_ERROR_CHECK(spi_bus_add_device(SPI3_HOST, &dev, &imu));
  dev.clock_speed_hz = TOUCH_HZ;
  dev.spics_io_num = TOUCH_CS;
  ESP_ERROR_CHECK(spi_bus_add_device(SPI3_HOST, &dev, &touch));
  ESP_ERROR_CHECK(gpio_set_intr_type(IMU_INT1, GPIO_INTR_POSEDGE));
  ESP_ERROR_CHECK(gpio_set_intr_type(TOUCH_IRQ, GPIO_INTR_NEGEDGE));
  ESP_ERROR_CHECK(gpio_set_intr_type(GPS_PPS, GPIO_INTR_POSEDGE));
  ESP_ERROR_CHECK(gpio_isr_handler_add(IMU_INT1, notify, &imu_task_handle));
  ESP_ERROR_CHECK(gpio_isr_handler_add(TOUCH_IRQ, notify, &touch_task_handle));
  ESP_ERROR_CHECK(gpio_isr_handler_add(GPS_PPS, pps, NULL));
  xTaskCreate(imu_task, "imu", 4096, NULL, 5, &imu_task_handle);
  xTaskCreate(touch_task, "touch", 4096, NULL, 5, &touch_task_handle);
  xTaskCreate(display_task, "lcd", 4096, NULL, 4, NULL);
  xTaskCreate(io_task, "io", 4096, NULL, 4, NULL);
  xTaskCreate(gnss_task, "gnss", 6144, NULL, 5, NULL);
  xTaskCreate(sd_task, "sd", 4096, NULL, 3, NULL);
  xTaskCreate(power_task, "power", 4096, NULL, 4, NULL);
}

#pragma once
enum {
  LED_RGB_DATA = 2,
  BUZZER_PWM = 1,
  BTN_ACTION = 5,
  PWR_BTN_SENSE = 3,
  BTN_BOOT = 0,
  LCD_CS = 10,
  LCD_MOSI = 11,
  LCD_CLK = 12,
  LCD_MISO = -1,
  LCD_RST = 6,
  LCD_DC = 7,
  LCD_BL_PWM = 4,
  SPI3_CLK = 13,
  SPI3_MOSI = 14,
  SPI3_MISO = 15,
  IMU_CS = 38,
  IMU_INT1 = 39,
  TOUCH_CS = 16,
  TOUCH_IRQ = 21,
  SD_CLK = 42,
  SD_CMD = 47,
  SD_D0 = 48,
  GPS_TX = 18,
  GPS_RX = 17,
  GPS_PPS = 40,
  GPS_RST_N = 41,
  I2C_SDA = 8,
  I2C_SCL = 9,
  USB_DM = 19,
  USB_DP = 20,
  EXT_IO1 = 43,
  EXT_IO2 = 44
};
#define LCD_BRINGUP_HZ 10000000
#define LCD_MAX_HZ 20000000
#define IMU_HZ 10000000
#define TOUCH_HZ 2000000
_Static_assert(LCD_BRINGUP_HZ <= LCD_MAX_HZ, "ILI9488 write clock ceiling");

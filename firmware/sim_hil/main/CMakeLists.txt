idf_component_register(SRCS "hw_selftest.c" "policy.c"
 INCLUDE_DIRS "." REQUIRES esp_driver_gpio esp_driver_spi esp_driver_i2c esp_driver_uart esp_driver_ledc esp_driver_rmt esp_driver_sdmmc sdmmc fatfs esp_psram esp_timer)
if(SIM_WOKWI)
  target_compile_definitions(${COMPONENT_LIB} PRIVATE SIM_WOKWI=1)
endif()

# Typical Application Circuits & GPS Antenna Design (Referensi Datasheet Resmi)

Kumpulan potongan (*crop*) rapi **17 diagram resmi** dari datasheet JLCPCB + **u-blox `NEO-M9N` Integration Manual (`UBX-19014286`)** khusus untuk IC-IC utama & desain antena GPS pada **RaceBox DIY Compact**.

- **PDF kompilasi (mudah dibaca offline):** [`../pdf/UBLOX_NEO-M9N_IntegrationManual_UBX-19014286.pdf`](../pdf/UBLOX_NEO-M9N_IntegrationManual_UBX-19014286.pdf) + file PDF tiap IC di [`../pdf/`](../pdf/).
- **Skematik final proyek (6-sheet A3):** [`../../output/v3/racebox-diy-schematic-v3.pdf`](../../output/v3/racebox-diy-schematic-v3.pdf).

---

## 1. GNSS `NEO-M9N-00B` (`C5119087`) & Desain Antena GPS (u-blox `UBX-19014286`)

### 1.1 Minimal Design (`Figure 31`, p.71)
![NEO-M9N Minimal Design](01_NEO-M9N_Minimal_Design.png)

### 1.2 Passive Antenna Circuit (`Figure 32`, p.73)
![NEO-M9N Passive Antenna](02_NEO-M9N_Passive_Antenna.png)

### 1.3 Active Antenna Bias-Tee & Tabel Nilai C1/L1/R1 (`Figure 33` + `Table 26`, p.74)
![NEO-M9N Active Antenna Bias-Tee](03_NEO-M9N_Active_Antenna_BiasTee.png)

### 1.4 RF ESD Precautions (`Figure 35`, p.76)
![NEO-M9N RF ESD Precautions](04_NEO-M9N_RF_ESD_Precautions.png)

### 1.5 Contoh Layout Trace RF 50 Ω CPWG (`Figure 39`, p.81)
![NEO-M9N RF 50ohm CPWG Trace](05_NEO-M9N_RF_50ohm_CPWG_Trace.png)

---

## 2. MCU & Sensor

### 2.1 `ESP32-S3-WROOM-1-N16R8` (`C2913202`) — Peripheral Schematic (`图 7`, p.28)
*(Catatan: JLCPCB menyimpan edisi CN datasheet; label pin & nilai komponen pada gambar berbahasa Inggris.)*
![ESP32-S3 Peripheral Schematic](06_ESP32-S3-WROOM-1_Peripheral_Schematic.png)

### 2.2 `ICM-42688-P` (`C1850418`) — 4-Wire SPI Application (`Figure 6`, p.20)
![ICM-42688-P SPI Application](07_ICM-42688-P_SPI_Application.png)

---

## 3. Power Management & Proteksi Baterai `21700`

### 3.1 `BQ25601RTWR` (`C468236`) — Power Path Management (`图 10-1`, p.46)
![BQ25601 Typical Application](08_BQ25601_Typical_Application.png)

### 3.2 `MAX17048G+T10` (`C2682616`) — 1S Fuel Gauge (`Figure 14`, p.15)
![MAX17048 1S Fuel Gauge](09_MAX17048_1S_FuelGauge.png)

### 3.3 `TPS63020DSJR` (`C15483`) — Buck-Boost `3.3V 2A` (`Figure 24`, p.20)
![TPS63020 Buck-Boost 3.3V 2A](10_TPS63020_BuckBoost_3V3_2A.png)

### 3.4 `LP5907MFX-3.3` (`C80670`) — RF Ultra-Low-Noise LDO (`Figure 20`, p.13)
*(Gambar blok umum seri LP5907: IN/OUT/EN/GND + kapasitor 1 µF.)*
![LP5907 RF LDO](11_LP5907_RF_LDO.png)

### 3.5 `TPS61023DRLR` (`C919459`) — Li-ion to `5V` Boost (`Figure 8-1`, p.12)
![TPS61023 Boost 5V](12_TPS61023_Boost_5V.png)

### 3.6 `DW01A` (`C351410`) — 1S Battery Protection (p.3)
![DW01A 1S Battery Protection](13_DW01A_1S_Battery_Protection.png)

---

## 4. Interface, LED, microSD & Buzzer

### 4.1 `USBLC6-2SC6` (`C7519`) — USB 2.0 ESD Protection (`Figure 14`, p.8)
![USBLC6-2SC6 USB ESD](14_USBLC6-2SC6_USB_ESD.png)

### 4.2 `SK6812SIDE-A` (`C5378721`) — Daisy-Chain Application Circuit (p.9)
![SK6812SIDE-A Application Circuit](15_SK6812SIDE-A_Application_Circuit.png)

### 4.3 `TF-01A` (`C91145`) — microSD PCB Footprint / Pattern Side (p.1, diputar tegak)
*(Catatan: datasheet mekanis konektor `TF-01A` tidak memuat skematik elektrik; hanya denah pad nomor `1–8 + CD`.)*
![TF-01A microSD Footprint](16_TF-01A_microSD_Footprint_Pinout.png)

### 4.4 `MLT-5020` (`C94598`) — Recommended Driving Circuit (p.2)
*(Catatan: datasheet menampilkan blok driver 4-pin ilustratif; pada RaceBox DIY v3 dikendarai oleh `Q4 AO3400A` + `R33 1k` + dioda flyback wajib `D6 1N4148WS`.)*
![MLT-5020 Buzzer Drive Circuit](17_MLT-5020_Buzzer_Drive_Circuit.png)

---

## 5. Display Module `MSP3520` (3.5" SPI `ILI9488` + `XPT2046`, Manual / Non-PCBA)

Sumber resmi LCDWiki: [`MSP3520_Schematic.pdf`](../pdf/MSP3520_Schematic.pdf) · [`MSP3520_Size.pdf`](../pdf/MSP3520_Size.pdf) · [`MSP3520_User_Manual_EN.pdf`](../pdf/MSP3520_User_Manual_EN.pdf) · [ILI9488 Datasheet (`10.8 MB`, eksternal)](https://www.lcdwiki.com/res/MSP3520/ILI9488%20Data%20Sheet.pdf).

### 5.1 `MSP3520` Module Schematic (Full)
- **Terverifikasi 100% sesuai Skematik v3:**
  - `J1` (**`0R`**) **wajib OPEN** saat `VCC = 5V_LCD` (`U1 XC6206` menurunkan ke `3.3V`).
  - `LED` (Pin 8) masuk ke **`R6 1K` → `Q1 S8050` NPN** (*`TFT_BL 高电平使能` / active-HIGH enable*).
  - `TP_IRQ` (Pin 14) sudah memiliki **`R4 10K`** pull-up internal ke `VCC3.3`.
  - Seluruh urutan pin **`J2` (14-pin)** cocok 14/14 dengan Skematik v3 Sheet 5.
![MSP3520 Module Schematic](18_MSP3520_Module_Schematic.png)

### 5.2 `MSP3520` Mechanical Outline & Mounting Holes (`V1.0`, 2024-04-17)
- **PCB:** `98.00 × 56.34 mm` · **4× Mounting Holes:** `Ø3.20 mm` (`Ø4.70 mm` keepout), jarak `92.00 × 49.50 mm` (inset `3.00 mm` × `3.42 mm`).
- **Header 14-pin:** span pusat-ke-pusat `13 × 2.54 = 33.02 mm`, offset `11.66 mm` dari tepi, inset `2.00 mm` dari ujung PCB.
- **Tebal:** `5.80 mm` tanpa header / `14.18 mm` termasuk header.
![MSP3520 Outline Dimensions](19_MSP3520_Outline_Dimensions.png)

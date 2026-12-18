# Desain Hardware & PCB 4-Layer: RaceBox DIY Compact (Tahap 1)

**Tanggal:** 2026-12-18  
**Status:** Disetujui (ACC User — 2026-12-18) — Versi v1  
**Target Manufaktur:** JLCPCB 4-Layer FR4 + Single-Sided SMD PCBA  

---

## 1. Intent & Latar Belakang (The Why)

Proyek ini bertujuan membangun unit **RaceBox DIY standalone yang ringkas, portabel, dan bertenaga baterai** untuk kebutuhan balap multi-kendaraan (**motor, gokart, dan mobil**), dengan tiga fungsi utama di lapangan:
1. **Drag Meter** (0–60, 0–100 km/jam, 100–200, jarak 60 ft / 201 m / 402 m dengan deteksi *launch* instan).
2. **GPS Lap Timer** (split sektor, *live lap delta*, *best lap*, dan deteksi garis start/finish otomatis).
3. **Perekam & Analisis Racing Line** (log koordinat, kecepatan, dan G-force pada *update rate* penuh **25 Hz**).

Alat harus sanggup **menyala penuh terus-menerus minimal 12 jam** dalam satu kali pakai dan mendukung **baterai silinder `21700` lepas-pasang** agar pembalap dapat menukar sel cadangan secara instan di *paddock* tanpa menunggu pengisian daya.

Keseluruhan proyek dipecah menjadi **3 tahap berurutan**:
- **Tahap 1 (Dokumen Ini):** Arsitektur Hardware, Skematik, Pemilihan Part LCSC/JLCPCB, Pinout, dan Layout PCB 4-Layer.
- **Tahap 2:** Firmware `ESP32-S3` (UBX 25 Hz parser, fusi IMU, UI sentuh `LVGL`, logger microSD, dan Web/BLE analyzer).
- **Tahap 3:** Desain Casing 3D Compact tahan getar dengan bahu antena *patch* 45° dan dudukan *quick-release* multi-kendaraan.

---

## 2. Goals, Non-Goals, & Anti-Goals

### Goals
- **PCBA Ekonomis & Ringkas:** PCB 4-layer dengan seluruh komponen SMD aktif berada di **satu sisi (Top Layer)** agar masuk kategori biaya rakit PCBA termurah di JLCPCB, dengan *bounding box* **≤ 98,0 × 56,0 mm** (masuk promo board `< 100 × 100 mm`).
- **Integrasi Board-to-Board:** Menancap langsung ke header 14-pin modul layar `MSP3520` (`98,0 × 56,34 mm`) tanpa kabel jumper/pita yang rawan lepas akibat getaran gokart/motor.
- **Performa GNSS 25 Hz Bersih:** Mengoptimalkan `u-blox NEO-M9N-00B` (4 konstelasi serentak, akurasi kecepatan 0,05 m/s) dengan isolasi *ground plane* terhadap layar TFT, suplai LDO *ultra-low-noise* terpisah, jalur RF 50 Ω terkontrol ke soket `u.FL`, dan *backup power* `V_BCKP` agar *hot-start* tetap ≤ 2 detik meski sel `21700` dicabut saat ganti baterai.
- **Sistem Daya Aman & Tahan ≥ 12 Jam:** Menggunakan *switching charger* 2A + *NVDC power-path* + *synchronous buck-boost* efisiensi >92% yang sanggup menguras sel `21700` 5.000 mAh hingga 3,0 V untuk durasi realistis **14–17 jam *full* nyala**, lengkap dengan proteksi sel *unprotected*, anti-terbalik, dan anti-reset akibat getaran.

### Non-Goals (Di Luar Tahap 1)
- Penulisan firmware `ESP32-S3`, desain grafis UI, dan aplikasi analisis eksternal (masuk Tahap 2).
- Desain CAD 3D casing & mekanisme kunci baterai eksternal (masuk Tahap 3).
- Dukungan GNSS RTK dual-band (chip `NEO-M9N-00B` adalah L1 *standard precision* 25 Hz yang sudah setara dengan kelas RaceBox Pro/Mini).
- Pengambilan daya permanen dari aki kendaraan (unit murni mengandalkan sel `21700` dan USB-C).

### Anti-Goals (Hal yang Wajib Dicegah)
- **IC terbakar** akibat pembalap memasang baterai `21700` dalam posisi polaritas terbalik di *paddock*.
- **Unit *restart/brownout*** saat melibas *kerb* gokart atau jalan bergelombang karena kontak pegas baterai memantul sesaat (*contact bounce*).
- **Bus SPI macet total** karena pin `SDO (MISO)` layar `ILI9488` digabung ke bus SPI *touch* `XPT2046` atau IMU (karakteristik *bug tri-state* `ILI9488`).
- **Overheat & kapasitas terbuang** akibat memakai charger linear (`TP4056`) dan LDO tunggal 3,3V yang membuang ~20% energi baterai di bawah 3,45 V.
- **Double-sided SMD PCBA** yang melipatgandakan ongkos perakitan JLCPCB.

---

## 3. Constraints (Batasan Fisik, Elektrik, & Manufaktur)

1. **Dimensi Modul Layar (`MSP3520`):**
   - Ukuran PCB modul: **98,0 × 56,34 mm** (orientasi *Landscape*), area aktif 48,96 × 73,44 mm.
   - Menggunakan 4 lubang baut sudut M3 dan 1 baris konektor **14-pin pitch 2,54 mm** pada salah satu sisi pendeknya.
   - Driver layar `ILI9488` (SPI 4-wire), *touchscreen* resistif `XPT2046` (SPI), beroperasi pada logika 3,3 V TTL (`VCC` 3,3 V–5 V, konsumsi layar ~145 mA pada *backlight* penuh).
2. **Dimensi & Karakteristik Sel `21700`:**
   - Sel *unprotected flat-top*: **Ø 21,2 mm × panjang 70,5 mm**. Dengan klip kontak pegas daun, ruang yang dibutuhkan menjadi **~79,0 × 23,5 mm**.
   - Karena `70,5 mm > 56,34 mm`, sel `21700` **wajib dipasang horizontal sejajar sisi panjang 98,0 mm**.
3. **Aturan Manufaktur JLCPCB 4-Layer:**
   - Material FR4 ketebalan **1,6 mm**, stackup standar **`JLC04161H-3313`** (atau `JLC04161H-7628` jika disesuaikan lebar jalur RF-nya).
   - **Single-sided PCBA:** Semua komponen SMD di **Top Layer**. Hanya konektor 14-pin TFT (*bottom-entry / pass-through female header*) yang disolder *through-hole* secara manual di akhir, sedangkan kontak baterai `21700` dipasang pada casing dengan kabel pendek ke pad `BAT+`/`BAT-` PCB.
4. **Batasan Datasheet `u-blox NEO-M9N-00B` (`C5119087`):**
   - Paket LCC-24 (12,2 × 16,0 mm).
   - Tegangan suplai `VCC`: **2,7 V – 3,6 V** (batas mutlak 3,6 V; *voltage ramp rate* wajib `20 – 8000 µs/V`).
   - Arus puncak akuisisi `I_PEAK`: **100 mA**; arus tracking kontinu 4-konstelasi + LNA antena aktif: **~60–70 mA**.
   - `V_BCKP`: **1,65 V – 3,6 V** (`I_BCKP` hanya **45 µA** pada 3,0 V saat `VCC = 0 V`).
   - `RF_IN` (Pin 11) berimpedansi **50 Ω** dan harus di-*AC-couple* (DC-block `100 pF`) sebelum injeksi daya antena aktif dari `VCC_RF` (Pin 9, maks 50 mA kontinu / `VCC - 0,1 V`).

---

## 4. Approaches Considered & Alasan Pemilihan

Sebelum dokumen ini ditulis, terdapat tiga alternatif desain fisik yang dipertimbangkan:

1. **Pendekatan 1 — Slim Sandwich `56 × 98 mm` + LiPo Pouch `805080` (4.000 mAh):** PCB penuh di balik layar dengan baterai LiPo pipih. Paling tipis (~23 mm), tetapi baterai terikat permanen di dalam casing sehingga tidak bisa ditukar cepat di *paddock*.
2. **Pendekatan 2 — Monoblock Lidah Atas `56 × 116 mm` (Antena Solder Langsung):** PCB diperpanjang 18 mm ke atas untuk menaruh antena keramik SMD tanpa kabel `u.FL`. Bodi lebih panjang dan antena menghadap rata dengan layar—sinyal satelit jatuh saat unit dipasang tegak di *dashboard* mobil.
3. **Pendekatan 3 — Core PCB + Baterai Silinder `21700` (5.000 mAh) Lepas-Pasang *(DIPILIH USER)*:** PCB diperkecil agar menyisakan ruang untuk satu sel `21700` horizontal yang bisa dilepas-pasang, dengan antena *patch* aktif eksternal lewat konektor `u.FL` yang diletakkan di bahu miring 45° pada casing (Tahap 3).

**Alasan Pemilihan:** User memilih **Pendekatan 3** karena kapasitas 5.000 mAh memberi margin aman di atas target 12 jam (14–17 jam) sekaligus memudahkan penggantian baterai secara instan di *paddock* antar sesi balap.

---

## 5. Keputusan Desain Detail

*(Label `[Keputusan User]` menandakan ketetapan langsung dari user; `[Usulan Builder]` menandakan keputusan rekayasa yang diambil penyusun dan disetujui user pada 2026-12-18).*

### 5.1 Geometri Mekanik PCB Bentuk-L (`98,0 × 56,0 mm`) — `[Usulan Builder]`

Agar unit tidak melebar melebihi ukuran layar `MSP3520` (`98,0 × 56,34 mm`), PCB dirancang berbentuk **huruf L terbalik** dengan *cutout* persegi panjang di sisi bawah untuk ruang sel `21700`.

*Catatan Geometri Header 14-Pin:* Panjang header `14 × 2,54 mm` adalah **35,56 mm**, sehingga deretan pin dari sisi bawah kaki L akan memanjang ~12–15 mm masuk ke area kiri Dek Atas. Oleh karena itu, modul `ESP32-S3-WROOM-1` dan `USB-C` digeser ke area **tengah-kiri Dek Atas** (menyisakan zona bebas ~12 mm di sisi kiri untuk header 14-pin dan lubang baut M3):

```text
Tampak Belakang Layar MSP3520 (98,0 x 56,34 mm)
+---------------------------------------------------------------+
| [M3] [Zona]  ESP32-S3-WROOM    IMU + SD   PMIC/Chg  u.FL [M3] |
|  o   [14-P]  (Tengah-Kiri)     (Tengah)   + Boost   + M9N  o  | Dek Atas
|      [Hdr ]  [USB-C]  [BTN]    [5x Side-LED] [Buz]  (Kanan)   | (98 x 32,5 mm)
+------------+--------------------------------------------------+
|  [14-Pin ] |                                                  |
|  [Header ] |       RONGGA BATERAI 21700 LEPAS-PASANG          |
|  [35,56mm] |   [Kabel BAT+] == 21700 (70,5x21,2) == [BAT-]    | Cutout
| [M3]       |       (Klip Pegas Daun Terpasang di Casing)      | (79,0 x 23,5 mm)
| [M3]       |                                                  |
|  o         |                                                  |
+------------+--------------------------------------------------+
Kaki Samping
(19,0 x 23,5 mm)
```

- **Dek Atas (`98,0 × 32,5 mm`):** Menampung seluruh komponen SMD di Top Layer. `ESP32-S3` ditempatkan di area tengah-kiri (bebas dari 14-pin header) dengan jarak pisah **> 45 mm** dari `NEO-M9N-00B` dan soket `u.FL` di pojok kanan-atas untuk meminimalkan kopling RF Wi-Fi/BLE ke GPS.
- **Kaki Samping (`19,0 × 23,5 mm`) + Zona Header Kiri:** Menangkap seluruh 14-pin header `MSP3520` (panjang 35,56 mm) secara *board-to-board* memakai soket *female bottom-entry* 2,54 mm (atau pin *pass-through* pendek) dan mengikat PCB ke **3 dari 4 tiang baut M3** layar agar tahan getaran tinggi. *(Builder wajib memverifikasi koordinat mekanis eksak lubang M3 & offset 14-pin modul `MSP3520` fisik sebelum routing final).*
- **Rongga Bawah (`79,0 × 23,5 mm`):** Sel `21700` duduk horizontal di dalam kompartemen casing belakang. (Tahap 3). **Kontak baterai dipasang di casing (*case-mounted*)** menggunakan sepasang klip kontak pegas daun *heavy-duty* (mis. seri `Keystone` pelat *phosphor-bronze*, bukan per spiral tipis) yang dihubungkan lewat kabel silikon 20 AWG pendek menuju pad solder `BAT+` dan `BAT-` di tepi Dek Atas PCB—sehingga tidak membutuhkan *FR4 extension tab* yang rapuh terhadap getaran.

### 5.2 Arsitektur Blok & Pemilihan Komponen (JLCPCB / LCSC)

#### A. Mikrokontroler & USB-C — `[Keputusan User + Usulan Builder]`
- **MCU:** `ESP32-S3-WROOM-1-N16R8` (Flash 16 MB + Octal PSRAM 8 MB). PSRAM 8 MB dipakai untuk *double frame-buffer* `480×320` LVGL dan *ring-buffer* penulisan data 25 Hz agar UI tidak pernah patah saat microSD melakukan *flush*.
- **Port USB-C (16-pin SMD):** Terhubung langsung ke *Native USB* `ESP32-S3` (`GPIO19` D-, `GPIO20` D+) melalui IC proteksi ESD `USBLC6-2SC6`. Pin `CC1` dan `CC2` masing-masing ditarik ke GND dengan resistor **`5,1 kΩ`** agar mendukung kabel *USB-C to USB-C* dari powerbank maupun laptop.

#### B. GNSS `NEO-M9N-00B` & Jalur RF 50 Ω — `[Keputusan User + Usulan Builder]`
- **Komunikasi:** Menggunakan **UART1** (`D_SEL` dibiarkan *open* / ditarik ke `3V3_RF`) dengan target konfigurasi firmware protokol biner **UBX pada 460800 bps** (25 Hz, 4 konstelasi).
- **Sinkronisasi & Kontrol:** Pin 3 `TIMEPULSE` (1 PPS) dihubungkan ke GPIO interrupt `ESP32-S3` untuk mengunci *timestamp* akurat fusi data GPS + IMU. Pin 8 `RESET_N` dihubungkan ke GPIO kontrol agar MCU dapat melakukan *hard-reset* modul GNSS jika diperlukan.
- **Rangkaian `RF_IN` 50 Ω & Bias-Tee Antena Aktif:**
  - Pin 11 `RF_IN` wajib melewati **kapasitor DC-block `100 pF` (C0G/NP0, 0402)** sebelum bertemu jalur daya *bias-tee*.
  - Daya antena aktif diambil dari Pin 9 **`VCC_RF`** melalui rangkaian *bias-tee*: resistor pembatas/isolasi **`10 Ω`** + kapasitor bypass `100 nF` + induktor *RF choke* **`27 nH`** (`Murata LQG15HS27NJ02D`, SRF > 1,5 GHz pada frekuensi L1 1575,42 MHz) menuju titik tengah antara kapasitor DC-block dan soket **`u.FL` (IPEX-1) SMD**.
  - Menambahkan *footprint* proteksi ESD RF *ultra-low capacitance* (`< 0,2 pF`, mis. `PESD5V0U1BL`, opsional DNP bila sensitivitas cukup).
- **Backup Power `V_BCKP` (Hot-Start 2 Detik Saat Tukar `21700`) — `[Usulan Builder]`:**
  - Pin 22 `V_BCKP` disuplai oleh **superkapasitor SMD `0,47 F / 3,3 V` (atau `0,22 F` tahan *reflow*)** melalui dioda Schottky ganda (`BAT54C`) dan resistor pengisian `470 Ω` dari rel `3V3_SYS`. Superkapasitor ini aman masuk proses *lead-free reflow* JLCPCB PCBA tanpa solder manual dan sanggup menahan data orbit satelit ~1,5–3 jam (lebih dari cukup untuk proses ganti baterai `21700` di *paddock* agar tetap *hot-start* ≤ 2 detik).

#### C. Sensor IMU 6-Axis — `[Usulan Builder]`
- **Chip:** `TDK ICM-42688-P` (LGA-14). Dipilih karena *noise* paling rendah di kelasnya dan memiliki filter *anti-aliasing* internal yang kebal terhadap getaran frekuensi tinggi mesin gokart 2-tak maupun motor.
- **Koneksi:** Bus **SPI3** bersama *touchscreen* (CS terpisah) + jalur **`INT1`** langsung ke GPIO interrupt `ESP32-S3`.

#### D. Isolasi Bus Layar `MSP3520` (`ILI9488` + `XPT2046`) — `[Usulan Builder]`
- **SPI2 (FSPI) Khusus Tulis Layar (`ILI9488`):**
  - Pin yang terhubung: `LCD_CS`, `LCD_DC`, `LCD_RST`, `LCD_MOSI`, dan `LCD_SCK` (dilengkapi resistor seri **`22 Ω`** di dekat MCU untuk meredam harmonik *clock* SPI agar tidak mengotori spektrum RF GPS).
  - **Pin 9 `SDO (MISO)` modul layar WAJIB dibiarkan `NC` (tidak dihubungkan ke mana pun)** untuk mencegah *bug* klasik `ILI9488` yang tidak melepas jalur MISO saat `CS = HIGH`.
  - **Pin 1 `VCC` Layar (`5,0 V` Plug-and-Play):** Karena modul `MSP3520` standar menggunakan LDO 3,3 V internal yang aktif (*jumper `J1` terbuka*), PCB menyertakan **step-up boost kecil `TI TPS61023DRLR`** (`5,0 V`, hingga 300 mA untuk `LCD_VCC`) dari `3V3_SYS` sehingga modul layar langsung menyala terang tanpa perlu memodifikasi/menjembatani `J1` di modul layar.
  - **Pin 8 `LED` (Backlight):** Dikendalikan oleh MOSFET N-Channel `AO3400A` (sinyal PWM dari `ESP32-S3`) untuk pengaturan kecerahan dan penghematan daya otomatis.
- **SPI3 (HSPI) Khusus Input (`XPT2046` + `ICM-42688-P`):**
  - Berbagi jalur `SPI3_SCK`, `SPI3_MOSI`, dan `SPI3_MISO` dengan *Chip Select* terpisah (`TOUCH_CS` dan `IMU_CS`, masing-masing diberi pull-up `10 kΩ` agar aman saat boot) serta `TOUCH_IRQ` (pull-up `10 kΩ`).

#### E. Penyimpanan Data Log (microSD) — `[Usulan Builder]`
- Menggunakan **slot microSD Push-Push SMD** langsung di Dek Atas PCB utama yang terhubung ke antarmuka **SDMMC 4-bit native** `ESP32-S3` (kecepatan tulis jauh lebih tinggi dan bebas konflik SPI dibanding slot SD bawaan modul layar `MSP3520` yang tidak dipakai). Seluruh jalur data `D0–D3` dan `CMD` diberi resistor pull-up `10 kΩ` ke `3V3_SYS`.

#### F. Sistem Daya `21700` Tahan > 12 Jam & Proteksi Penuh — `[Usulan Builder]`
Total beban rata-rata saat unit aktif penuh adalah **~280 mA (~0,95–1,05 W)**: Layar 3,5" (~145 mA) + `NEO-M9N-00B` 25 Hz & antena aktif (~70 mA) + `ESP32-S3` + IMU + microSD (~65 mA, dengan Wi-Fi/BLE mati saat sesi balap). Dengan sel `21700` 5.000 mAh (18,0 Wh) dan efisiensi *power stage* ~92%, waktu nyala teoretis mencapai **~15,8 jam** (memenuhi target 12 jam dengan margin >25%).

Urutan jalur dayanya adalah sebagai berikut:
1. **Proteksi Sel `21700` *Unprotected* + Anti-Terbalik + Anti-Getar:**
   - Rangkaian proteksi baterai 1S (`DW01A` + dual MOSFET `FS8205A` atau IC terintegrasi `XB8089D`) untuk memutus arus jika terjadi hubung singkat atau *over-discharge* di bawah 2,5 V.
   - **Proteksi Polaritas Terbalik (*Reverse Polarity Protection*):** P-MOSFET `AO4407A` (atau `CJ3407`, `Rds(on) < 20 mΩ`) dengan dioda Zener 12 V pelindung *gate*. Rugi daya jauh lebih kecil dibanding dioda Schottky (~4 mW vs ~150 mW) dan 100% menyelamatkan sistem jika sel `21700` terpasang terbalik.
   - **Hold-Up Capacitor Bank:** `2× 100 µF` kapasitor tantalum/polimer rendah ESR + `22 µF` MLCC pada jalur `BAT_PROT` / `VSYS` untuk menahan tegangan tetap stabil bila kontak baterai mengalami *micro-bounce* sesaat akibat benturan keras.
2. **Switching Charger USB-C 2A + NVDC Power-Path:**
   - **`TI BQ25601`** (kontrol via **I2C**). Mendukung pengisian cepat hingga 2 A tanpa *overheat* (~2,5 jam penuh), fitur *NVDC Power-Path* (unit tetap bisa menyala dari USB-C meski sel `21700` dicabut), serta pin `TS` yang terhubung ke **thermistor NTC `10 kΩ`** yang diletakkan di tepi rongga baterai untuk memantau suhu sel `21700`.
3. **Fuel Gauge Baterai:**
   - **`MAX17048G+T10`** (I2C) untuk pembacaan persentase baterai (%) yang akurat tanpa resistor *shunt* yang membuang daya.
4. **Synchronous Buck-Boost Utama + LDO RF Bersih:**
   - **`TI TPS63020DSJR`** disetel pada keluaran **`3,38 V` (`3V3_SYS`)**. Karena topologi *buck-boost*, regulator ini menjaga tegangan 3,38 V stabil sejak baterai penuh (4,20 V) hingga habis di 3,00 V dengan efisiensi >92%, sekaligus memastikan *ramp rate* memenuhi syarat `20–8000 µs/V` milik `NEO-M9N-00B`.
   - **`TI LP5907MFX-3.3`** (LDO *ultra-low-noise* 250 mA, *dropout* hanya ~40 mV pada beban 70 mA, PSRR > 70 dB, *noise* 6,5 µVrms) disuplai dari `3V3_SYS` melalui *Ferrite Bead Pi-Filter* untuk menghasilkan rel **`3V3_RF`** khusus bagi `NEO-M9N-00B` dan `ICM-42688-P`. Tegangan `3,30 V` ini tetap memiliki level logika TTL yang seragam dengan `3,38 V` ESP32-S3.

#### G. Antarmuka Balap & Ekspansi — `[Usulan Builder]`
- **5× RGB LED *Side-Emitting* (`WS2812B-4020` / `SK6812-SIDE`)** di tepi paling atas PCB menghadap ke atas/luar: memastikan cahaya indikator *Live Lap Delta* (hijau lebih cepat / merah lebih lambat), status *Drag Stage*, atau *GPS Fix* langsung terlihat di bezel atas casing tanpa terhalang punggung layar `MSP3520`.
- **1× Tombol Fisik Taktil (Tepi Atas):** Tombol fisik ukuran besar yang mudah ditekan dengan sarung tangan balap untuk fungsi cepat (*Arm Drag / Mark Finish Line*).
- **1× SMD Piezo Buzzer Pasif** (+ driver `AO3400A`) sebagai umpan balik suara saat melewati garis finis atau *launch*.
- **Saklar Daya Utama (*Soft-Power* via `BQ25601` `QON` Ship-Mode):** Menggunakan **1 tombol taktil daya** yang terhubung ke pin `QON` PMIC `BQ25601` (tekan tahan 2 detik untuk masuk/keluar *Ship-Mode* dengan arus bocor baterai ~10 µA) sehingga unit tetap aman dari guncangan saklar geser mekanis **dan tetap bisa mengisi daya via USB-C saat unit dimatikan**. Ditambah tombol SMD kecil `BOOT` (`GPIO0`) & `RST` (`EN`) di tepi PCB untuk servis.
- **1× Konektor Ekspansi `JST-SH 4-pin` (Logika 3,3 V Murni):** Membawa `3V3_SYS`, `GND`, serta 2 pin GPIO (`GPIO43`/`GPIO44` yang diproteksi **resistor seri `220 Ω` + clamping ESD diode 3,3 V `PESD5V0S1BA`**) khusus untuk periferal 3,3 V (UART/I2C/pulse 3,3 V; tidak untuk koneksi langsung ke sinyal 12 V kendaraan tanpa konverter eksternal).

---

### 5.3 Alokasi Pin GPIO `ESP32-S3-WROOM-1-N16R8`

> **Catatan Kritis Modul `N16R8`:** Pada modul dengan Octal SPI PSRAM 8 MB, pin **`GPIO35`, `GPIO36`, dan `GPIO37`** dipakai secara internal oleh PSRAM dan **dilarang keras dihubungkan ke periferal luar**. Pin *strapping* (`GPIO0`, `GPIO3`, `GPIO45`, `GPIO46`) juga dijaga agar tidak memicu mode boot yang salah.

| Pin ESP32-S3 | Fungsi / Net Name | Tujuan Perangkat | Keterangan Desain |
| :--- | :--- | :--- | :--- |
| `GPIO1` | `BUZZER_PWM` | Driver MOSFET Buzzer | PWM audio pasif |
| `GPIO2` | `LED_RGB_DATA` | 5× `WS2812B-4020` / `SK6812-SIDE` | RMT Data out |
| `GPIO4` | `LCD_BL_PWM` | MOSFET Backlight TFT | PWM dimming (pull-down 10 kΩ) |
| `GPIO5` | `BTN_ACTION` | Tombol Taktil Balap | Active LOW (pull-up 10 kΩ + 100 nF) |
| `GPIO6` | `LCD_RST` | `MSP3520` Pin 4 (`RESET`) | Reset layar `ILI9488` |
| `GPIO7` | `LCD_DC` | `MSP3520` Pin 5 (`DC/RS`) | Data/Command select |
| `GPIO8` | `I2C_SDA` | `BQ25601` + `MAX17048` | Pull-up 4,7 kΩ ke `3V3_SYS` |
| `GPIO9` | `I2C_SCL` | `BQ25601` + `MAX17048` | Pull-up 4,7 kΩ ke `3V3_SYS` |
| `GPIO10` | `LCD_CS` | `MSP3520` Pin 3 (`CS`) | SPI2 CS Layar (pull-up 10 kΩ) |
| `GPIO11` | `LCD_MOSI` | `MSP3520` Pin 6 (`SDI`) | SPI2 MOSI |
| `GPIO12` | `LCD_SCK` | `MSP3520` Pin 7 (`SCK`) | SPI2 SCK (seri `22 Ω` dekat MCU) |
| `GPIO13` | `SPI3_SCK` | `XPT2046` + `ICM-42688-P` | Bus SPI3 Clock |
| `GPIO14` | `SPI3_MOSI` | `XPT2046` + `ICM-42688-P` | Bus SPI3 MOSI |
| `GPIO15` | `SPI3_MISO` | `XPT2046` + `ICM-42688-P` | Bus SPI3 MISO |
| `GPIO16` | `TOUCH_CS` | `MSP3520` Pin 11 (`T_CS`) | Pull-up 10 kΩ |
| `GPIO17` | `GPS_TXD` (ESP RX) | `NEO-M9N-00B` Pin 20 (`TXD`) | UART1 RX (460800 bps UBX) |
| `GPIO18` | `GPS_RXD` (ESP TX) | `NEO-M9N-00B` Pin 21 (`RXD`) | UART1 TX (seri 100 Ω) |
| `GPIO19` | `USB_D_N` | Port USB-C (`D-`) | Native USB + ESD `USBLC6` |
| `GPIO20` | `USB_D_P` | Port USB-C (`D+`) | Native USB + ESD `USBLC6` |
| `GPIO21` | `TOUCH_IRQ` | `MSP3520` Pin 14 (`T_IRQ`) | Interrupt sentuh (pull-up 10 kΩ) |
| `GPIO35–37` | **TIDAK DIPAKAI** | *(Internal Octal PSRAM)* | **Dilarang keras dihubungkan** |
| `GPIO38` | `IMU_CS` | `ICM-42688-P` (`CS`) | SPI3 CS IMU (pull-up 10 kΩ) |
| `GPIO39` | `IMU_INT1` | `ICM-42688-P` (`INT1`) | Interrupt data IMU ready |
| `GPIO40` | `GPS_PPS` | `NEO-M9N-00B` Pin 3 (`TIMEPULSE`) | Sinkronisasi 1 PPS |
| `GPIO41` | `GPS_RST_N` | `NEO-M9N-00B` Pin 8 (`RESET_N`) | Reset hardware GNSS |
| `GPIO42` | `SD_CLK` | Slot microSD (`CLK`) | SDMMC 1-bit Clock |
| `GPIO47` | `SD_CMD` | Slot microSD (`CMD`) | SDMMC 1-bit Command (pull-up 10 kΩ) |
| `GPIO48` | `SD_D0` | Slot microSD (`DAT0`) | SDMMC 1-bit Data 0 (pull-up 10 kΩ) |
| `GPIO43` | `EXT_IO1` | `JST-SH 4-pin` Pin 3 | Seri `220 Ω` + ESD 3,3 V |
| `GPIO44` | `EXT_IO2` | `JST-SH 4-pin` Pin 4 | Seri `220 Ω` + ESD 3,3 V |
| `GPIO45` | *(Cadangan)* | — | Dihindari (strapping `VDD_SPI`) |
| `GPIO46` | *(Cadangan)* | — | Dihindari (strapping pin) |
| `GPIO3` | *(JTAG Strapping)* | — | Dihindari |
| `GPIO0` | `BTN_BOOT` | Tombol SMD `BOOT` | Strapping Bootloader (pull-up 10 kΩ) |
| `EN` | `CHIP_PU` | Tombol SMD `RST` | Pull-up 10 kΩ + 1 µF ke GND |

*(Catatan Mode SDMMC 1-bit — `[Usulan Builder]`):* Menjalankan microSD pada **SDMMC 1-bit** (`GPIO42 CLK`, `GPIO47 CMD`, `GPIO48 D0`) sudah menghasilkan kecepatan tulis >10 MB/s (jauh melampaui kebutuhan log 25 Hz ~15 KB/s), sekaligus membebaskan pin strapping `GPIO45/46` dan mengamankan `GPIO43/44` untuk port ekspansi `JST-SH 4-pin`.

### 5.4 Stackup PCB 4-Layer JLCPCB (`JLC04161H-3313`) — `[Usulan Builder]`

- **Layer 1 (Top — Komponen & Sinyal Kritis):** Seluruh komponen SMD, routing SPI/UART/I2C pendek, dan jalur **CPWG 50 Ω** dari `NEO-M9N-00B` Pin 11 (`RF_IN`) menuju soket `u.FL` (lebar jalur dihitung sesuai kalkulator impedansi `JLC04161H-3313` sekitar 0,28–0,33 mm dengan jarak celah *coplanar ground* 0,20 mm dan pagar *via stitching* GND setiap 1,5 mm).
- **Layer 2 (Inner 1 — Solid Ground Plane):** Bidang `GND` utuh tanpa terpotong jalur sinyal. Berfungsi ganda sebagai referensi impedansi 50 Ω bagi `RF_IN` sekaligus perisai elektromagnetik penuh antara modul TFT `MSP3520` di belakang dan komponen sensitif di Top Layer.
- **Layer 3 (Inner 2 — Power Planes & Sinyal Lambat):** Poligon daya `VSYS`, `3V3_SYS`, dan pulau `3V3_RF` yang terisolasi di bawah blok GNSS/IMU, serta jalur lambat (I2C, tombol, LED).
- **Layer 4 (Bottom — Ground Pour & Pad Mekanik):** Bidang tuang `GND` (tanpa komponen SMD PCBA), hanya memuat pad solder *through-hole* untuk soket 14-pin `MSP3520` dan pad solder kabel `BAT+`/`BAT-` (atau di Dek Atas).

---

## 6. Ruang Gerak Builder (What's Left to the Builder)

Saat menerjemahkan dokumen desain ini ke dalam skematik dan layout EasyEDA Pro / Gerber JLCPCB, perancang diberi wewenang penuh untuk menentukan hal teknis mikro berikut tanpa perlu kembali meminta persetujuan user:
1. **Penyesuaian Lebar Jalur 50 Ω:** Menghitung lebar *trace* dan *clearance* CPWG eksak menggunakan kalkulator impedansi resmi JLCPCB berdasarkan stackup yang dipilih (`JLC04161H-3313` atau `7628`) saat checkout.
2. **Substitusi Part LCSC Setara (Second Source):** Mengganti kode part spesifik LCSC jika stok kosong saat pemesanan PCBA (misal memilih varian `BQ25601` / `BQ25601D` atau regulator buck-boost setara dengan spesifikasi arus ≥ 1,5 A, `Vout = 3,3–3,38 V`, dan proteksi *ramp rate* yang aman untuk `NEO-M9N-00B`).
3. **Penempatan Kapasitor Decoupling & Ferrite Bead:** Menentukan nilai dan penempatan mikro kapasitor filter `0402` (`100 nF`, `1 µF`, `10 µF`) sedekat mungkin dengan pin `VCC` tiap IC sesuai *application note* pabrikan.
4. **Orientasi Final Konektor `u.FL` & USB-C:** Menyelaraskan sudut hadap soket `u.FL` dan port USB-C agar mudah dicolok pada desain casing 3D di Tahap 3.

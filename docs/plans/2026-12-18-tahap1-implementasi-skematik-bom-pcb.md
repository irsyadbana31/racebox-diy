# Rencana Implementasi Tahap 1: Skematik, BOM JLCPCB PCBA, & PCB 4-Layer RaceBox DIY

**Tanggal:** 2026-12-18  
**Referensi Desain:** `docs/specs/2026-12-18-racebox-diy-hardware-pcb-design.md` (ACC v1)  
**Tooling Utama:** `@easyeda-ee-mcp` (`~/repos/easyeda-ee-mcp`) + EasyEDA Pro V4 (AGY Box)  

---

## Tugas 1 — Penyusunan BOM JLCPCB PCBA & Audit Stok Live LCSC (`hardware/bom/`)

- **Tujuan:** Mengunci seluruh part number LCSC (`Cxxxxx`) untuk 1-sided SMD PCBA JLCPCB dengan prioritas *Basic/Preferred Library* untuk komponen pasif agar biaya *extended fee* seminimal mungkin.
- **Daftar Komponen Utama yang Dikunci:**
  - **GNSS & RF:** `u-blox NEO-M9N-00B` (`C5119087`), `Murata LQG15HS27NJ02D` (27 nH RF choke), kapasitor `100 pF` C0G 0402 DC-block, `PESD5V0U1BL` (DNP/opsional), soket `u.FL` SMD, `BAT54C` + superkapasitor `0,47 F / 3,3 V` tahan reflow.
  - **MCU & Memori:** `ESP32-S3-WROOM-1-N16R8`, port USB-C 16-pin (`C2765186` atau setara), `USBLC6-2SC6` (`C7519`), slot microSD Push-Push SMD.
  - **Sensor:** `TDK ICM-42688-P` (6-axis IMU LGA-14).
  - **Manajemen Daya `21700`:** Proteksi 1S (`XB8089D` / `DW01A`+`FS8205A`), P-MOSFET anti-terbalik `AO4407A` + Zener 12 V, *hold-up* `2× 100 µF` tantalum/polimer rendah ESR, `TI BQ25601` + NTC `10 kΩ`, `MAX17048G+T10` fuel gauge, buck-boost `TI TPS63020DSJR` (`3,38 V`), LDO RF `TI LP5907MFX-3.3` (`3,30 V`), boost layar `TI TPS61023DRLR` (`5,0 V`).
  - **Antarmuka:** 5× `WS2812B-4020` / `SK6812-SIDE` (*side-emitting*), tombol taktil balap + tombol daya `QON` + `BOOT`/`RST`, buzzer pasif SMD + `AO3400A` (backlight & buzzer), konektor `JST-SH 4-pin` + ESD `PESD5V0S1BA`.
  - **Manual Post-PCBA:** Soket *female bottom-entry* 14-pin 2,54 mm (`MSP3520`) + klip baterai `21700` di casing.
- **Verifikasi:** Menjalankan audit stok live LCSC & validasi *value-vs-MPN* via `@easyeda-ee-mcp/sidecar` (`sidecar_audit_snapshot` dengan `checkLiveStock: true`) tanpa ada part berstatus stok kosong/EOL.

---

## Tugas 2 — Pembuatan `SchematicBlueprint` & Verifikasi ERC/EE Otomatis (`hardware/schematic/`)

- **Tujuan:** Membangun skematik semantik bebas tabrakan kabel menggunakan DSL `SchematicBlueprint` dari `@easyeda-ee-mcp/shared`.
- **Cakupan 7 Blok Skematik:**
  1. `usb_power_protection` (USB-C `5,1 kΩ` CC1/CC2, `USBLC6`, proteksi `21700` anti-terbalik, `BQ25601`, `MAX17048`, `TPS63020`, `LP5907-3.3`, `TPS61023`).
  2. `esp32s3_core` (`ESP32-S3-WROOM-1-N16R8`, RC `EN/CHIP_PU`, `BOOT`, tanpa koneksi apa pun ke `GPIO35–37`).
  3. `gnss_rf_m9n` (`NEO-M9N-00B`, UART1 + `100 Ω`, `1 PPS`, `RESET_N`, `100 pF` DC-block, `VCC_RF` bias-tee `10 Ω` + `27 nH` -> `u.FL`, superkapasitor `V_BCKP`).
  4. `imu_icm42688p` (SPI3 + `INT1`, decoupling `100 nF` & `1 µF` pada `3V3_RF`).
  5. `display_msp3520` (Header 14-pin `MSP3520`: SPI2 `ILI9488` dengan **Pin 9 `SDO/MISO` = `NC`**, `LCD_SCK` seri `22 Ω`, `VCC = 5,0 V`, MOSFET backlight `AO3400A`, dan SPI3 `XPT2046`).
  6. `microsd_sdmmc` (Slot microSD mode SDMMC 1-bit + pull-up `10 kΩ`).
  7. `ui_racing_expansion` (5× *side-LED* `WS2812B`, tombol taktil, buzzer pasif, `JST-SH 4-pin` + proteksi `220 Ω` + ESD).
- **Verifikasi:** Menjalankan `@easyeda-ee-mcp/ee-verifier` (`ee_verify_schematic`) dan memastikan **0 error** pada seluruh aturan ERC & *EE circuit assertions*.

---

## Tugas 3 — Render Preview Skematik Vektor SVG (`hardware/output/`)

- **Tujuan:** Menghasilkan tata letak skematik 100-mil yang rapi untuk ditinjau secara visual sebelum dikirim ke EasyEDA Pro V4.
- **Langkah:** Menjalankan `@easyeda-ee-mcp/ee-layout` (`ee_layout_schematic` + `ee_render_svg`) untuk menghasilkan `hardware/output/racebox-diy-schematic-v1.svg` dan menyalin salinan final ke `/storage/emulated/0/Download/Skematik_RaceBox_DIY_v1.svg` agar mudah diperiksa di HP.

---

## Tugas 4 — Spesifikasi Outline PCB Bentuk-L (`98,0 × 56,0 mm`), CPWG 50 Ω, & Ekspor EasyEDA Pro V4

- **Tujuan:** Menyiapkan transfer skematik dan batasan mekanik ke EasyEDA Pro V4 (AGY Box) untuk layout 4-layer JLCPCB (`JLC04161H-3313`).
- **Langkah:**
  1. Mengunci koordinat mekanik *board outline* bentuk-L (`98,0 × 56,0 mm`, *cutout* `79,0 × 23,5 mm`), zona bebas header 14-pin (`35,56 mm` di kiri), dan koordinat 3 tiang baut M3 berdasarkan modul fisik `MSP3520`.
  2. Menghitung lebar jalur & celah *coplanar ground* CPWG 50 Ω (`JLC04161H-3313`) pada Layer 1–Layer 2.
  3. Mendorong `SchematicBlueprint` terverifikasi ke EasyEDA Pro V4 melalui `ee_apply_schematic` (port `8765`), melakukan penempatan komponen 1-sisi, routing 4-layer, audit DFM/EMC lewat `sidecar_audit_snapshot`, serta verifikasi keluaran Gerber 4-layer + BOM + CPL via `sidecar_verify_disk_artifacts`.

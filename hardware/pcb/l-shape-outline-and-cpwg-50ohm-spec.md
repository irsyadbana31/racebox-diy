# Spesifikasi Outline PCB 4-Layer Bentuk-L & CPWG 50 Ω — RaceBox DIY v1

**Tanggal:** 2026-12-21  
**Target Pabrikasi:** JLCPCB 4-Layer FR4 `1,6 mm`, Single-Sided SMD PCBA (Top Layer)  
**Stackup Standar:** **`JLC04161H-3313`** (Controlled Impedance `±10%`)  
**Referensi Skematik:** `hardware/output/racebox-diy-blueprint-v1.json` (ERC: 0 error elektrik, 0 warning)  

---

## 1. Geometri Outline PCB Bentuk-L (`98,0 × 56,0 mm`)

Titik asal `(0, 0)` berada di **sudut kiri-bawah** PCB (tampak atas / Top Layer):

| Vertex | X (mm) | Y (mm) | Keterangan |
| :--- | ---: | ---: | :--- |
| P0 | `0,0` | `0,0` | Sudut kiri-bawah kaki samping |
| P1 | `19,0` | `0,0` | Batas kanan kaki samping (tepi rongga `21700`) |
| P2 | `19,0` | `23,5` | Sudut dalam L-shape (*fillet* radius `R1,5 mm` untuk mengurangi stres mekanik) |
| P3 | `98,0` | `23,5` | Sudut kanan-bawah dek atas |
| P4 | `98,0` | `56,0` | Sudut kanan-atas dek atas |
| P5 | `0,0` | `56,0` | Sudut kiri-atas dek atas |

- **Luas *bounding box*:** `98,0 × 56,0 mm` (di bawah batas promo JLCPCB `100 × 100 mm`).
- **Rongga Baterai `21700` (*cutout*):** `79,0 × 23,5 mm` (menampung sel `21700` *unprotected flat-top* `Ø21,2 × 70,5 mm` tidur horizontal + klip pegas daun *case-mounted*).
- **Zona Bebas Header 14-Pin `MSP3520`:** Deretan 14-pin pitch `2,54 mm` sepanjang **`35,56 mm`** di sepanjang sisi kiri (`X ≈ 2,5–7,5 mm`, memanjang dari kaki samping masuk ke sisi kiri dek atas). Seluruh komponen SMD `ESP32-S3` dan `USB-C` ditempatkan di sebelah kanan zona ini.
- **Lubang Baut M3 (3 titik):** Mengikuti 3 sudut modul layar `MSP3520` (kiri-atas, kanan-atas, kiri-bawah). **Wajib ukur ulang dengan jangka sorong (*caliper*) pada modul fisik `MSP3520` sebelum ekspor Gerber final.**

---

## 2. Stackup 4-Layer JLCPCB (`JLC04161H-3313`)

| Layer | Nama | Tebal Tembaga / Dielektrik | Fungsi Utama |
| :--- | :--- | :--- | :--- |
| **L1** | Top Layer (`GTL`) | `1 oz` (`0,035 mm`) | **Seluruh komponen SMD**, routing cepat pendek, **CPWG 50 Ω `RF_IN`** |
| *Prepreg* | `3313` (FR4) | `0,0994 mm` (`εr ≈ 4,05`) | Dielektrik referensi impedansi terkontrol L1 ↔ L2 |
| **L2** | Inner 1 (`G1`) | `0,5 oz` (`0,0175 mm`) | **Solid Unbroken `GND` Plane** (perisai penuh terhadap TFT di belakang) |
| *Core* | FR4 Core | `1,265 mm` | Kekakuan mekanik |
| **L3** | Inner 2 (`G2`) | `0,5 oz` (`0,0175 mm`) | Poligon daya `VSYS`, `3V3_SYS`, pulau `3V3_RF`, sinyal lambat (I2C/tombol) |
| *Prepreg* | `3313` (FR4) | `0,0994 mm` | Isolasi simetris (mencegah *warpage*) |
| **L4** | Bottom Layer (`GBL`) | `1 oz` (`0,035 mm`) | Tuang `GND` utuh (tanpa komponen PCBA), hanya pad *through-hole* 14-pin TFT |

---

## 3. Kalkulasi Jalur RF 50 Ω (CPWG) — `NEO-M9N-00B` ke `u.FL`

Rangkaian RF L1 (`1575,42 MHz`) di pojok kanan-atas Dek Atas:

`U4 Pin 11 (RF_IN)` → `C15 (100 pF C0G 0402)` → *Node Bias-Tee* (`L4 = 27 nH` ke `R1 10 Ω + C21 100 nF + VCC_RF Pin 9`) → `J2 (IPEX-1 / u.FL)`

- **Estimasi Geometri CPWG 50 Ω (`JLC04161H-3313`, `H = 0,0994 mm`, `εr = 4,05`, `T = 0,035 mm`):**
  - **Lebar Trace (`W`):** **`0,175 – 0,190 mm`** (`~7,0 – 7,5 mil`) — *wajib konfirmasi akhir pada kalkulator impedansi resmi JLCPCB saat checkout*.
  - **Celah ke Coplanar GND (`S`):** **`0,15 – 0,20 mm`** (`6 – 8 mil`).
  - **Via Stitching GND:** Pagar via `0,3 / 0,6 mm` sepanjang kedua sisi jalur RF dengan jarak antar via **`≤ 1,5 mm`** (jauh di bawah `λ/20` pada 1,575 GHz).
  - **Aturan Routing RF:** Panjang total `RF_IN → u.FL` **≤ 12 mm**, hindari belokan `90°` (gunakan busur lengkung / `45°`), **zero vias** di jalur RF utama, dan **dilarang memotong L2 `GND` plane** di bawah `U4` maupun `J2`.
- **Keep-Out Antena `ESP32-S3-WROOM-1`:** Bersihkan seluruh tembaga di **L1, L2, L3, dan L4** pada area antena PCB `U1` (tepi atas-kiri/tengah), serta jaga jarak pisah **`≥ 45 mm`** dari `U4` / `J2`.

---

## 4. Aturan Layout Kritis & Power Stage

1. **Pad Baterai `21700` (`BAT+` / `BAT-`):** Letakkan di tepi bawah Dek Atas tepat di atas rongga baterai, lebar jalur `BAT_RAW`/`VBAT_PROT`/`VSYS` **`≥ 1,0 mm` (40 mil)** untuk arus cas `2 A` + margin puncak.
2. **Resistor Damping `LCD_CLK` (`R2 = 22 Ω`):** Tempatkan **`≤ 5 mm`** dari `U1 Pin 20 (GPIO12)`.
3. **Kapasitor *Decoupling* & RF Bias-Tee:** Semua kapasitor `100 nF` (`0402`) diletakkan **`≤ 2 mm`** dari pin `VCC` IC masing-masing; `R1`/`C21`/`L4` dirangkai rapat tepat di sebelah `C15` dan `J2`.
4. **Orientasi Komponen Tepi Atas:**
   - `LED1–LED5` (`SK6812SIDE-A`) di **tepi paling atas (`Y = 56,0 mm`)** menghadap ke luar (`+Y`).
   - `SW1` (Action) & `SW2` (Power `QON`) di sisi tepi yang mudah dijangkau sarung tangan.
   - `J1` (USB-C) rata tepi untuk akses kabel cas tanpa menghalangi header 14-pin maupun rongga `21700`.

---

## 5. Checklist Sinkronisasi ke EasyEDA Pro V4 (AGY Box)

1. Buka proyek baru 4-layer di EasyEDA Pro V4 pada AGY Box (bridge `.eext` port `8765`).
2. Jalankan `ee_apply_schematic` dengan input `hardware/output/racebox-diy-blueprint-v1.json` (`confirmWrite: true`) — *catatan: periksa 3 warning/error kosmetik layout SVG (`LAYOUT_VISUAL_OVERLAP`, `LAYOUT_FOUR_WAY_JUNCTION`, `LAYOUT_SHEET_OVERFLOW`) bila menggunakan render sheet otomatis, karena secara elektrik `erc_rules` & `ee_assertions` sudah **0 error & 0 warning***.
3. Impor outline PCB bentuk-L di atas ke layer `BoardOutLine`, verifikasi koordinat 3 lubang M3 terhadap modul fisik `MSP3520`.
4. Tempatkan komponen 1-sisi (Top Layer), route 4-layer sesuai aturan CPWG 50 Ω & `JLC04161H-3313`.
5. Jalankan `sidecar_audit_snapshot` (cek DFM/EMC, `90°` bends, *keepout* antena, *decoupling* distance) → jalankan `DRC` native EasyEDA Pro → ekspor Gerber 4-layer + `BOM_RaceBox_DIY_JLCPCB_v1.csv` + Pick-and-Place CPL → verifikasi fisik arsip dengan `sidecar_verify_disk_artifacts`.

# Spesifikasi Outline PCB 4-Layer Bentuk-L & CPWG 50 Ω — RaceBox DIY v2 (Synced v3 Schematic)

**Tanggal:** 2026-12-22  
**Target Pabrikasi:** JLCPCB 4-Layer FR4 `1,6 mm`, Single-Sided SMD PCBA (Top Layer)  
**Stackup Standar:** **`JLC04161H-3313`** (Controlled Impedance `±10%`)  
**Referensi Skematik:** `hardware/output/racebox-diy-blueprint-v2.json` & `hardware/output/v3/racebox-diy-schematic-v3.pdf` (6 Sheet A3, BOM v2 `115` SMD 1-to-1)  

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
- **Zona Bebas Header 14-Pin `MSP3520` (terverifikasi `MSP3520_Size.pdf` V1.0):** Span pusat-ke-pusat Pin 1–14 = **`33,02 mm`** (`13 × 2,54 mm`; margin badan konektor `~35,6 mm`), offset **`11,66 mm`** dari tepi, inset **`2,00 mm`** dari ujung pendek PCB (`98,00 × 56,34 mm`). Seluruh komponen SMD `ESP32-S3` dan `USB-C` ditempatkan di luar zona ini.
- **Lubang Baut M3 (terverifikasi `MSP3520_Size.pdf` V1.0):** **`4× Ø3,20 mm`** (ring *keepout* `Ø4,70 mm`), pola **`92,00 × 49,50 mm`** (inset **`3,00 mm`** dari ujung kiri/kanan dan **`3,42 mm`** dari tepi atas/bawah; sesuaikan 3 lubang yang masuk di bentuk-L). Tetap cek cepat kecocokan unit fisik saat modul tiba (`toleransi umum ±0,2 mm`).
- **Tebal Modul `MSP3520`:** `5,80 mm` tanpa header / `14,18 mm` termasuk header `1×14P`.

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

## 4. Aturan Layout Kritis, Isolasi `B_NEG` & Power Stage (v3)

1. **Pad Baterai `21700` & Isolasi `B_NEG`:** Letakkan pad `BAT+` (`BAT_RAW`) / `BAT-` (**`B_NEG`**) di tepi bawah Dek Atas tepat di atas rongga baterai. **JANGAN hubungkan `B_NEG` ke plane `GND`!** Hanya pin `Q1.S1(1)`, `U9.GND(6)`, `C18(-)`, `D2.Anode`, dan `J_BAT.2` yang masuk ke pulau net `B_NEG`; sisi sistem terhubung ke `GND` melalui `Q1.S2(3)` dan `R8 (1k)`. Lebar jalur `BAT_RAW`/`BAT_FUSED`/`VBAT_PROT`/`VSYS` **`≥ 1,0 mm` (40 mil)**.
2. **Proteksi Polaritas Terbalik & Charger (`U2 BQ25601`):** Letakkan **`F1` (`SMD1206P250TF`)** dan **`D2` (`SS34` SMA)** tepat di sebelah pad baterai, lalu `Q2` (`AO4407A`). Pada `U2`, tempatkan **`C30` (`47 nF`)** tepat di `BTST(21)–SW(19,20)`, **`C17` (`4,7 µF`)** tepat di `REGN(22)`, **`C3` (`10 µF`)** di `PMID(23)`, **`C32` (`1 µF`)** di `VBUS(24)`, serta `RT1` (`10k NTC`) sedekat mungkin dengan bodi sel `21700` (jaringan JEITA `R34 5.23k / R35 30.1k`).
3. **Resistor Damping `LCD_CLK` (`R2 = 22 Ω`) & Backlight (`R32 = 330 Ω`):** Tempatkan `R2` **`≤ 5 mm`** dari `U1 Pin 20 (GPIO12)`. **`Q3` telah dihapus** — hubungkan `GPIO4` langsung lewat `R32` + `R19 (10k PD)` ke `J_LCD Pin 8 (LED)` (biarkan jumper `J1` pada `MSP3520` terbuka!).
4. **LED Bar 5V & Level Shifter (`U10`):** Tempatkan **`U10` (`SN74AHCT1G125DBVR`)** + `C26 (100 nF)` + `R31 (330 Ω)` di sisi masukan `LED1`; pasang **`C33–C37` (`5× 100 nF`)** `≤ 2 mm` dari pin `VDD(2)` tiap `SK6812SIDE-A`.
5. **Buzzer `MLT-5020` + Flyback `D6`:** Tempatkan **`D6` (`1N4148WS`)** rapat paralel di samping pad koil `BZ1` untuk meredam lonjakan induktif agar tidak merusak `Q4 (AO3400A)` atau membocorkan noise ke rail RF.
6. **Kapasitor *Decoupling*, RF ESD & Orientasi Tepi:** Semua `100 nF` (`0402`) diletakkan **`≤ 2 mm`** dari pin daya IC (`U5` pin `7` & `9` langsung ke `GND`, `2/3/10/11` dibiarkan float). **`D7` (`PESD5V0U1BL`, `0,3 pF`)** tepat di samping `J2 u.FL` (opsional `DNP`). `LED1–LED5` di tepi atas (`Y = 56,0 mm`) menghadap `+Y`; `J1` (USB-C) & `SW1`/`SW2` mudah diakses.
7. **Baterai Backup GNSS `BT1`:** Gunakan **hanya sel primer `CR1220`** (`D3 BAT54CLT1G`, `R7 = 0 Ω`). Jangan pasang `ML1220`.

---

## 5. Checklist Sinkronisasi ke EasyEDA Pro V4 (AGY Box)

1. Buka proyek baru 4-layer di EasyEDA Pro V4 pada AGY Box (bridge `.eext` port `8765`).
2. Jalankan `ee_apply_schematic` dengan input `hardware/output/racebox-diy-blueprint-v2.json` (`confirmWrite: true`) — sudah tersinkronisasi 1-to-1 dengan 6-sheet PDF v3 (`hardware/output/v3/racebox-diy-schematic-v3.pdf`) dan BOM v2 (`115` SMD + `2` manual).
3. Impor outline PCB bentuk-L di atas ke layer `BoardOutLine`, verifikasi koordinat 3 lubang M3 terhadap modul fisik `MSP3520`.
4. Tempatkan komponen 1-sisi (Top Layer), route 4-layer sesuai aturan CPWG 50 Ω, isolasi `B_NEG`, dan `JLC04161H-3313`.
5. Jalankan `sidecar_audit_snapshot` → jalankan `DRC` native EasyEDA Pro → ekspor Gerber 4-layer + **`BOM_RaceBox_DIY_JLCPCB_v2.csv`** + Pick-and-Place CPL → verifikasi fisik arsip dengan `sidecar_verify_disk_artifacts`.

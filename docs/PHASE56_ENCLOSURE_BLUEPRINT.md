# RaceBox DIY Phase 5.6 — Blueprint Casing & Dokumentasi 3D

> **Basis data terverifikasi:** Revisi via perimeter setelah **`8ccccae`** di repo `~/repos/racebox-diy` (**Phase 5.6 Economic PCBA + HASL**, `hardware/output/pcb1-phase5.6-perimeter-20270102/`).
> **Dimensi PCB:** **`132.00 × 68.00 × 1.60 mm`**, sudut **`R = 8.00 mm`**, 4-layer `JLC04161H-3313`, SMT 1-sisi Top (**Economic PCBA + HASL, `0` EP vias di `U2`/`U6`** — tanpa POFV!).
> **Cutout antena `U1`:** **`X = [24.50..44.50]`, `Y = [62.30..68.00] mm`**, fillet sudut dalam **`R = 1.35 mm`**.
> **Model 3D layar siap import:** [`MSP3520_accurate_20261227.step`](../hardware/mechanical/MSP3520_accurate_20261227.step) (`AP214`, `32 solids`).
> **Skrip 3D pendamping di repo:**
> - CAD parametrik: [`RaceBox_Phase56_Enclosure_Parametric.scad`](../hardware/mechanical/RaceBox_Phase56_Enclosure_Parametric.scad) (OpenSCAD)
> - Animasi & render: [`RaceBox_Phase56_Blender_Assembly.py`](../hardware/mechanical/RaceBox_Phase56_Blender_Assembly.py) (Blender)

### Perubahan Penting dari Blueprint Lama Phase 5.0 → Phase 5.6
| Item | Phase 5.0 (Lama) | **Phase 5.6 (via perimeter)** | Dampak ke Casing |
|---|---|---|---|
| **`LED1–LED5` Shift-Light** | `55, 64, 73, 82, 91 mm` (pitch `9 mm`) | **`62, 69, 76, 83, 90 mm`** (`Y = 63.27`, pitch **`7.0 mm`**, pusat **`76.0 mm`**) | Slot diffuser menyempit jadi **`34.0 × 4.6 mm`** + 5 sekat cahaya |
| **`BZ1` Buzzer (`MLT-5020`)** | `(61.5, 45.7)` | **`(112.0, 14.5) mm`** Top | Lubang ventilasi akustik pindah ke sudut kanan-bawah |
| **Keepout Antena `U1`** | `X=[24.5..44.5], Y=[62.2..68.0]` | **Cutout FR-4 `X=[24.5..44.5], Y=[62.3..68.0], R=1.35`** + **Open-side `X=[43.5..58.5], Y=[62.5..68.885]`** | Zona bebas logam diperluas ke **`X = [10.0..58.5], Y ≥ 62.2 mm`** |
| **Sensor `U5` (`LSM6DSV32X`)** | — | **`(63.1, 36.0) mm`** Top | Pusat referensi IMU; jangan beri tekanan mekanis di dekatnya |
| **`U10` LED Buffer** | — | **`(54.8, 60.3) mm`** Top | Sudah di luar keepout antena |
| **`RT1` NTC (`103AT-2` leaded)** | Belum dirinci | **`(54.0, 11.12) mm`** Top → kabel ke sel `21700` Bottom | Wajib **alur kabel `~2.0 mm`** agar tidak terjepit pintu baterai |
| **Thermal Pad (Sim #3B)** | Belum ada | **`U2` `(46.5, 10.5)`** & **`U6` `(66.5, 11.5)`** Top (+ opsional `U1` Bottom); **0 EP vias (`Economic PCBA + HASL`)** | Pad termal silikon **`1.5–2.0 mm`** makin penting di atas `U2`/`U6`! |
| **Coin Cell `BT1`** | `CR1220` saja | **`CR1220-A1`**, rekomendasi **`BR1220` (`85 °C`)** | Ruang baterai `CR1220`/`BR1220` di balik `Battery_Door` |

---

## 1. Spesifikasi Target & Arsitektur 7 Part + Test-Fit Jig

Target bodi luar: **`140.0 × 76.0 × 38–42 mm`** (gaya **AiM MyChron 6 Compact** — sudut luar membulat `R = 11.0 mm`, dinding **`2.6 mm`**, toleransi rakit **`0.35 mm`**, tahan cipratan/hujan ringan dengan gasket perimeter TPU).

| # | Nama Part | Material Print | Fungsi Utama |
|---|---|---|---|
| **01** | `Front_Shell` | ASA / PETG / PA6-CF *(hitam matte)* | Bezel depan, **jendela layar terbuka** (wajib utk resistive touch!), slot diffuser `5×` LED, `4×` lubang tombol, `4×` boss M3 |
| **02** | `Rear_Shell` | ASA / PETG / PA6-CF | Ruang `U1/BT1/J5/RT1`, dinding port `J1–J4`, ventilasi akustik `BZ1`, alur kabel NTC `RT1`, pad termal `U2/U6`, dudukan `M8` |
| **03** | `Battery_Door` | ASA / PETG / PA6-CF | Tutup servis belakang utk ganti sel **`21700` (`J5`)** & **`BR1220/CR1220` (`BT1`)** tanpa bongkar layar (`4×` baut M3 ke brass insert) |
| **04** | `Button_Caps_x4` | **TPU 95A** *(abu tua / aksen merah)* | `4×` plunger `SW1–SW4` (`2 kiri + 2 kanan`) + bibir penahan anti-lepas |
| **05** | `Gasket_And_Flaps` | **TPU 95A** | Gasket lidah-alur (`1.8 mm`) + flap karet engsel `USB-C`, `microSD`, & plug `J4` |
| **06** | `LED_Diffuser` | **PETG Clear / Akrilik `2–3 mm`** | Diffuser bar `LED1–LED5` (`34.0 × 4.6 mm`) dengan sekat anti-bocor antar-LED |
| **07** | `Front_Bezel_Insert` *(opsional)* | PETG Matte / Vinyl Decal | Panel aksen depan + label tombol (`MENU`, `OK`, `VIEW`, `PWR`) |
| **08** | `Test_Fit_Jig` *(uji awal)* | PLA/PETG cepat | Pelat `2.0 mm` berisi semua lubang `M3`, `J5` pegs, notch `U1`, `LED1–5`, `SW1–4`, `J1–J4`, `BZ1` — cetak ini dulu (~20 menit)! |

> **Wajib diingat soal layar (`MSP3520`):** Panel ini memakai **resistive touch (`RTP`)** yang butuh tekanan langsung pada film atas. **JANGAN** menutup jendela layar dengan akrilik/kaca keras. Gunakan jendela terbuka **`RTP VA = 77.84 × 50.56 mm`** (atau `LCD AA = 73.44 × 48.96 mm` untuk bezel lebih rapat) dengan bibir gasket busa tipis di tepi `RTP OD = 84.36 × 55.00 mm`.

---

## 2. Koordinat Pasti Phase 5.6 (Origin `(0, 0, 0)` di Sudut Kiri-Bawah PCB)

Konvensi sumbu bersama (dipakai identik di **OpenSCAD**, **SolidCraft**, dan **Blender**):
- **`X = [0.00, 132.00] mm`**, **`Y = [0.00, 68.00] mm`**, sudut luar PCB **`R = 8.00 mm`**.
- **`Z = 0.00 mm`** = permukaan **Bottom** PCB utama → **`Z = +1.60 mm`** = permukaan **Top** PCB utama.
- **Transform import `MSP3520_accurate_20261227.step`:**
  - `PCB_X = 17.00 + STEP_Y`
  - `PCB_Y = 58.54 - STEP_X`
  - `PCB_Z = 1.60 + B2B_gap` (`8.04 mm` utk `J6 5.5 mm`, **`11.04 mm`** utk `J6 8.5 mm`).

### Tabel Koordinat Terukur (`interface-contract.json` + `cpl.csv` commit `c3cac6f`)

| Fitur | Sisi | Pusat `(X, Y)` mm | Rotasi | Ukuran Cutout / Clearance Rekomendasi |
|---|---|---|---|---|
| **`M3_1..4` (NPTH `Ø3.20`)** | Multi | `(20.0, 5.62)`, `(112.0, 5.62)`, `(20.0, 55.12)`, `(112.0, 55.12)` | — | Boss `Ø6.5 mm` + **heat-set brass insert M3** |
| **`J5_PEG_1/2` (NPTH `Ø4.00`)** | Multi | `(36.0, 34.87)`, `(104.0, 17.87)` | — | Clearance `Ø4.4 mm` di bawah/samping peg holder |
| **`MSP3520` PCB Envelope** | `Top` | `X=[17.00..115.00]`, `Y=[2.20..58.54]` | — | `98.00 × 56.34 mm` (pusat `LCD AA` ≈ `(63.67, 30.37)`) |
| **`J6` (`MSP3520` Header 1×14P)** | `Top` | `(19.00, 30.37)` | `270°` | Pin 1 `5V_LCD` di `Y=46.88`, pin 14 `TOUCH_IRQ` di `Y=13.86` |
| **`LED1–LED5` (`SK6812mini-012`)** | `Top` | **`(62, 69, 76, 83, 90), Y = 63.27`** | `270°` | Slot tunggal **`34.0 × 4.6 mm`** (`X=[59.0..93.0]`) + 4 sekat optik `1.2 mm` |
| **`SW1`, `SW2` (Kiri)** | `Top` | `(8.50, 47.00)`, `(8.50, 21.00)` | `0°` | Plunger **`6.0 × 4.5 mm`** (rounded), jarak tekan bebas `0.5 mm` |
| **`SW3`, `SW4` (Kanan)** | `Top` | `(123.50, 47.00)`, `(123.50, 21.00)` | `0°` | Plunger **`6.0 × 4.5 mm`** (rounded), simetris dengan kiri |
| **`J1` (`USB-C` 16P)** | `Top` | `(5.20, 34.00)` | `270°` | Kapsul **`10.5 × 5.2 mm`** + relief kepala kabel **`13.5 × 8.0 mm`** + flap TPU |
| **`J2` (`SMA GNSS`)** | `Top` | `(112.50, 65.20)` | `0°` | Lubang **`Ø7.4–8.0 mm`** (clearance mur SMA + O-ring) |
| **`J3` (`microSD` `TF-01A`)** | `Top` | `(124.20, 34.00)` | `90°` | Slot **`15.0 × 3.2 mm`** + ceruk jari tarik kartu + flap TPU |
| **`J4` (`SH1.0` 4P)** | `Top` | `(101.50, 63.50)` | `180°` | Cutout **`8.2 × 5.2 mm`** + plug karet TPU *(opsional tertutup)* |
| **`BZ1` (`MLT-5020` Buzzer)** | `Top` | **`(112.00, 14.50)`** | `0°` | Celah akustik `3×` slot **`4.0 × 1.0 mm`** (sisi belakang/bawah, hindari semprotan air langsung) |
| **`U1` (`ESP32-S3-WROOM-1`)** | `Bottom` | `(34.50, 52.50)` | `180°` | Modul `18×25.5×3.2 mm`; jangan menekan kaleng RF |
| **`U1` Cutout FR-4** | **All 4L** | `X=[24.50..44.50], Y=[62.30..68.00]` | — | Fillet sudut dalam **`R = 1.35 mm`**, ruang kosong di casing |
| **`ESP32_ANT` Keepout Logam** | **All 4L** | **`X=[10.00..58.50], Y=[62.20..68.89]`** | — | **100% plastik murni — BEBAS baut, brass insert, mur, atau pelat logam!** |
| **`J5` (`BH-21700-B1BJ001`)** | `Bottom` | `(70.00, 26.37)` | `0°` | Ruang sel `70 mm` unprotected **`≥ 98 × 28 × 23 mm`** |
| **`BT1` (`CR1220-A1`)** | `Bottom` | `(70.00, 52.00)` | `0°` | Ruang **`Ø24 × 6 mm`** (gunakan **`BR1220`** utk `85 °C`) |
| **`RT1` (`103AT-2` leaded NTC)** | `Top → B` | `(54.00, 11.12)` | `270°` | **Alur kabel `2.0 × 2.0 mm`** menuju dinding samping sel `21700` |
| **`U2` (`BQ25601RTWR`)** | `Top` | `(46.50, 10.50)` | `0°` | Area pad termal silikon **`10 × 10 × 1.5–2.0 mm`** |
| **`U6` (`TPS63020DSJR`)** | `Top` | `(66.50, 11.50)` | `0°` | Area pad termal silikon **`10 × 10 × 1.5–2.0 mm`** |
| **`U4` (`NEO-M9N-00B`)** | `Top` | `(105.50, 42.50)` | `0°` | Di bawah area slot SD `MSP3520`; bebas interferensi |
| **`U5` (`LSM6DSV32XTR`)** | `Top` | `(63.10, 36.00)` | `0°` | IMU 6-axis — hindari rusuk tekan langsung |
| **`U10` (`SN74AHCT1G125`)** | `Top` | `(54.80, 60.30)` | `180°` | Buffer 5 V LED; clearance aman di bawah keepout |
| **`FID1–3` / `TP1` / `TP2`** | `Top` | `(5.5, 5.5)`, `(126, 5)`, `(126, 62)` / `(114.6, 43.2)` / `(10, 12)` | — | Tidak perlu cutout casing (`TP2` akses servis internal) |

---

## 3. Z-Stackup, Manajemen Panas & Dudukan `M8`

### Tinggi Total (`Z`)
- **Konfigurasi A — `J6` standar `8.5 mm` (paling mudah dirakit, tanpa potong pin):**
  - Depan (`2.2 mm` bezel) + `MSP3520` (`5.80 mm`) + `B2B gap` (`11.04 mm`, clearance `U4 ↔ SD = +5.64 mm`) + PCB (`1.60 mm`) = **`~20.6 mm`**.
  - Belakang (`J5` + sel `21700` `~22.0 mm` + tutup baterai `2.2 mm`) = **`~24.2 mm`** → total **`~42–44.8 mm`**.
- **Konfigurasi B — `J6` low-profile `5.5 mm` (mendekati MyChron 6 `36.6 mm`):**
  - `B2B gap = 8.04 mm` (`U4 ↔ SD = +2.64 mm`, tetap bebas bentrok) → menghemat **`3.00 mm`** (**`~39–41.8 mm`**).

### Manajemen panas dengan via perimeter dan pad silikon

- Hasil pengukuran Gerber menunjukkan 5 via GND di luar pad U2 dan 8 di luar pad U6. Diameter tembaga 0,50 mm dan bor 0,25 mm. Semua via ini terhubung ke empat lapisan GND. Lebar jalur keluar pad U2 menjadi 0,88 mm ke utara dan 0,38 mm ke timur. Pada U6 lebarnya 1,44 mm ke barat dan timur.
- Targetkan jalur termal ke dinding belakang melalui pad silikon isolator listrik. Ukuran 10 × 10 × 1,5–2,0 mm dan konduktivitas 3–6 W/m·K masih merupakan target desain. Periksa ruang bebas terhadap komponen sekitar, sel, dudukan baterai, dan pintu servis.
- **Kontak ke dinding belakang belum terbukti.** Pada model OpenSCAD pad silikon berada di atas PCB (Z +2,4 hingga +3,9 mm). Dudukan di sisi belakang berada di bawah PCB (Z −4,0 hingga −1,8 mm) dan belum tersambung ke dinding bagian dalam (Z −20,4 mm di luar bukaan pintu). Rancang dan ukur penghubung termal serta tekanan kontak sebelum memperhitungkan pendinginan melalui casing. Jangan membebani komponen atau melenturkan PCB.
- Uji kenaikan suhu kedua IC, penurunan tegangan GND, regulasi termal dan cutoff saat pengisian dan beban konverter bersamaan dalam casing tertutup. Hasil simulasi sebelumnya belum memvalidasi revisi ini.
- Untuk `U1` (`(34.5, 52.5)` Bottom), aktifkan `CONFIG_SPIRAM_ECC_ENABLE=y` (`85 °C`) dan beri ruang/pad tipis pada **kaleng RF logam saja** (bukan di area antena `Y ≥ 62.3 mm`).
- **Batas ICHG dari pemilik** adalah 1,0 A secara default, maksimum 1,5 A hanya di ruangan sejuk, dan 2,0 A dilarang. Titik uji simulasi casing tertutup tetap 960 mA dengan IINDPM ≤ 1,2 A dan cutoff TS WARM (~44,6 °C).

### Dudukan Belakang `M8` (Tahan Getaran Gokart)
- **JANGAN** menanam mur/stud `M8` langsung di `Battery_Door` yang tipis.
- **2 opsi paling aman & bebas zona antena:**
  1. **Boss samping-kanan terintegrasi** di `Rear_Shell` pada **`(96.0, 52.0)`** (di luar `J5`, di luar `BT1` `X_max=82`, dan `+37.5 mm` jauh dari keepout antena `U1`!) — berisi hex pocket `M8` (`13 mm AF`) + insert logam.
  2. **Jembatan eksternal seimbang (*recommended* utk gokart):** pelat/jembatan PA6-CF / aluminium `3 mm` yang bertumpu di tepi `Rear_Shell` (di luar bukaan `Battery_Door`) agar posisi **stud `M8 × 25 mm`** tepat berada di pusat gravitasi **`(66.0, 34.0)`**.

---

## 4. BOM Mekanis & Pengaturan 3D Print

### Material & Parameter Slicer
- **Casing utama (`Front_Shell`, `Rear_Shell`, `Battery_Door`):** **ASA** atau **PETG** *(jangan PLA — melunak `>55 °C` di kabin/sirkuit panas!)*. Untuk balap/gokart berat: **PA6-CF / PETG-CF**.
- **Layer height:** `0.20 mm` (shell utama), `0.12 mm` (plunger tombol & alur gasket), **`4 perimeters`**, infill **`30–40% Gyroid`**.
- **Gasket & tutup port:** **TPU 95A** (`0.16 mm`, `100%` infill).
- **LED Diffuser:** **PETG Clear** (`100%` rectilinear searah panjang bar) atau **akrilik frosted `2.0 mm`** potong laser.

### Daftar Fastener & Komponen Non-Print
- `4×` Heat-set brass insert **`M3 × 4 × 5 mm`** (boss `Front_Shell`) + `4×` **`M3`** (`Battery_Door`).
- `4×` Baut **`M3` SS304** (panjang **`M3 × 18`–`M3 × 22`** tergantung `J6 5.5` vs `8.5 mm`) + `4×` baut **`M3 × 8`** utk `Battery_Door`.
- `1×` Stud **`M8 × 25 mm`** SS304 + mur **`M8 Nyloc`** (atau bracket 4-baut M4).
- `1×` **O-ring silikon** tipis utk leher SMA `J2`.
- `2×` **Silicone thermal pad** `10 × 10 × 1.5–2.0 mm` (`3–6 W/m·K`) utk `U2` & `U6`.

---

## 5. Cara Pakai Skrip 3D Pendamping

### A. OpenSCAD — `RaceBox_Phase56_Enclosure_Parametric.scad`
1. Buka file di **OpenSCAD** (`2021.01+`).
2. Ubah variabel **`PART`** di baris atas:
   - `"assembly"` → preview rakitan utuh (set **`EXPLODE_MM = 25`** utk exploded view, atau **`CROSS_SECTION_Y = 34`** utk belah melintang).
   - `"test_fit_jig"` → cetak **paling pertama** (~20 menit!) utk cek fisik `M3_1..4`, `U1` notch, `J1–J4`, `LED1–5`, `SW1–4`, `BZ1`!
   - `"front_shell"`, `"rear_shell"`, `"battery_door"`, `"led_diffuser"`, `"button_caps"`, `"pcb_mockup"` → render (`F6`) & export **`STL`** satu per satu.
3. Parameter penting yang tinggal disesuaikan setelah ukur pakai *caliper*: `J6_HEIGHT_MM` (`8.5` atau `5.5`), `CELL_BAY_DEPTH` (`23.0`), `M8_MOUNT_STYLE` (`"bridge"` atau `"offset_boss"`).

### B. Blender — `RaceBox_Phase56_Blender_Assembly.py`
1. Export masing-masing part ke `.stl` (dari OpenSCAD) **atau** `.glb`/`.gltf` (dari SolidCraft) ke folder `~/RaceBox_CAD/` (script otomatis menerima `.glb`, `.gltf`, dan `.stl`!).
2. Jika folder masih kosong, script otomatis membuat **dummy box skala 1:1 akurat Phase 5.6** lengkap dengan notch `U1` & LED `62–90 mm`.
3. Tekstur PCB otomatis diambil dari `hardware/output/pcb1-phase5.6-perimeter-20270102/top.png` di repo lokal!
4. Jalankan di Blender (`Scripting → Open → Run Script`) atau headless:
   ```bash
   blender --background --python hardware/mechanical/RaceBox_Phase56_Blender_Assembly.py
   ```
   Output: animasi **15 detik (450 frames @ 30 fps, `1920×1080`)** mencakup hero shot, exploded view Z, orbit belakang, assembly kembali, & *sweep* 5 shift-light LED.

---

## 6. Checklist Sebelum Cetak Full Shell
- [ ] Ukur pakai **caliper** tinggi riil **`BH-21700-B1BJ001` + sel `21700`** dan **`CR1220-A1`** → sesuaikan `CELL_BAY_DEPTH` di skrip `.scad` & isi `max_component_height_bottom_mm` di `hardware/interface-contract.json`.
- [ ] Cetak **`PART = "test_fit_jig"`** dulu dan cocokkan dengan PCB revisi via perimeter + layar `MSP3520` begitu PCB tiba.
- [ ] Pastikan `M8` insert/stud **≥ 15 mm jauh dari keepout antena `U1` (`X = 10..58.5, Y ≥ 62.2 mm`)**.
- [ ] Pastikan kabel **`RT1`** (`103AT-2`) masuk lewat alur NTC dan menempel rapat ke dinding sel `21700` tanpa terjepit `Battery_Door`.

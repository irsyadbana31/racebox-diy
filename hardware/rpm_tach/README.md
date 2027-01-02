# RaceBox External Capacitive Ignition Tachometer — RPM Pod v1.0

> **Status:** Schematic & BOM design specification ready for EasyEDA Pro / KiCad capture (Phase 6 add-on — **PCB utama RaceBox `c3cac6f` tidak diubah**).
> **Referensi:** [`TheAngryRaven/DovesDataLogger/TACHOMETER/good_schematic.PDF`](https://github.com/TheAngryRaven/DovesDataLogger/tree/master/TACHOMETER) (*Capacitive Ignition Tachometer for Gokart, Single Cylinder 2-Stroke up to 15,000 RPM*, Wang v1.0).
> **Target konektor RaceBox:** `J4` (`SM04B-SRSS-TB(LF)(SN)`, JST SH1.0 4P, LCSC `C160404`).

---

## 1. Gambaran Rangkaian & Diagram Skematik (ASCII)

Rangkaian ini mendeteksi pulsa tegangan tinggi dari kabel busi secara **non-kontak** (*capacitive pickup*), memotong *coil ringing* secara hardware (`τ = R2 × C2 = 0,51 ms`), merapikan tepi sinyal dengan **Schmitt trigger (`SN74LVC1G14DBVR`)**, dan memisahkan noise EMI dengan **split ground + dual ferrite bead (`FB1/FB2`)** sebelum masuk ke `J4` RaceBox.

```text
  [SENSOR DOMAIN: GND / VDD_3V3]                               |  [MCU DOMAIN: GND_MCU / VDD_3V3_MCU]
                                                               |
  High-Voltage Plug Wire                                       |
    (non-contact capacitive)                                   |
           |                                                   |
           v                                                   |
    +--------------+                                           |
    | J1 ANT_PAD   |   R4 (100k, 0805)                         |
    | 10 x 10 mm   |---[====]---+---> Q1_BASE                  |
    | (copper-free |            |                              |
    |  backside!)  |         [R5 1.6M]   D1 (BAV99)*           |
    +--------------+          (0805)    (clamp neg. spike)     |
                                |         ^                    |
                                |         | A -> GND           |
                               GND       GND                   |
                                                               |
     VDD_3V3 ---[R1 10R]---+---[R2 510k]---+                   |
                           |               |                   |
                        [C1 0.1uF]      [C2 1nF]  (T=0.51 ms)  |
                           |               |                   |
                          GND             GND                  |
                                           |                   |
                           PULSE_IN -------+---->| U1.2 (A)    |   VDD_3V3_MCU <--- J2.1 / J3.3
                                           |     | SN74LVC1G14 |        |           (RaceBox J4.1: 3V3_SYS)
                  Q1 (MMBT3904)            |     |   (SOT-23-5)|     [C7 0.1uF]
                  C(3) --------------------+     | U1.4 (Y) ---+--[R3 10R]---+---> PULSE_RPM (J2.3 / J3.2)
                  B(1) <--- Q1_BASE              | U1.5 (VCC)  |             |     (RaceBox J4.3: EXT_IO1)
                  E(2) ---> GND                  | U1.3 (GND)  |          [C3 0.1uF]
                                                    |     |                  |
                                                VDD_3V3  GND                GND
                                                   |
                                                [C4 0.1uF] -> GND
                                                               |
  POWER & SPLIT-GROUND FILTER:                                 |
     VDD_3V3 ----+----[FB1 BLM18KG221SH1D]---------------------+----> VDD_3V3_MCU (J2.1 / J3.3)
                 |                                             |
              [C5 10uF] || [C6 0.1uF]                          |      (J2.2 / J3.1) GND_MCU
                 |                                             |          |
                GND ----[FB2 BLM18KG221SH1D]-------------------+----------+ (RaceBox J4.2: GND)
```

> **\*Catatan penting pinout `D1` (`BAV99`, SOT-23-3) sebelum capture EasyEDA/KiCad:**
> Pada PDF referensi asli, `D1` diberi simbol dengan satu kaki bertanda `X` (NC) dan hanya satu dioda aktif yang menjepit **`Q1_BASE` (Cathode) ← `GND` (Anode)** untuk membuang lonjakan negatif kabel busi (mencegah `V_BE` reverse breakdown pada `Q1`).
> **Periksa pinout fisik BAV99 standar:** Pin 1 = Anode (D1), Pin 2 = Cathode (D2), Pin 3 = Common (K1 + A2).
> - Untuk fungsi clamp negatif saja (`GND` → `Q1_BASE`): hubungkan **Pin 1 (`A1`) ke `GND`**, **Pin 3 (`K1`) ke `Q1_BASE`**, dan **Pin 2 (`K2`) dibiarkan NC** (atau ke `VDD_3V3` bila ingin clamp positif juga ke rail — pastikan dengan simulasi terlebih dahulu karena lonjakan positif tidak boleh mengangkat `VDD_3V3`!).
> - *Alternatif bersih:* Gunakan single switching diode **`1N4148WS` / `BAS16` (SOD-323)** bila hanya butuh satu dioda clamp negatif, atau tetap pakai **`BAV99` (SOT-23-3)** agar 100% kompatibel footprint dengan referensi.

---

## 2. Interface Langsung ke RaceBox Phase 5.6 (`J4` SH1.0 4P)

Terverifikasi langsung dari `hardware/output/pcb1-phase5.6-hasl-20270102/schematic.asc` & `bom_jlc.csv`:

| Pin `J4` RaceBox | Net RaceBox | Proteksi di PCB RaceBox | Pin `J2` RPM Pod | Net RPM Pod | Fungsi |
|---|---|---|---|---|---|
| **Pin 1** | `3V3_SYS` (`3,45 V`) | Power rail `U6` | **Pin 1** | `VDD_3V3_MCU` | Catu daya modul (arus `<2 mA`) |
| **Pin 2** | `GND` | Shield / return | **Pin 2** | `GND_MCU` | Ground referensi MCU |
| **Pin 3** | `EXT_IO1` | `D4` (`PESD3V3S1BA`) + `R5` (`220 Ω`) → `EXT_IO1_MCU` | **Pin 3** | `PULSE_RPM` | Output pulsa digital (`active-low` saat busi memercik) |
| **Pin 4** | `EXT_IO2` | `D5` (`PESD3V3S1BA`) + `R6` (`220 Ω`) → `EXT_IO2_MCU` | **Pin 4** | `NC` | Cadangan (suhu air / beacon Phase 6+) |

*(Konektor tambahan opsional `J3` `TH_PAD` 3-pin pitch `2,54 mm`: Pin 1 = `GND_MCU`, Pin 2 = `PULSE_RPM`, Pin 3 = `VDD_3V3_MCU` — identik dengan referensi untuk uji bangku pakai kabel jumper.)*

### Catatan Tegangan Kerja
- `SN74LVC1G14DBVR` mendukung `VCC = 1,65–5,5 V` → sangat aman bekerja langsung pada **`3V3_SYS = 3,45 V`** dari RaceBox `J4.1` (termasuk high corner `3,58 V`).
- Nilai `R5` seri (`220 Ω`) di sisi RaceBox + `R3` (`10 Ω`) di sisi modul membentuk proteksi arus aman ke GPIO ESP32-S3.

---

## 3. Cara Kerja & Perhitungan Timing

1. **Pickup kapasitif (`J1` → `R4 = 100 kΩ` → `Q1`):**
   - Lilitan kabel (*sense wire* / klem induktif "horse shoe") diletakkan di dekat pad tembaga `J1 ANT_PAD` (non-kontak, jarak dielektrik/heatshrink tipis).
   - `R4 = 100 kΩ` (0805) membatasi arus lonjakan tegangan tinggi; `R5 = 1,6 MΩ` (0805) membuang muatan statis; `D1` menjepit ayunan negatif agar `Q1` tidak rusak.
2. **Pulse shaping & hardware ringing blanking (`R2 = 510 kΩ`, `C2 = 1 nF`):**
   - Saat percikan busi memicu `Q1` ON, `C2` langsung terbuang ke `0 V` (`PULSE_IN = LOW`, sehingga output `U1.4` naik ke `HIGH`).
   - Setelah percikan lewat, `C2` diisi ulang lewat `R2`: konstanta waktu **`τ = R2 × C2 = 510 kΩ × 1 nF = 0,51 ms`**.
   - Dengan ambang positif Schmitt `VT+ ≈ 0,56 × VCC` (`SN74LVC1G14`), lebar pulsa efektif ≈ **`0,42–0,60 ms`** (tergantung `VT+` dan suhu):
     - **Pada 15.000 RPM (2-tak, 1 pulsa/rev):** periode antar percikan = **`4,00 ms`** → *duty cycle* hanya `~13%`, sangat lega!
     - **Pada 18.000 RPM (2-tak):** periode = **`3,33 ms`** → masih sangat aman!
   - *Bandingkan dengan desain lama 5 ms:* desain `0,51 ms` ini bebas mentok di 9.800 RPM sambil tetap menelan *coil ringing* tegangan tinggi yang umumnya selesai dalam `<0,2–0,4 ms`.
3. **Output EMI filter (`R3 = 10 Ω`, `C3 = 0,1 µF`):**
   - `τ = 1,0 µs` — meredam spike RF tajam di kabel menuju `J4` tanpa membulatkan tepi pulsa RPM.
4. **Filter daya & split ground (`FB1`, `FB2 = BLM18KG221SH1D`):**
   - `220 Ω @ 100 MHz` memblokir noise frekuensi tinggi koil busi masuk ke rail `3V3_SYS` & `GND` RaceBox.

---

## 4. Batasan Jujur: Ferrite Split vs Isolasi Galvanik Penuh

Sesuai catatan penulis `DovesDataLogger/README.md`:
- Skematik **`good_schematic.PDF`** ini **tidak memakai isolated DC-DC (`MIE1W0505BGLVH`) maupun optocoupler** — isolasinya mengandalkan **coupling non-kontak kapasitif** di `J1` + **split ground + ferrite bead (`FB1/FB2`)**.
- **Kelebihan:** jauh lebih murah (`<$2–3` part/board), sangat kecil (`~36 × 14 mm`), arus sangat rendah (`<2 mA`), dan sudah dirancang khusus untuk 15.000 RPM.
- **Risiko yang wajib diuji di gokart asli:** jika *sense wire* terpasang terlalu kencang atau isolasi kabel busi retak (*spark leak*), *common-mode transient* masih bisa melompati `FB2` dan mengganggu `ESP32-S3`/`NEO-M9N`.
- **Opsi hardening Phase 6.1 (jika uji lintasan menemukan reset/noise):** tambahkan versi terisolasi galvanik penuh menggunakan `B0303S-1W` / `MIE1W0505BGLVH` + optocoupler cepat (`6N137` / `TLP2361`).

---

## 5. Panduan Layout PCB (2-Layer, JLCPCB Economic PCBA + HASL)

- **Ukuran board target:** **`36,0 × 14,0 mm`**, 2-layer FR-4 `1,6 mm`, HASL, 1-sisi Top SMT (murah & mudah dibungkus *heatshrink* + resin *potting* / casing kecil).
- **Area `J1 ANT_PAD` (kiri board):**
  - Ukuran pad tembaga polos ≈ **`10,0 × 10,0 mm`** (tanpa solder mask atau tertutup soldermask tipis — tutup soldermask lebih aman dari sentuhan langsung).
  - **WAJIB bebas tembaga (keepout GND & signal)** di layer Bottom tepat di bawah `J1` + margin keliling **`≥ 2,0 mm`**!
- **Clearance tegangan tinggi:** gunakan paket **`0805`** untuk **`R4` (`100 kΩ`)** dan **`R5` (`1,6 MΩ`)**; beri jarak aman antara area `J1/R4` dan bidang `GND` (`≥ 1,0–1,5 mm`).
- **Pemisahan ground (penting!):**
  - Sisi kiri board (di bawah `D1, R5, Q1, C1, C2, U1, C3, C4, C5, C6`) = pour **`GND`**.
  - Sisi kanan board (konektor `J2` / `J3` + `C7`) = pour **`GND_MCU`**.
  - **Satu-satunya jembatan** antara `GND` dan `GND_MCU` adalah **`FB2`** (dan `FB1` untuk `VDD_3V3` ↔ `VDD_3V3_MCU`). Beri celah kosong `≥ 1,0 mm` di antara kedua bidang ground tersebut.
- **Test points:** `TP_VDD3V3`, `TP_PULSE_IN`, `TP_PULSE_RPM`, `TP_GND` (pad `1,0–1,5 mm` untuk osiloskop).

---

## 6. Rekomendasi Firmware ESP32-S3 (`EXT_IO1_MCU`)

- Gunakan peripheral **MCPWM Capture** atau **PCNT + timer `esp_timer` (µs)** pada **rising edge** (pulsa aktif HIGH saat busi memercik).
- Tambahkan **software blanking / dead-time `2,0 ms`** (setelah 1 tepi naik terdeteksi, abaikan semua tepi dalam `2,0 ms` berikutnya):
  - Aman sampai **`30.000 RPM` (2-tak, 1 pulsa/rev)** atau **`15.000 RPM` (wasted spark 2×/rev)**.
  - Otomatis menyaring sisa *coil ringing* jika ada yang lolos dari `0,51 ms` hardware RC.
- Gunakan **median filter 3–5 sampel** untuk tampilan angka RPM di layar `MSP3520` agar tidak berkedip.

---

## 7. Isi Folder `hardware/rpm_tach/` & Langkah Selanjutnya

- [README.md](README.md) — spesifikasi rangkaian, diagram skematik, & panduan layout/firmware.
- [bom_jlc.csv](bom_jlc.csv) — daftar komponen & package JLCPCB *(cek stok & harga live LCSC sebelum order!)*.
- [netlist_contract.json](netlist_contract.json) — netlist & aturan keepout machine-readable siap di-capture di EasyEDA Pro / KiCad.
- [rpm_tach_sim.cir](rpm_tach_sim.cir) — netlist simulasi `ngspice` untuk verifikasi *pulse shaping* `15.000 RPM` & *coil ringing rejection*.

**Checklist uji bangku sebelum dipasang di gokart:**
- [ ] Simulasi `rpm_tach_sim.cir` di `ngspice` (verifikasi 1 pulsa bersih per percikan pada 3.000 / 9.000 / 15.000 RPM).
- [ ] Cek stok live LCSC untuk semua baris `bom_jlc.csv` (terutama `U1`, `D1`, `Q1`, `FB1/FB2`, `J2`).
- [ ] Uji bench memakai sinyal pulsa teredam → cek `TP_PULSE_IN` & `TP_PULSE_RPM` di osiloskop.
- [ ] Uji jalan di gokart bersama **RaceBox + GPS `NEO-M9N` aktif** (pastikan jumlah satelit/C/N0 tidak turun & ESP32 tidak reset!).

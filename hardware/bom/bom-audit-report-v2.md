# Laporan Audit BOM v2 & Rekonsiliasi Skematik v3 — RaceBox DIY Compact

**Tanggal:** 2026-12-22  
**File BOM:** [racebox-diy-bom-v2.csv](file:///data/user/0/id.vern.antigravity.turbo/files/home/repos/racebox-diy/hardware/bom/racebox-diy-bom-v2.csv)  
**File Skematik PDF (6 Sheet A3):** [racebox-diy-schematic-v3.pdf](file:///data/user/0/id.vern.antigravity.turbo/files/home/repos/racebox-diy/hardware/output/v3/racebox-diy-schematic-v3.pdf)  
**Status Live Stock JLCPCB (`auditBomAndStock`, `strictLiveStock: true`, `minStock: 10`):** **`0 error, 0 warning`**

---

## 1. Ringkasan Komponen & Rekonsiliasi 1-to-1

| Metrik | Nilai |
| :--- | :---: |
| Total simbol pada Skematik v3 (6 sheet) | **117** |
| Komponen SMD JLCPCB PCBA (`racebox-diy-bom-v2.csv`) | **115** *(cocok 1-to-1, 0 phantom, 0 hilang)* |
| Konektor *manual / non-PCBA* (`J_BAT`, `J_LCD`) | **2** |
| Baris BOM unik (`basicCount` / `extendedCount`) | **57** (`19` Basic / `38` Extended) |
| Ketidakcocokan kode LCSC Skematik ↔ BOM | **`0`** |
| Error / Warning audit stok *live* JLCPCB | **`0` / `0`** |

> [!NOTE]
> Tujuh designator cadangan dari draf awal (`C28, C29, R24, R25, R39, R40, R41`) telah dibersihkan sehingga setiap designator di BOM v2 terpasang nyata pada Skematik v3.

---

## 2. Daftar Perbaikan Audit Kritis (v2 → v3)

Audit datasheet resmi atas 8 *close-up screenshot* Skematik v2 menemukan dan memperbaiki seluruh isu elektrik berikut:

1. **`U6 TPS63020DSJR` (`C15483`, VSON-14-EP):** Pinout dikoreksi penuh (`1=VINA`, `2=GND`, `3=FB`, `4,5=VOUT`, `6,7=L2`, `8,9=L1`, `10,11=VIN`, `12=EN`, `13=PS/SYNC → GND`, `14=PG → NC`, `EP=PGND`). `Vout = 0.5 × (1 + 576k/100k) = 3.380 V`.
2. **`U8 TPS61023DRLR` (`C919459`, SOT-563):** Pinout dikoreksi penuh (`1=FB`, `2=EN`, `3=VIN`, `4=GND`, `5=SW`, `6=VOUT`). `Vout = 0.6 × (1 + 732k/100k) = 4.992 V` (`0,16%`).
3. **`U2 BQ25601RTWR` (`C468236`, WQFN-24-EP):** Pinout lengkap 24 pin + EP (`3=PG#`, `4=STAT`, `7=INT#`, `8,10=NC` ditandai NC), `BTST(21)-SW(19,20)` ditambah **`C30 = 47 nF` (`C77017`)**, `REGN(22)` **`C17 = 4.7 µF` (`C1705`)**, `PMID(23)` `10 µF`, `VBUS(24)` `1 µF`, serta pembagi JEITA **`TS` (`R34 = 5.23k C25907`, `R35 = 30.1k C29402`, `RT1 = 10k NTC`)**.
4. **Proteksi Baterai `21700` (`U9 DW01A` + `Q1 FS8205A` + `F1/D2/Q2`):** Net **`B_NEG`** (kutub negatif sel mentah) **dipisah total** dari `GND` sistem (`P-`), pin `OC(3)`/`OD(1)` sesuai datasheet, ditambah resistor sense **`R8 = 1k` (`C11702`)**, serta proteksi polaritas terbalik dua-arah aman **`F1` PTC `2.5A/6V` (`C20803`) + `D2` `SS34` crowbar (`C8678`)** mendahului `Q2 AO4407A`.
5. **LED Bar `LED1–LED5 SK6812SIDE-A` (`C5378721`):** Pinout dikoreksi (`1=DIN`, `2=VDD 5V_LCD`, `3=DOUT`, `4=VSS/GND`), ditambah level shifter **`U10 SN74AHCT1G125DBVR` (`C7484`)** 3.3V→5V + damping **`R31 = 330 Ω` (`C25104`)** + 5× decoupling **`C33–C37 = 100 nF`**.
6. **Backlight `MSP3520` Pin 8 (`LED`):** **`Q3` low-side inverting dihapus** karena Pin 8 `MSP3520` masuk ke transistor NPN `J3Y/S8050` (*active-HIGH* 3.3V). Kini dikendarai langsung oleh `GPIO4` lewat **`R32 = 330 Ω` (`C25104`) + `R19 = 10k` pull-down boot**.
7. **Buzzer Elektromagnetik `BZ1 MLT-5020` (`C94598`):** Karena berupa koil induktif (~`12 Ω`, ~`100 mA`), wajib ditambah dioda flyback **`D6 1N4148WS` (`C2128`)** paralel koil + **`R33 = 1k`** pembatas arus gate `Q4 AO3400A`.
8. **Kelengkapan Pin IC & ESD:** `U3 MAX17048G+T10` (`CTG=1` & `QSTRT=6` → `GND`), `D1 USBLC6-2SC6` (*flow-through* `1–6` & `3–4`), `U5 ICM-42688-P` (Pin `7 RESV` & Pin `9 INT2` → `GND`, `2,3,10,11` NC), `U1 ESP32-S3-WROOM-1-N16R8` (tabel pin terlarang `IO3/IO45/IO46/IO35–37`), `J3 TF-01A` (pull-up 10k `R36–R38` pada `DAT1/DAT2/DAT3`), dan footprint opsional RF ESD **`D7 PESD5V0U1BL` (`C2922533`, `0,3 pF`)**.

---

## 3. Peringatan Penting Komponen Manual (Pasca-PCBA)

> [!WARNING]
> **Baterai Backup GNSS `BT1` (`CR1220-A1`, `C48601334`):** Karena `D3 BAT54CLT1G` (*common-cathode*) **memblokir arus cas balik** dan `R7 = 0 Ω` (`C17168`), **WAJIB pasang baterai PRIMER `CR1220` (3V non-rechargeable) SAJA** — **JANGAN pasang `ML1220`**. Daya `V_BCKP` aktif `≈ 3,08 V` dari `3V3_SYS` (`0 µA` tarik dari koin) dan berpindah mulus ke `≈ 2,70 V` saat unit mati (`> 1 tahun` standby).

- **`J_BAT`:** Klip pegas daun baterai `21700` *unprotected flat-top* (terpasang pada casing 3D, kawat silikon `20 AWG` ke pad PCB).
- **`J_LCD`:** Header female `1×14 pin` pitch `2,54 mm` untuk modul `MSP3520` (jumper `J1` pada modul **dibiarkan terbuka / OPEN** karena disuplai `5V_LCD`).
- **`RT1` (`10k NTC B3950`):** Tempatkan dekat pad/bodi sel `21700` agar pembacaan suhu JEITA akurat.
- **`D7` (`PESD5V0U1BL`):** Opsional proteksi ESD antena aktif `u.FL`; dapat ditandai `DNP` saat pengujian sensitivitas GNSS maksimum.

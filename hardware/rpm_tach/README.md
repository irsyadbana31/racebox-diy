# RaceBox External Capacitive Ignition Tachometer — RPM Pod v2.0 (Full Isolated)

> **Status:** Customer-ready schematic & BOM specification (**v2.0 Full Galvanic Isolation `1,5 kV`**) — **PCB utama RaceBox `55dad18` tidak diubah**.
> **Referensi front-end:** [`TheAngryRaven/DovesDataLogger/TACHOMETER/good_schematic.PDF`](https://github.com/TheAngryRaven/DovesDataLogger/tree/master/TACHOMETER) (*Capacitive Ignition Tachometer for Gokart, Single Cylinder 2-Stroke up to 15,000 RPM*, Wang v1.0).
> **Target konektor RaceBox:** `J4` (`SM04B-SRSS-TB(LF)(SN)`, JST SH1.0 4P, LCSC `C160404`).

### Mengapa Di-upgrade dari v1.0 (Ferrite) → v2.0 (Full Galvanic Isolation)?
Untuk pemakaian **customer langsung di gokart balap 2-tak**, versi ferrite (`v1.0`) masih menyisakan jalur tembaga (`FB2`) antara `GND` sensor dan `GND` RaceBox sehingga *spark leak* atau *ground bounce* ±10 V+ berisiko me-reset `ESP32-S3` atau menurunkan `C/N0` GPS `NEO-M9N`.
**v2.0 memutus total seluruh jalur tembaga** dengan **Isolated DC-DC `B0303XT-1WR3` (`1,5 kV`)** + **Digital Isolator kapasitif (`CA-IS3720LS` / `NSI8220` / `ISO7720`)**, sambil mempertahankan front-end non-kontak `0,51 ms` dari referensi.

---

## 1. Diagram Skematik v2.0 (ASCII)

```text
  [SENSOR DOMAIN: GND_ISO / VDD_ISO]              ||  >= 2.5 mm ISOLATION BARRIER  ||  [HOST DOMAIN: GND_MCU / VDD_3V3_MCU]
                                                  ||    (0 copper crossing!)       ||
  High-Voltage Plug Wire                          ||                               ||
    (4-5 turns silicone wire, non-contact)        ||                               ||
           |                                      ||                               ||
           v                                      ||                               ||
    +--------------+   R4 (100k, 0805)            ||                               ||
    | J1 ANT_PAD   |---[====]---+---> Q1_BASE     ||                               ||
    | 10 x 10 mm   |            |                 ||                               ||
    | (0 Cu bottom)|         [R5 1.6M]  D1 BAV99* ||                               ||
    +--------------+          (0805)   (1:GND_ISO,||                               ||
                                |       3:Q1_BASE)||                               ||
                               GND_ISO  GND_ISO   ||                               ||
                                                  ||                               ||
     VDD_ISO --[R1 10R]--+--[R2 510k]--+          ||                               ||
                         |             |          ||                               ||
                      [C1 0.1uF]    [C2 1nF]      ||                               ||
                         |           (T=0.51ms)   ||                               ||
                      GND_ISO       GND_ISO       ||                               ||
                                       |          ||                               ||
                       PULSE_IN -------+->| U1.2  ||                               ||
               Q1 (MMBT3904)              | 1G14  ||   U3 Digital Isolator (SOIC-8)||
               C(3) -------------------+  | U1.4 -+-->| 2 INA      OUTA 7 |--------+--[R3 33R]--+--> PULSE_RPM (J2.3 / J3.2)
               B(1) <- Q1_BASE            |       ||  | 3 INB      OUTB 6 |- NC    |            |    (RaceBox J4.3: EXT_IO1)
               E(2) -> GND_ISO   VDD_ISO--+ U1.5  ||  | 1 VDD1     VDD2 8 |-+      |         [C3 1nF]   [D2 PESD3V3S1BA]
                                    |     | U1.3  ||  | 4 GND1     GND2 5 |-+--GND_MCU          |            |
                                [C4 0.1uF] GND_ISO||                        |                 GND_MCU      GND_MCU
                                    |             ||                    VDD_3V3_MCU
                                 GND_ISO          ||                        |
                                                  ||                    [C9 0.1uF] -> GND_MCU
                                                  ||                               ||
  ISOLATED 3.3V -> 3.3V POWER (1.5 kV):           ||                               ||
                                                  ||      U2 B0303XT-1WR3 (SMD)    ||
     VDD_ISO <--+-------+--[R6 220R preload*]-----||----|< 5 +Vo      +Vin 2 |<----+--[FB1 BLM18KG221SH1D]--< VDD_3V3_MCU
                |       |                         ||    |  4 0V        GND 1 |-----+-- GND_MCU            (J2.1 / J3.3)
            [C5 10uF] [C6 0.1uF]                  ||                               |                     [C7 4.7uF] || [C8 0.1uF]
                |       |                         ||                               |                        |
             GND_ISO  GND_ISO                     ||                               +-------------------- GND_MCU (J2.2 / J3.1)
```

> **\*2 Catatan Teknis Kritis Sebelum Capture EasyEDA / KiCad:**
> 1. **Preload `R6 = 220 Ω` (`0805`, `~15 mA` / `~5%` beban) wajib pada `B0303XT-1WR3`:** DC-DC *unregulated* 1 W akan menaikkan tegangan output melampaui `4,2–5,0 V` bila beban terlalu ringan (`U1` + `U3` hanya `<2 mA`). Dengan `R6 = 220 Ω` (`~50 mW`, aman jauh di bawah rating `0805 = 125 mW`), output terkunci rapi di **`~3,3–3,6 V`**, tetap jauh di bawah `abs max` `U1` (`5,5 V`) & `U3`. *(Total arus dari RaceBox `J4.1` hanya `~25–35 mA`, sangat ringan untuk `U6 TPS63020`.)*
> 2. **Pinout `D1` (`BAV99`, SOT-23-3):** Standar SOT-23 `BAV99` memiliki Pin 1 = `A1`, Pin 2 = `K2`, Pin 3 = `K1+A2`. Hubungkan **Pin 1 → `GND_ISO`**, **Pin 3 → `Q1_BASE`**, **Pin 2 → `NC`** untuk menjepit lonjakan negatif busi (`-0,7 V`).
> 3. **Verifikasi footprint `U2` (`B0303XT-1WR3`) & `U3` (`CA-IS3720LS` / `NSI8220` / `ISO7720`)** langsung dari datasheet MPN exact yang punya stok live di LCSC sebelum layout PCB!

---

## 2. Interface Langsung ke RaceBox Phase 5.6 (`J4` SH1.0 4P)

Terverifikasi langsung dari `hardware/output/pcb1-phase5.6-hasl-20270102/schematic.asc` & `bom_jlc.csv`:

| Pin `J4` RaceBox | Net RaceBox | Proteksi di PCB RaceBox | Pin `J2` RPM Pod | Net RPM Pod | Fungsi |
|---|---|---|---|---|---|
| **Pin 1** | `3V3_SYS` (`3,45 V`) | Rail `U6 TPS63020` | **Pin 1** | `VDD_3V3_MCU` | Input `U2` (`2,97–3,63 V`), arus `~25–35 mA` |
| **Pin 2** | `GND` | Shield / return | **Pin 2** | `GND_MCU` | Ground host (terisolasi `1,5 kV` dari `GND_ISO`!) |
| **Pin 3** | `EXT_IO1` | `D4` (`PESD3V3S1BA`) + `R5` (`220 Ω`) → `EXT_IO1_MCU` | **Pin 3** | `PULSE_RPM` | Output pulsa digital `3,3 V` tajam (`<20 ns` edge) |
| **Pin 4** | `EXT_IO2` | `D5` (`PESD3V3S1BA`) + `R6` (`220 Ω`) → `EXT_IO2_MCU` | **Pin 4** | `NC` | Cadangan (suhu air / beacon Phase 6+) |

*(Konektor opsional `J3` `TH_PAD` 3-pin pitch `2,54 mm`: Pin 1 = `GND_MCU`, Pin 2 = `PULSE_RPM`, Pin 3 = `VDD_3V3_MCU` untuk uji bangku cepat.)*

---

## 3. Spesifikasi Kinerja & Kenapa Lebih Baik dari Optocoupler
- **Hardware coil-ringing blanking (`R2 = 510 kΩ`, `C2 = 1 nF`):** **`τ = 0,51 ms`**, bersih hingga **`15.000–18.000 RPM` 2-tak** (tidak mentok di `9.800 RPM` seperti desain lama `5 ms`).
- **Digital isolator kapasitif (`U3` `CA-IS3720LS` / `NSI8220` / `ISO7720`) vs Optocoupler (`PC817`):**
  - Tidak mengalami degradasi kecerahan LED akibat panas mesin gokart (`-40..+125 °C`).
  - Arus sisi sensor `<1 mA` (hemat daya pada `U2` 1 W).
  - Propagation delay `<20 ns` (bahkan lebih presisi untuk pembacaan *timing* RPM per putaran).
- **Double ESD protection:** `D2` (`PESD3V3S1BA`, `C7472904`) di sisi `J2.3` modul + `D4` (`PESD3V3S1BA`) di sisi `J4.3` RaceBox.

---

## 4. Panduan Layout PCB & Finishing Customer (IP67)

- **Ukuran target:** **`42,0 × 18,0 mm`**, 2-layer FR-4 `1,6 mm`, **HASL**, **1-sisi Top SMT (Economic PCBA)**.
- **Isolation barrier (WAJIB!):**
  - Jarak bersih **`≥ 2,5 mm`** tanpa tembaga, tanpa via, dan tanpa silkscreen logam di **semua layer** antara sisi kiri (`GND_ISO` / `VDD_ISO`) dan sisi kanan (`GND_MCU` / `VDD_3V3_MCU`).
  - Hanya **`U2` (`B0303XT-1WR3`)** dan **`U3` (`SOIC-8` isolator)** yang boleh menyeberangi celah isolasi ini.
- **Area `J1 ANT_PAD` (kiri board):** `10,0 × 10,0 mm`, **bebas tembaga di layer Bottom** + margin keliling **`≥ 2,0 mm`**.
- **Resistor HV `R4`/`R5` (`0805`) & preload `R6` (`0805`):** beri ruang aman `≥ 1,0 mm` dari area `J1`.
- **Assembly & Ketahanan Lapangan Customer:**
  - Masukkan PCB ke enclosure mini lalu **pot dengan resin epoxy / PU elektronik** (tahan air, oli 2-tak, debu sirkuit, & getaran keras).
  - Kabel pickup mesin: **kabel silikon tahan panas `1,2–1,5 m`** — customer cukup lilit **4–5 putaran** di kabel busi + kabel tis (*zero wire cutting*).
  - Kabel ke `J4`: pakai **kabel shielded + *strain relief*** (jangan sampai tarikan langsung bertumpu pada konektor SH1.0 kecil).

---

## 5. Firmware ESP32-S3 (`EXT_IO1_MCU`)
- Gunakan **MCPWM Capture** atau **PCNT + `esp_timer` (µs)** pada **rising edge**.
- Aktifkan **software blanking `2,0 ms`** (aman hingga `30.000 RPM` 2-tak 1 PPR / `15.000 RPM` wasted spark 2 PPR).
- Terapkan median filter 3–5 sampel untuk tampilan RPM stabil di `MSP3520`.

---

## 6. Isi Folder & Checklist Uji Bangku
- [README.md](README.md) — spesifikasi skematik v2.0 Full Isolated, isolasi, & finishing customer.
- [netlist_contract.json](netlist_contract.json) — netlist & aturan barrier machine-readable.
- [bom_jlc.csv](bom_jlc.csv) — BOM JLCPCB *(verifikasi stok live LCSC sebelum order!)*.
- [rpm_tach_sim.cir](rpm_tach_sim.cir) — simulasi `ngspice` dengan stres **ground bounce `±15 V`** & pulsa `15.000 RPM`.

**Checklist sebelum produksi:**
- [ ] Simulasi `rpm_tach_sim.cir` (`15.000 RPM` + `±15 V` ground bounce → output `EXT_IO1_MCU` bersih).
- [ ] Cek stok live LCSC untuk `U2` (`B0303XT-1WR3`), `U3` (`CA-IS3720LS`/`NSI8220`/`ISO7720`), `R5` (`1,5–1,6 MΩ`), `U1`, `D1`, `Q1`, `J2`.
- [ ] Pastikan celah isolasi **`≥ 2,5 mm`** lolos DRC & *creepage* tanpa jalur nyasar.
- [ ] Uji bench: ukur tegangan `VDD_ISO` (harus stabil **`3,3–3,6 V`** dengan preload `R6 = 220 Ω`), lalu uji lari di gokart bersama GPS `NEO-M9N` aktif!

# Checklist Checkout JLCPCB — RaceBox DIY Compact v3 (Phase 4.3)

**Release Bundle:** `hardware/output/pcb1-phase4.3-20261226/`  
**Board:** `100.00 × 100.00 mm`, 4-Layer (`JLC04161H-3313`), 1-Sided Top SMT (`131` SMT Top + `6` DNP)  
**Gate Status:** Native DRC `0/0` · Live ERC `0 error / 6 warning (ATTRMATCHCODE)` · Cold Reopen PASS · `0` non-EP SMT via-in-pad · `make check` exit `0`

---

## 1. Upload File Bundle
- [ ] **Gerber:** `Gerber_PCB1_2026-12-26.zip` (`428,478 B`, 18 entries, SHA-256: `5f33aa5259c9381dcb36eeff010aa114162f06cc4b33a0200c3eae23a24a72a0`)
- [ ] **BOM:** `bom_jlc_smt_only.csv` (`56` baris unik / `131` part SMT Top: `18` Basic + `38` Extended; `6` DNP sudah difilter)
- [ ] **CPL:** `cpl_jlc.csv` (`137` baris, Layer `Top`/`Bottom`, `0` OOB)

## 2. Parameter Fabrikasi PCB
- [ ] **Layers:** `4 Layers` · **Dimensions:** `100.00 × 100.00 mm` (cek notch antena atas `19.2 × 5.6 mm` di Gerber preview)
- [ ] **PCB Thickness:** `1.6 mm` · **Impedance Control:** `Yes` · **Stackup:** **`JLC04161H-3313`** (CPWG 50 Ω `GNSS_RF_IN` `0.145 mm` & `USB_DP/DM`)
- [ ] **Copper Weight:** `1 oz` Outer / `0.5 oz` Inner
- [ ] **Via Covering:** **Epoxy Filled & Capped (POFV / Via-in-Pad) — WAJIB DISARANKAN** untuk thermal EP array `U2_25` (`5×` vias, charger 2A) dan `U6_15` (`3×` vias, buck-boost). **Jangan asal turun ke Tented:** meski `0` non-EP SMT via-in-pad, via EP yang tidak diisi tetap berisiko menyedot solder saat reflow dan mengurangi sambungan termal/ground `U2`/`U6`. Cek total biaya & tipe PCBA (Economic vs Standard) di form JLCPCB saat memilih **POFV + ENIG**.
- [ ] **Surface Finish:** **ENIG** (disarankan untuk QFN `0.5 mm` `U2/U5/U6`, `SOD-962` `D7`, dan castellated `U1`) · **Remove Order Number:** `Yes`
- [ ] **Vias:** `379` vias (termasuk `115× 0.203 mm` / `8 mil` — cek tier biaya via 4-layer saat checkout)

## 3. Parameter PCBA (1-Sided Top SMT)
- [ ] **PCBA Type:** `Economic PCBA`
- [ ] **Assembly Side:** **`Top Side` ONLY** (`131` SMT di Top, `0` SMT di Bottom)
- [ ] **Tooling Holes:** `Added by JLCPCB` · **Confirm Parts Placement:** `Yes`

## 4. Verifikasi BOM Matcher & Placement Viewer
- [ ] Pastikan 3 kode LCSC tersinkron: `C15 = C1546` (Basic), `C17 = C19666` (Basic), `U4 = C49652916` (`NEO-M9N-00B-00`)
- [ ] Pastikan part utama Phase 4.2/4.3: `Q2/Q3 = C15127` (`AO3401A` Basic), `LED1–5 = C2886570` (`SK6812mini-012`), `D7 = C461221`, `U5 = C22461202`
- [ ] Cek orientasi Pin 1 & polaritas di JLCPCB 2D/3D Placement Viewer (`U2–U11`, tantalum `C1/C2`, dioda `D1–D8`, `LED1–LED5`)
- [ ] Abaikan peringatan clip silkscreen tepi (`GTO` barrel `J2` di `Y = 109.39 mm`, `GBO` outline `U1` di `Y = 100.89 mm` — otomatis di-clip JLCPCB)

## 5. Hand-Solder 6 Part DNP (Setelah Board Tiba)

| Ref | Komponen | LCSC | Sisi | Posisi (mm) | Rotasi | Catatan |
|---|---|---|---|---:|---:|---|
| **`U1`** | `ESP32-S3-WROOM-1-N16R8` | `C2913202` | Bottom (`B`) | `(23.00, 84.50)` | `180°` | Hand-solder castellated; antena pas di notch |
| **`J5`** | `BH-21700-B1BJ001` | `C20606791` | Bottom (`B`) | `(51.50, 44.00)` | `0°` | Holder 21700; cek polaritas `BAT_RAW` / `B_NEG` |
| **`BT1`** | `CR1220-A1` | `C48601334` | Bottom (`B`) | `(68.50, 68.00)` | `0°` | Coin cell backup `NEO-M9N` |
| **`J2`** | `KH-SMA-KE8-G` | `C530661` | Top (`T`) | `(88.00, 97.20)` | `0°` | SMA-J antena aktif `QUESCAN QU1712B` |
| **`J6`** | `HDR-TH_14P-P2.54-V-F-2` | `C54803364` | Top (`T`) | `(3.00, 52.17)` | `270°` | Header female 14-pin `MSP3520` 3.5" SPI TFT |
| **`TP1`** | `5017` (Test Point) | `C9900015874` | Top (`T`) | `(93.50, 56.69)` | `0°` | Opsional; pad `GPS_SAFEBOOT_N` terbuka (`0.52 mm` dari `U4.1`) |

# RaceBox DIY Compact

Standalone **25 Hz GPS lap timer, drag meter & telemetry logger** — **ESP32-S3**, **u-blox NEO-M9N**, **ST LSM6DSV32X**, **3.5" SPI TFT**, **21700** cell, 4-layer JLCPCB PCB (`110.0 × 79.5 mm`, `JLC04161H-3313`).

> **Status (25 Dec 2026):** **Phase 4 release-ready** — Schematic `ERC 0/0`, PCB1 `DRC 0/0`, `D7` GNSS ESD populated (`PESD5V0R1BSFYL` `C461221`, 0.10 pF), RF CPWG tuned to **49.79 Ω** (`0.145 mm`), all critical IC/MOSFET/diode pinouts verified, and Gerber/BOM/CPL/Schematic exported & raster-verified (`0.00000%` copper in `ESP32_ANT_KEEPOUT`).
> Full gate report: [`docs/2026-12-25-phase4-d7-rf-pinout-gate.md`](docs/2026-12-25-phase4-d7-rf-pinout-gate.md).

## Locked architecture (25 Dec 2026)

| Subsystem | Spec |
|---|---|
| MCU | `ESP32-S3-WROOM-1-N16R8` (`C2913202`), **DNP + hand-solder castellated** |
| GNSS | `u-blox NEO-M9N-00B` (`C49652916`), 25 Hz, 4-constellation |
| Antenna + RF | **QUESCAN QU1712B** (SMA-J, 3–6 V ≤40 mA, LNA 30 dB), `D7` `PESD5V0R1BSFYL` (`C461221`, 0.10 pF, 5 V), 50 Ω CPWG (`0.145 mm` → `49.79 Ω` on `JLC04161H-3313`) |
| IMU | **ST `LSM6DSV32XTR`** (`C22461202`, `LGA-14L`, 4-wire SPI) |
| Fuel gauge | `MAX17048G+T10` (`C2682616`) |
| Power | `BQ25601` charger (`R44` `PSEL` pull-up), `DW01A` + `2× FS8205A` (`OD`/`OC` fixed), `TPS63020` `3V3_SYS` at `3.450 V` (`R29` 590k `C46007`, ≤3.58 V worst-case for ESP32-S3), `TPS7A2033` `3V3_RF`, `TPS61023` 5 V boost, KEMET KO-CAP `C1/C2` (`C600583`) |
| Display / Storage | MSP3520 3.5" SPI TFT + microSD (`TF-01A`) + 4× SK6812 LEDs + buzzer |

## Latest release artifacts (25 Dec 2026 — Phase 4)

Folder: [`hardware/output/pcb1-phase4-20261225/`](hardware/output/pcb1-phase4-20261225/)

- **Gerber (4-layer + Excellon drills):** [`gerbers.zip`](hardware/output/pcb1-phase4-20261225/gerbers.zip)
- **Checkout BOM (JLCPCB):** [`bom_jlc_basic_opt_20261225.csv`](hardware/output/pcb1-phase4-20261225/bom_jlc_basic_opt_20261225.csv) — **57 rows / 132 SMT refs** (`U4 → C49652916`, `C15 → C1546`, `C17 → C19666`, `D7 = C461221`; 5 DNP: `J2, J5, J6, TP1, U1`)
- **Pick & Place (CPL):** [`cpl.csv`](hardware/output/pcb1-phase4-20261225/cpl.csv) — 137 refs, 0 OOB, 0 centroid mismatches
- **Schematic PDF (6 sheets, native EasyEDA Pro):** [`racebox_v3_schematic_phase4_20261225.pdf`](hardware/output/pcb1-phase4-20261225/racebox_v3_schematic_phase4_20261225.pdf)
- **Netlist & Verification:** [`racebox_v3_native_netlist_phase4_20261225.asc`](hardware/output/pcb1-phase4-20261225/racebox_v3_native_netlist_phase4_20261225.asc), [`gerber_verify_report.json`](hardware/output/pcb1-phase4-20261225/gerber_verify_report.json), [`manifest.json`](hardware/output/pcb1-phase4-20261225/manifest.json), overlays in [`inspect/`](hardware/output/pcb1-phase4-20261225/inspect/)

## Gate & decision logs

- [`docs/2026-12-25-phase4-d7-rf-pinout-gate.md`](docs/2026-12-25-phase4-d7-rf-pinout-gate.md) — Phase 4 (`D7`, 50 Ω CPWG, `U7` headroom, pinouts)
- [`docs/2026-12-24-phase1-to-3-release-gate.md`](docs/2026-12-24-phase1-to-3-release-gate.md) — Phase 1–3 archive
- [`docs/2026-12-23-keputusan-terkini.md`](docs/2026-12-23-keputusan-terkini.md) — Architecture lock log

## Historical / reference

- Previous release archive: `hardware/output/pcb1-phase3-20261224/`
- Early schematic v3 draft & legacy BOM v2 (**do not order**): `hardware/output/v3/`, `hardware/bom/`
- Datasheets & typical circuits: `hardware/datasheets/`

## Roadmap

- [x] Phase 1–3: Schematic audit fixes (`ERC 0/0`), 4-layer PCB1 layout (`DRC 0/0`), Gerber/BOM/CPL raster gate
- [x] Phase 4: Populate `D7` (`C461221`), tune RF CPWG to `49.79 Ω`, verify pinouts & headroom, export final bundle
- [ ] JLCPCB checkout (`JLC04161H-3313`) & hardware bring-up
- [ ] Firmware (UBX 25 Hz, LSM6DSV32X fusion, SD logging, UI)
- [ ] Enclosure & mounting

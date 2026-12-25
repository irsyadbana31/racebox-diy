# RaceBox DIY Compact

Standalone **25 Hz GPS lap timer, drag meter & telemetry logger** — **ESP32-S3**, **u-blox NEO-M9N**, **ST LSM6DSV32X**, **3.5" SPI TFT (`MSP3520` direct-mount)**, **21700** cell, 4-layer JLCPCB PCB (`110.00 × 82.00 mm`, `JLC04161H-3313`).

> **Status (25 Dec 2026):** **Phase 4.1 (OPSI B: Direct-Mount MSP3520) release-ready** — Schematic `ERC 0/0` (6/6 sheets), PCB1 `DRC 0/0`, `4/4` pours rebuilt (`GBL` keepout pullback **`1.0100 mm`**), 4× NPTH M3 `Ø3.20 mm` + keepout `Ø6.5 mm`, `J5` battery holder dipindah ke **Bottom (`B`)**, seluruh **132 komponen SMT JLCPCB di Top (`T`)** (1-sided PCBA), `U6.13 (PS/SYNC) → VSYS` (forced PWM), `D7 = PESD5V0R1BSFYL` (`C461221`, `V_CL = 9.2 V @ 15 A TLP`), RF CPWG `0.145 mm` (`49.79 Ω`), dan silkscreen `GTO∩GTS` turun 55%.
> Full gate report: [`docs/2026-12-25-phase4.1-opsi-b-release-gate.md`](docs/2026-12-25-phase4.1-opsi-b-release-gate.md).

## Locked architecture (25 Dec 2026)

| Subsystem | Spec |
|---|---|
| MCU | `ESP32-S3-WROOM-1-N16R8` (`C2913202`), **DNP + hand-solder castellated** |
| GNSS | `u-blox NEO-M9N-00B` (`C49652916`), 25 Hz, 4-constellation |
| Antenna + RF | **QUESCAN QU1712B** (SMA-J, 3–6 V ≤40 mA, LNA 30 dB), `D7` `PESD5V0R1BSFYL` (`C461221`, 0.10 pF, `VRWM 5 V`, `V_CL = 9.2 V @ 15 A TLP`), 50 Ω CPWG (`0.145 mm` → `49.79 Ω` on `JLC04161H-3313`) |
| IMU | **ST `LSM6DSV32XTR`** (`C22461202`, `LGA-14L`, 4-wire SPI) |
| Fuel gauge | `MAX17048G+T10` (`C2682616`) |
| Power | `BQ25601` charger (`PSEL=HIGH` 500 mA default, FW overrides `REG00`), `DW01A` + `2× FS8205A`, `TPS63020` `3V3_SYS` at `3.450 V` (`R29` 590k `C46007`, `R26` 100k `C25741`, `PS/SYNC=VSYS` forced PWM), `TPS7A2033` `3V3_RF`, `TPS61023` `4.950 V typ` boost, `TPS2553` (`ILIM=IN`), KEMET KO-CAP `C1/C2` (`C600583`), `J5` (`BH-21700-B1BJ001`, DNP) di **Bottom (`B`)** |
| Display / Storage | `MSP3520` 3.5" SPI TFT (direct-mount `92.00 × 49.50 mm` M3 NPTH) + microSD (`TF-01A`) + **5× `SK6812SIDE-A`** LEDs + buzzer |

## Latest release artifacts (25 Dec 2026 — Phase 4.1)

Folder: [`hardware/output/pcb1-phase4.1-20261225/`](hardware/output/pcb1-phase4.1-20261225/)

- **Gerber (4-layer + Excellon drills):** [`gerbers.zip`](hardware/output/pcb1-phase4.1-20261225/gerbers.zip)
- **Checkout BOM (JLCPCB, selaras semua):** [`bom_jlc_basic_opt_20261225.csv`](hardware/output/pcb1-phase4.1-20261225/bom_jlc_basic_opt_20261225.csv), [`bom_jlc.csv`](hardware/output/pcb1-phase4.1-20261225/bom_jlc.csv), [`bom.csv`](hardware/output/pcb1-phase4.1-20261225/bom.csv) — **57 rows / 132 SMT refs** (`C15=C1546`, `C17=C19666`, `U4=C49652916`, `C1/C2=C600583`, `U5=C22461202`, `D7=C461221`, `R29=C46007`, `R26=C25741`; 5 DNP: `J2, J5, J6, TP1, U1`)
- **Pick & Place (CPL):** [`cpl.csv`](hardware/output/pcb1-phase4.1-20261225/cpl.csv) — 137 refs (`T: 136`, `B: 1` hanya `J5` DNP), 0 OOB
- **Schematic PDF (6 sheets, native EasyEDA Pro):** [`racebox_v3_schematic_phase4.1_20261225.pdf`](hardware/output/pcb1-phase4.1-20261225/racebox_v3_schematic_phase4.1_20261225.pdf)
- **Netlist & Verification:** [`racebox_v3_native_netlist_phase4.1_20261225.asc`](hardware/output/pcb1-phase4.1-20261225/racebox_v3_native_netlist_phase4.1_20261225.asc), [`gerber_verify_report.json`](hardware/output/pcb1-phase4.1-20261225/gerber_verify_report.json), [`manifest.json`](hardware/output/pcb1-phase4.1-20261225/manifest.json)

## Gate & decision logs

- [`docs/2026-12-25-phase4.1-opsi-b-release-gate.md`](docs/2026-12-25-phase4.1-opsi-b-release-gate.md) — **Phase 4.1 (terbaru)** (OPSI B `MSP3520`, `J5` Bottom, `U6.13→VSYS`, decoupling, silkscreen)
- [`docs/2026-12-25-phase4-d7-rf-pinout-gate.md`](docs/2026-12-25-phase4-d7-rf-pinout-gate.md) — Phase 4 archive (`D7`, 50 Ω CPWG, `U7` headroom, pinouts)
- [`docs/2026-12-24-phase1-to-3-release-gate.md`](docs/2026-12-24-phase1-to-3-release-gate.md) — Phase 1–3 archive
- [`docs/2026-12-23-keputusan-terkini.md`](docs/2026-12-23-keputusan-terkini.md) — **SUPERSEDED** (early architecture lock log)

## Historical / reference

- Previous release archives: `hardware/output/pcb1-phase4-20261225/`, `hardware/output/pcb1-phase3-20261224/`
- Early schematic v3 draft & legacy BOM v2 (**do not order**): `hardware/output/v3/`, `hardware/bom/`
- Datasheets & typical circuits: `hardware/datasheets/`

## Roadmap

- [x] Phase 1–3: Schematic audit fixes (`ERC 0/0`), 4-layer PCB1 layout (`DRC 0/0`), Gerber/BOM/CPL raster gate
- [x] Phase 4: Populate `D7` (`C461221`), tune RF CPWG to `49.79 Ω`, verify pinouts & headroom
- [x] Phase 4.1: Direct-mount `MSP3520` (OPSI B), `J5` Bottom, `U6.13 → VSYS`, local decoupling, silkscreen & polarity cleanup
- [ ] GUI `Ctrl+S` + cold reopen check, JLCPCB checkout (`JLC04161H-3313`, POFV EP option) & hardware bring-up
- [ ] Firmware (UBX 25 Hz, `BQ25601 REG00`, LSM6DSV32X fusion, SD logging, UI)
- [ ] Enclosure & mounting

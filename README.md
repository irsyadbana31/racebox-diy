# RaceBox DIY Compact

Standalone **25 Hz GPS lap timer, drag meter & telemetry logger** — **ESP32-S3**, **u-blox NEO-M9N**, **ST LSM6DSV32X**, **3.5" SPI TFT (`MSP3520` direct-mount)**, **21700** cell, 4-layer JLCPCB PCB (**`100.00 × 100.00 mm`**, `JLC04161H-3313`).

> **Status (26 Dec 2026):** **Phase 4.3 (`100 × 100 mm` + Zero non-EP SMT via-in-pad/overlap + 5× `U2` thermal vias) ready for owner sign-off** — PCB1 `DRC 0/0` post **GUI `Ctrl+S` + Cold Reopen**, `379` vias, `4/4` pours `present`, **`L15 (Inner1)` = `0` track sinyal**, 4-layer Gerber `ESP32_ANT_KEEPOUT = 0%` tembaga, **1-sided Top SMT PCBA (`131` part Top + `6` DNP: `J2, J6, TP1` Top & `J5, U1, BT1` Bottom)**, `0` non-EP Top SMT via-in-pad/overlap (`U2_25` 5× + `U6_15` 3× EP), `0.000 mm` NPTH error.
> Full handoff & gate log: [`docs/PHASE43_HANDOFF.md`](docs/PHASE43_HANDOFF.md).

## Locked architecture (26 Dec 2026 — Phase 4.2)

| Subsystem | Spec |
|---|---|
| MCU | `ESP32-S3-WROOM-1-N16R8` (`C2913202`), **Bottom (`B`) DNP + hand-solder castellated** |
| GNSS | `u-blox NEO-M9N-00B-00` (`C49652916`), 25 Hz, 4-constellation, `BT1` (`CR1220-A1`) **Bottom (`B`) DNP** |
| Antenna + RF | **QUESCAN QU1712B** (SMA-J, tepi atas `(88.0, 97.2) mm`, 3–6 V ≤40 mA, LNA 30 dB), `D7` `PESD5V0R1BSFYL` (`C461221`, 0.10 pF, `VRWM 5 V`, `V_CL = 9.2 V @ 15 A TLP`), 50 Ω CPWG (`0.145 mm` → `49.79 Ω` on `JLC04161H-3313`) + 13 via GND fence |
| IMU | **ST `LSM6DSV32XTR`** (`C22461202`, `LGA-14L`, 4-wire SPI) |
| Fuel gauge | `MAX17048G+T10` (`C2682616`) |
| Power | `BQ25601` charger (`PSEL=HIGH` 500 mA default, FW overrides `REG00`), `Q2/Q3` **`AO3401A` (`C15127`, Basic, `V_GSS ±12 V`)**, `DW01A` + `2× FS8205A`, `TPS63020` `3V3_SYS` at `3.450 V` (`R29` 590k `C46007`, `R26` 100k `C25741`, `PS/SYNC=VSYS` forced PWM), `TPS7A2033` `3V3_RF`, `TPS61023` `4.950 V typ` boost, `TPS2553` (`ILIM=IN`), KEMET KO-CAP `C1/C2` (`C600583`), `J5` (`BH-21700-B1BJ001`, DNP) di **Bottom (`B`)** `(51.50, 44.00) mm` |
| Display / UI / Storage | `MSP3520` 3.5" SPI TFT (direct-mount `92.00 × 49.50 mm` M3 NPTH) + microSD (`TF-01A`) + **5× `SK6812mini-012` (`C2886570`, top-firing shift-light di strip atas luar LCD)** + `SW1/SW3/SW4` & `J4` di strip atas + buzzer |

## Latest release artifacts (26 Dec 2026 — Phase 4.3)

Folder: [`hardware/output/pcb1-phase4.3-20261226/`](hardware/output/pcb1-phase4.3-20261226/)

- **Gerber (4-layer + Excellon drills, `100.000 × 100.000 mm`):** [`Gerber_PCB1_2026-12-26.zip`](hardware/output/pcb1-phase4.3-20261226/Gerber_PCB1_2026-12-26.zip)
- **Checkout BOM (JLCPCB 1-sided Top SMT):** [`bom_jlc_smt_only.csv`](hardware/output/pcb1-phase4.3-20261226/bom_jlc_smt_only.csv) — **56 rows / 131 SMT Top refs** (`Q2/Q3=C15127`, `LED1-5=C2886570`, `C15=C1546`, `C17=C19666`, `U4=C49652916`, `C1/C2=C600583`, `U5=C22461202`, `D7=C461221`, `R29=C46007`, `R26=C25741`; 6 DNP: `BT1, J2, J5, J6, TP1, U1`). Full BOM: [`bom_jlc.csv`](hardware/output/pcb1-phase4.3-20261226/bom_jlc.csv), [`bom.csv`](hardware/output/pcb1-phase4.3-20261226/bom.csv)
- **Pick & Place (CPL):** [`cpl.csv`](hardware/output/pcb1-phase4.3-20261226/cpl.csv) & [`cpl_jlc.csv`](hardware/output/pcb1-phase4.3-20261226/cpl_jlc.csv) — 137 refs (`T: 134`, `B: 3` hanya `BT1, J5, U1` DNP), `0` OOB
- **Netlist & Manifest (SHA-256):** [`racebox_v3_native_netlist_phase4.3_20261226.asc`](hardware/output/pcb1-phase4.3-20261226/racebox_v3_native_netlist_phase4.3_20261226.asc), [`manifest.json`](hardware/output/pcb1-phase4.3-20261226/manifest.json)

## Gate & decision logs

- [`docs/PHASE43_HANDOFF.md`](docs/PHASE43_HANDOFF.md) — **Phase 4.3 (terbaru)** (zero non-EP SMT via-in-pad/overlap, 5× `U2` thermal vias, hardened `check_contract.py`, Cold Reopen PASS, DRC `0/0`)
- [`docs/PHASE42_HANDOFF.md`](docs/PHASE42_HANDOFF.md) — Phase 4.2 archive (`100 × 100 mm`, `SK6812mini-012`, `AO3401A`, PajoPCB routing)
- [`docs/2026-12-25-phase4.1-opsi-b-release-gate.md`](docs/2026-12-25-phase4.1-opsi-b-release-gate.md) — Phase 4.1 archive (`110 × 82 mm` OPSI B `MSP3520`)
- [`docs/2026-12-25-phase4-d7-rf-pinout-gate.md`](docs/2026-12-25-phase4-d7-rf-pinout-gate.md) — Phase 4 archive (`D7`, 50 Ω CPWG, `U7` headroom, pinouts)
- [`docs/2026-12-24-phase1-to-3-release-gate.md`](docs/2026-12-24-phase1-to-3-release-gate.md) — Phase 1–3 archive
- [`docs/2026-12-23-keputusan-terkini.md`](docs/2026-12-23-keputusan-terkini.md) — **SUPERSEDED** (early architecture lock log)

## Historical / reference

- Previous release archives: `hardware/output/pcb1-phase4.1-20261225/`, `hardware/output/pcb1-phase4-20261225/`, `hardware/output/pcb1-phase3-20261224/`
- Early schematic v3 draft & legacy BOM v2 (**do not order**): `hardware/output/v3/`, `hardware/bom/`
- Datasheets & typical circuits: `hardware/datasheets/`

## Roadmap

- [x] Phase 1–3: Schematic audit fixes (`ERC 0/0`), 4-layer PCB1 layout (`DRC 0/0`), Gerber/BOM/CPL raster gate
- [x] Phase 4: Populate `D7` (`C461221`), tune RF CPWG to `49.79 Ω`, verify pinouts & headroom
- [x] Phase 4.1: Direct-mount `MSP3520` (OPSI B), `J5` Bottom, `U6.13 → VSYS`, local decoupling, silkscreen & polarity cleanup
- [x] Phase 4.2: Shrink to `100 × 100 mm`, top-firing `SK6812mini-012` shift-light, `AO3401A` (`Q2/Q3`), PajoPCB routing + PDN + GND stitching, GUI `Save All` + Cold Reopen PASS (`DRC 0/0`, `ERC 6/6 0/0`), release bundle exported
- [ ] Live stock check LCSC & JLCPCB checkout (`JLC04161H-3313`, POFV EP option, 1-sided Top SMT) & hardware bring-up
- [ ] Firmware (UBX 25 Hz, `BQ25601 REG00`, LSM6DSV32X fusion, SD logging, UI)
- [ ] Enclosure & mounting

# RaceBox DIY Compact

Phase 5.5 surgical tuning is complete ([spec](docs/2026-12-31-phase55-spec.md), [status](hardware/phase55/STATUS.md), [review](hardware/output/pcb1-phase5.5-tuned-20261231/REVIEW.md)). Run `make check` against the [Phase 5.5 tuned bundle](hardware/output/pcb1-phase5.5-tuned-20261231/) with the PCB playbook tools installed. **Fabrication remains on hold** pending owner visual sign-off on Top/Bottom/canvas renders, U8 (`C919459`) pilot allocation, POFV/stencil confirmation, and bench qualification.

Prior approved [Phase 5.4 canvas](docs/PHASE54_CANVAS_REVIEW.md) remains at `hardware/output/pcb1-phase5.4-canvas-20261231/`.

The [Phase 5.3 review](docs/PHASE53_REVIEW.md), [exports](hardware/output/archive/pcb1-phase5.3-review-20261230/) and [contract](hardware/interface-contract-phase5.3.json) are archived.

## Phase 4.3 archive

Standalone **25 Hz GPS lap timer, drag meter & telemetry logger** — **ESP32-S3**, **u-blox NEO-M9N-00B-00**, **ST LSM6DSV32X**, **3.5" SPI TFT (`MSP3520` direct-mount)**, **21700** cell, 4-layer JLCPCB PCB (**`100.00 × 100.00 mm`**, `JLC04161H-3313`).

> **Status (26 Dec 2026):** **Phase 4.3 (`100 × 100 mm` + Zero non-EP SMT via-in-pad/overlap + 5× `U2` thermal vias) release-ready** — PCB1 `DRC 0/0` post **GUI `Ctrl+S` + Cold Reopen**, `379` vias, `4/4` pours `present`, **`L15 (Inner1)` = `0` track sinyal**, 4-layer Gerber `ESP32_ANT_KEEPOUT = 0%` tembaga, **1-sided Top SMT PCBA (`131` part Top + `6` DNP: `J2, J6, TP1` Top & `J5, U1, BT1` Bottom)**, `0` non-EP Top SMT via-in-pad/overlap (`U2_25` 5× + `U6_15` 3× EP), `0.000 mm` NPTH error, netlist bijection `92 == 92`.
> Full gate report: [`docs/PHASE43_HANDOFF.md`](docs/PHASE43_HANDOFF.md) · Checkout checklist: [`docs/JLCPCB_CHECKOUT_CHECKLIST.md`](docs/JLCPCB_CHECKOUT_CHECKLIST.md).

## Locked architecture (Phase 4.3 — Final)

| Subsystem | Spec |
|---|---|
| MCU | `ESP32-S3-WROOM-1-N16R8` (`C2913202`), **Bottom (`B`) DNP + hand-solder castellated** |
| GNSS | `u-blox NEO-M9N-00B-00` (`C49652916`), 25 Hz, 4-constellation, `BT1` (`CR1220-A1`) **Bottom (`B`) DNP** |
| Antenna + RF | **QUESCAN QU1712B** (SMA-J, tepi atas `(88.0, 97.2) mm`, 3–6 V ≤40 mA, LNA 30 dB), `D7` `PESD5V0R1BSFYL` (`C461221`, 0.10 pF, `VRWM 5 V`, `V_CL = 9.2 V @ 15 A TLP`), 50 Ω CPWG (`0.145 mm` on `JLC04161H-3313`) + 13 via GND fence |
| IMU | **ST `LSM6DSV32XTR`** (`C22461202`, `LGA-14L`, 4-wire SPI) |
| Fuel gauge | `MAX17048G+T10` (`C2682616`) |
| Power | `BQ25601` charger (`PSEL=HIGH` 500 mA default, FW overrides `REG00`, `U2_25` 5× thermal EP vias), `Q2/Q3` **`AO3401A` (`C15127`, Basic, `V_GSS ±12 V`)**, `DW01A` + `2× FS8205A`, `TPS63020` `3V3_SYS` at `3.450 V` (`R29` 590k `C46007`, `R26` 100k `C25741`, `PS/SYNC=VSYS` forced PWM, `U6_15` 3× EP vias), `TPS7A2033` `3V3_RF`, `TPS61023` `4.950 V typ` boost, `TPS2553` (`ILIM=IN`), KEMET KO-CAP `C1/C2` (`C600583`), `J5` (`BH-21700-B1BJ001`, DNP) di **Bottom (`B`)** `(51.50, 44.00) mm` |
| Display / UI / Storage | `MSP3520` 3.5" SPI TFT (direct-mount `92.00 × 49.50 mm` M3 NPTH) + microSD (`TF-01A`) + **5× `SK6812mini-012` (`C2886570`, top-firing shift-light di strip atas luar LCD)** + `SW1/SW3/SW4` & `J4` di strip atas + buzzer |

## Archived release artifacts (Phase 4.3)

Folder: [`hardware/output/pcb1-phase4.3-20261226/`](hardware/output/pcb1-phase4.3-20261226/)

- **Gerber (4-layer + Excellon drills, `100.000 × 100.000 mm`):** [`Gerber_PCB1_2026-12-26.zip`](hardware/output/pcb1-phase4.3-20261226/Gerber_PCB1_2026-12-26.zip)
- **Checkout BOM (JLCPCB 1-sided Top SMT):** [`bom_jlc_smt_only.csv`](hardware/output/pcb1-phase4.3-20261226/bom_jlc_smt_only.csv) — **56 rows / 131 SMT Top refs** (`18` Basic + `38` Extended; `Q2/Q3=C15127`, `LED1-5=C2886570`, `C15=C1546`, `C17=C19666`, `U4=C49652916`, `C1/C2=C600583`, `U5=C22461202`, `D7=C461221`, `R29=C46007`, `R26=C25741`; 6 DNP: `BT1, J2, J5, J6, TP1, U1`). Full BOM: [`bom_jlc.csv`](hardware/output/pcb1-phase4.3-20261226/bom_jlc.csv), [`bom.csv`](hardware/output/pcb1-phase4.3-20261226/bom.csv)
- **Pick & Place (CPL):** [`cpl.csv`](hardware/output/pcb1-phase4.3-20261226/cpl.csv) & [`cpl_jlc.csv`](hardware/output/pcb1-phase4.3-20261226/cpl_jlc.csv) — 137 refs (`T: 134`, `B: 3` hanya `BT1, J5, U1` DNP), `0` OOB
- **Netlist & Manifest (SHA-256):** [`racebox_v3_native_netlist_phase4.3_20261226.asc`](hardware/output/pcb1-phase4.3-20261226/racebox_v3_native_netlist_phase4.3_20261226.asc), [`manifest.json`](hardware/output/pcb1-phase4.3-20261226/manifest.json)

## Authoritative docs & tools

- [`AGENTS.md`](AGENTS.md) — Agent router & hard operating rules
- [`docs/PHASE43_HANDOFF.md`](docs/PHASE43_HANDOFF.md) — Archived Phase 4.3 release gate & measured verification
- [`docs/JLCPCB_CHECKOUT_CHECKLIST.md`](docs/JLCPCB_CHECKOUT_CHECKLIST.md) — JLCPCB fabrication/PCBA parameters & 6 DNP hand-solder list
- [`hardware/interface-contract-phase4.3.json`](hardware/interface-contract-phase4.3.json) — Archived contract
- [`hardware/datasheets/`](hardware/datasheets/) — Component datasheets & typical circuits

## Roadmap

- [x] Phase 1–4.3: Locked hardware architecture, 4-layer `100 × 100 mm` PCB1 (`ERC 0 error / 6 warning ATTRMATCHCODE`, `DRC 0/0`, zero non-EP SMT via-in-pad, 5× `U2` EP vias, Cold Reopen PASS, `make check` exit `0`)
- [ ] JLCPCB checkout (`JLC04161H-3313`, POFV EP option, 1-sided Top SMT) & hardware bring-up
- [ ] Firmware (`ESP32-S3`: UBX 25 Hz, `BQ25601 REG00`, `LSM6DSV32X` fusion, SD logging, LVGL UI)
- [ ] Enclosure & mounting (`make check-enclosure`)

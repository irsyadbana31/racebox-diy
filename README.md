# RaceBox DIY Compact

Standalone GPS lap timer, drag meter and telemetry logger for motorsport. The hardware targets a 25 Hz GNSS update rate, inertial sensing, a 3.5-inch touch display, shift lights and onboard microSD logging.

**Current hardware baseline: Phase 5.5 (tuned), 31 December 2026.** The board is a 132 × 68 mm, R8 rounded, four-layer design using the JLC04161H-3313 stackup and single-sided Top SMT assembly. The tuned design was saved, cold-reopened and exported; deterministic checks passed. **Fabrication and shipping remain on hold.** No order has been placed.

[Phase 5.5 status](hardware/phase55/STATUS.md) · [Design specification](docs/2026-12-31-phase55-spec.md) · [Interface contract](hardware/interface-contract.json) · [Tuned export](hardware/output/pcb1-phase5.5-tuned-20261231/)

## PCB preview

[![Phase 5.5 tuned PCB, top](hardware/output/pcb1-phase5.5-tuned-20261231/top.png)](hardware/output/pcb1-phase5.5-tuned-20261231/top.png)

[Bottom render](hardware/output/pcb1-phase5.5-tuned-20261231/bottom.png) · [EasyEDA canvas](hardware/output/pcb1-phase5.5-tuned-20261231/canvas.png) — owner visual sign-off is still pending in the gate report.

## Hardware architecture

| Subsystem | Current design |
|---|---|
| MCU | ESP32-S3-WROOM-1-N16R8, Bottom DNP / hand-solder castellated |
| GNSS & RF | u-blox NEO-M9N-00B-00, QUESCAN QU1712B active SMA antenna, 0.145 mm CPWG, 50 Ω design target and R41/R42/R43 pi-pad |
| IMU & fuel gauge | ST LSM6DSV32XTR (SPI), MAX17048G+T10 |
| Battery & protection | 70 mm unprotected flat-top 21700, BQ25601 charger, AO3401A reverse-polarity protection, 3 A / 16 V BHFUSE F1, cell-contact 103AT-2 NTC; no DW01A |
| Power rails | TPS63020 system buck-boost, TPS7A2033 RF LDO, TPS61023 LCD boost and TPS2553 antenna-bias current limiter |
| Display & UI | MSP3520 3.5-inch SPI TFT, 92 × 49.5 mm mounting pattern, four buttons, five shift LEDs and buzzer |
| Storage & connectivity | microSD, USB-C, ESP32-S3 wireless capabilities |

## Phase 5.5 tuning and deterministic checks

| Check | Tuned result |
|---|---|
| Native DRC | 0 errors / 0 warnings |
| Native ERC | 0 errors / 1 warning (approved custom F1 footprint; no suppressed rules) |
| Schematic / PCB / flying-probe netlist parity | 489 pins / 93 nets, no differences |
| Cold-reopened design | 157 components, 1,846 tracks, 386 vias, 4/4 copper pours |
| SMT assembly | 146 Top placements; 57 SMT part numbers |
| VBUS resistance at 20 / 60 °C | 17.430 / 20.170 mΩ, down from 29.915 / 34.618 mΩ |
| VBAT_PROT / VSYS at 60 °C | 15.730 / 11.235 mΩ |
| SPI3_MISO reference-plane gap | Reduced from 10.0109 to 3.4171 mm, with four companion GND stitching vias |
| GNSS backup decoupling C23 | 2.990 mm from U4.22 (previously 24.79 mm) |
| USB reference plane | 0 non-GND crossings; 0.0 mm² uncovered G2 corridor |
| Antenna keepout / Inner1 signals / non-EP SMT via overlap | 0.0 mm² copper / 0 signal tracks / 0 non-EP overlaps |

Resistance figures are **DC mesh estimates**, not physical measurements. Layout counts and geometric checks are from the cold-reopened export. See the [full review](hardware/output/pcb1-phase5.5-tuned-20261231/REVIEW.md) for methods and guardrails.

## Simulation and signal integrity

| Workstream | Status / evidence |
|---|---|
| Simulation #1 — circuit-level ngspice | [Published report](hardware/sim/SIM1_NGSPICE_REPORT.md), [models](hardware/sim/models/) and [netlists](hardware/sim/netlists/). Datasheet-calibrated models; physical qualification remains open. |
| Simulation #2 — RF and USB openEMS | [Interim independent report](hardware/sim/SIM2_OPENEMS_REPORT.md), [reproduction handoff](hardware/sim/SIM2_DOT_HANDOFF.md) and [scripts/results](hardware/sim/dot_sim2/). Full-board mesh convergence and USB four-port verification remain open; do not treat interim results as release evidence. |
| Manufacturing sensitivity | Preliminary 2D field and circuit-corner screening: RF/USB impedance is sensitive to etch and stackup variation. Controlled impedance, actual supplier tolerances and electrical acceptance remain important. No PCB change approved on these results. |

Simulation results are estimates under stated material, component, port and mesh assumptions; they do not certify production hardware. The reports are the source of truth for the latest simulation status.

## Current PCB package

Folder: [Phase 5.5 tuned export](hardware/output/pcb1-phase5.5-tuned-20261231/)

- [Gerber ZIP](hardware/output/pcb1-phase5.5-tuned-20261231/Gerber_PCB1.zip) — four-layer PCB and drills.
- [Top SMT BOM](hardware/output/pcb1-phase5.5-tuned-20261231/bom_jlc_smt_only.csv) · [Full JLC BOM](hardware/output/pcb1-phase5.5-tuned-20261231/bom_jlc.csv) · [Manual BOM](hardware/phase55/manual-bom.csv).
- [SMT CPL](hardware/output/pcb1-phase5.5-tuned-20261231/smt-cpl.csv) · [Full CPL](hardware/output/pcb1-phase5.5-tuned-20261231/cpl.csv).
- [Schematic netlist](hardware/output/pcb1-phase5.5-tuned-20261231/schematic.asc) · [PCB netlist](hardware/output/pcb1-phase5.5-tuned-20261231/pcb.asc) · [SHA-256 manifest](hardware/output/pcb1-phase5.5-tuned-20261231/manifest.json).

To run the deterministic gate with the PCB playbook tools installed:

```sh
make check EXPORT_DIR=hardware/output/pcb1-phase5.5-tuned-20261231
```

## Release gates and roadmap

- [x] Phase 4.3: initial 100 × 100 mm hardware release gate (historical).
- [x] Phase 5.0–5.4: revised mechanical/electrical baseline, review and owner-approved canvas.
- [x] Phase 5.5: ECOs, surgical tuning, cold reopen and deterministic gate.
- [ ] Complete independent RF/USB 3D convergence and investigate impedance tolerances.
- [ ] Close owner visual review, F1 ERC/footprint and stencil review, U2/U6 POFV, and U8 (C919459) pilot allocation. Catalog availability is not equivalent to confirmed allocation.
- [ ] Confirm manufacturing stackup/impedance requirements and all contract electrical, thermal, battery and fault acceptance tests. Owner approval required before fabrication/order or shipping.
- [ ] Firmware: GNSS, charger control, IMU fusion, lap/drag computation, SD logging and UI.
- [ ] Enclosure and mounting verification.

## Documentation and history

- [Phase 5.5 specification](docs/2026-12-31-phase55-spec.md) · [Status and tuning evidence](hardware/phase55/STATUS.md) · [Current interface contract](hardware/interface-contract.json)
- [Phase 5.4 canvas review](docs/PHASE54_CANVAS_REVIEW.md) · [Phase 5.3 review](docs/PHASE53_REVIEW.md) · [Phase 5.0 handoff](docs/PHASE50_HANDOFF.md)
- [Phase 4.3 handoff](docs/PHASE43_HANDOFF.md) · [Archived 100 × 100 mm exports](hardware/output/pcb1-phase4.3-20261226/) · [Archived checkout checklist](docs/JLCPCB_CHECKOUT_CHECKLIST.md)
- [Component datasheets](hardware/datasheets/) · [Repository operating rules](AGENTS.md)

Historical exports, coordinates, BOM counts and checkout instructions do not supersede the Phase 5.5 contract and tuned package.

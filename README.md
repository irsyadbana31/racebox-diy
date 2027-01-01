# RaceBox DIY Compact

Standalone GPS lap timer, drag meter and telemetry logger for motorsport. The hardware targets a 25 Hz GNSS update rate, inertial sensing, a 3.5-inch touch display, shift lights and onboard microSD logging.

**Current hardware baseline: Phase 5.6 (frozen), 2 January 2027.** The board is a 132 × 68 mm, R8 rounded, four-layer design using the JLC04161H-3313 stackup and single-sided Top SMT assembly. The Phase 5.6 design was saved via GUI `Ctrl+S`, cold-reopened and exported; all deterministic checks passed (`make check` exit `0`). **Fabrication and shipping remain on hold** pending owner visual sign-off, POFV confirmation (`U2`/`U6`), F1 stencil aperture review, and bench qualification. **No JLCPCB order has been placed.**

[Phase 5.6 review](hardware/output/pcb1-phase5.6-20270102/REVIEW.md) · [Interface contract](hardware/interface-contract.json) · [Phase 5.6 export](hardware/output/pcb1-phase5.6-20270102/) · [Phase 5.5 status](hardware/phase55/STATUS.md) · [Design specification](docs/2026-12-31-phase55-spec.md)

## PCB preview

[![Phase 5.6 PCB, top](hardware/output/pcb1-phase5.6-20270102/top.png)](hardware/output/pcb1-phase5.6-20270102/top.png)

[Bottom render](hardware/output/pcb1-phase5.6-20270102/bottom.png) · [EasyEDA canvas](hardware/output/pcb1-phase5.6-20270102/canvas.png) · [U1 notch & LED row](hardware/output/pcb1-phase5.6-20270102/U1-LED.png) · [LED1 clearance](hardware/output/pcb1-phase5.6-20270102/LED1-margin.png) · [C8/C50 mask web](hardware/output/pcb1-phase5.6-20270102/C8-C50.png) · [C16 silkscreen](hardware/output/pcb1-phase5.6-20270102/C16-silk.png)

## Phase 5.6 changes (this round)

- **C8/C50 solder mask web:** `0.15238 mm` verified (`C8-C50.png`).
- **U1 antenna keepout & FR-4 cutout:** Routed top-edge notch `X 24.5–44.5 mm`, `Y 62.3–68.0 mm`, `R1.35 mm` inside corners; `0.000000 mm²` FR-4 and `0.000000 mm²` copper under antenna across all four layers; lateral open-side copper clearance `15.07 mm` (`15.072540 mm` measured; feed-side `15.502540 mm`).
- **Shift LED row (`LED1`–`LED5`):** Shifted `+2.000 mm` in X to `62.0 / 69.0 / 76.0 / 83.0 / 90.0 mm` (`Y = 63.27 mm`, `7.00 mm` pitch, `270°` orientation) with matching `C33`–`C37` / local GND via shift, `EXT_IO2_MCU` L16 knee shift, and 45° `LED_5V_DIN` reroute. `LED1` clears the U1 antenna by `17.17497 mm` (GTL pad) and `16.75 mm` nominal / `16.70 mm` max-width body (`>= 15.0 mm`).
- **C16 silkscreen label:** Nudged from `(115.968, 33.777)` to `(112.95, 34.45) mm` (`-90°`), eliminating overlap with `C25` pads (`0` pad overlaps on C16 label in GTO).
- **R9/R10 I²C pull-ups mirrored onto PCB1:** `2.2 kΩ` `0402WGF2201TCE` (`C25879`), merged with `R46` (`"R9, R10, R46"`, qty `3`), reducing unique SMT parts to **`57`** (`146` Top SMT placements) and clearing the prior `Import Changes` DRC error to `0/0`.
- **Polygon power routing & pours:** All four GND pours rebuilt (`4/4` present); power polygons (`PCB_PrimitiveFill`) `30` → `31` (wide `5V_LCD` LED-supply copper polygon `LED_5V_LCD_BUS` added along shifted LED bus; zero copper in antenna keepout/cutout).
- **45-degree routing audit:** Degree-2 `90°` bends reduced from `175` to `104` (`71` chamfered to 45°); protected GNSS RF CPWG, USB `0.160/0.220 mm` pair (`11`), F1/U6 (`5`), pad/via-anchored corners (`65`), and pad stubs `< 0.5 mm` (`15`) preserved intact.

## Hardware architecture

| Subsystem | Current design |
|---|---|
| MCU | ESP32-S3-WROOM-1-N16R8, Bottom DNP / hand-solder castellated (`U1` stationary at `(34.5, 52.5)`, `180°`) |
| GNSS & RF | u-blox NEO-M9N-00B-00, QUESCAN QU1712B active SMA antenna, 0.145 mm CPWG, 50 Ω design target and R41 (18 Ω) / R42=R43 (300 Ω) pi-pad |
| IMU & fuel gauge | ST LSM6DSV32XTR (SPI), MAX17048G+T10 |
| Battery & protection | 70 mm unprotected flat-top 21700, BQ25601 charger, AO3401A reverse-polarity protection, 3 A / 16 V BHFUSE F1 (approved custom footprint), cell-contact 103AT-2 NTC; no DW01A |
| Power rails | TPS63020 system buck-boost, TPS7A2033 RF LDO, TPS61023 LCD boost and TPS2553 antenna-bias current limiter |
| Display & UI | MSP3520 3.5-inch SPI TFT, 92 × 49.5 mm mounting pattern, four buttons, five shift LEDs (`X = 62/69/76/83/90 mm`) and buzzer |
| Storage & connectivity | microSD, USB-C (`0.160 / 0.220 mm` diff pair), ESP32-S3 wireless capabilities |

## Phase 5.6 deterministic gate table (cold-reopened)

| Check | Measured Phase 5.6 result |
|---|---|
| Native PCB DRC | `0` errors / `0` warnings (`passed: true`) |
| Native Schematic ERC | `0` errors / `1` warning (approved custom F1 `ATTRMATCHCODE`; no suppressed rules) |
| Schematic / PCB / flying-probe netlist parity | `489/489` pins / `93` nets (`0` differences) |
| Independent Gerber connectivity | `499` pads + `385` vias mapped to `93` nets (`0` shorts, `0` splits) |
| Ratlines / Copper pours | `0` ratlines / `4/4` pours (`GND_TOP`, `GND_IN1`, `GND_IN2`, `GND_BOT`) |
| Board outline & antenna cutout | `132.000 × 68.000 mm`, cutout `X 24.5–44.5 / Y 62.3–68.0 mm R1.35`, `0.0 mm²` FR-4 under antenna |
| Antenna copper clearance (GTL / G1 / G2 / GBL) | Feed −X `15.502540 mm`, Open +X `15.072540 mm`, `0.000000 mm²` under antenna |
| LED1 clearance to U1 antenna | Pad `17.17497 mm`, nominal body `16.75 mm`, max-width body `16.70 mm` (`>= 15.0 mm`) |
| SMT assembly BOM | `146` Top SMT placements; **`57`** unique SMT parts (`R9, R10, R46` merged on `2.2 kΩ` `C25879` qty `3`) |
| Power polygons (`Fill`) | `30` → `31` fills; `0.0 mm²` in antenna keepout/cutout |
| 45-degree bend audit | Deg-2 `90°` bends `175` → `104` (`71` chamfered) |
| Deterministic repo gate (`make check`) | `exit 0` (`manifest_sha_ok=55`, `errors=0`) |

## Simulation and signal integrity

| Workstream | Status / evidence |
|---|---|
| Simulation #1 — circuit-level ngspice | [Published report](hardware/sim/SIM1_NGSPICE_REPORT.md), [models](hardware/sim/models/) and [netlists](hardware/sim/netlists/). Datasheet-calibrated models; physical qualification remains open. |
| Simulation #2 / 4B — RF, USB openEMS & HIL | [Sim4B report](hardware/sim/SIM4B_REPORT.md), [Sim4 HIL report](firmware/sim_hil/SIM4_HIL_REPORT.md), [Interim Sim2 report](hardware/sim/SIM2_OPENEMS_REPORT.md). |

Simulation results are estimates under stated material, component, port and mesh assumptions; they do not certify production hardware.

## Current PCB package

Folder: [Phase 5.6 frozen export](hardware/output/pcb1-phase5.6-20270102/)

- [Gerber ZIP](hardware/output/pcb1-phase5.6-20270102/Gerber_PCB1.zip) — four-layer PCB and drills.
- [Top SMT BOM](hardware/output/pcb1-phase5.6-20270102/bom_jlc_smt_only.csv) · [Full JLC BOM](hardware/output/pcb1-phase5.6-20270102/bom_jlc.csv) · [Manual BOM](hardware/output/pcb1-phase5.6-20270102/manual-bom.csv).
- [SMT CPL](hardware/output/pcb1-phase5.6-20270102/smt-cpl.csv) · [Full CPL](hardware/output/pcb1-phase5.6-20270102/cpl.csv).
- [Schematic netlist](hardware/output/pcb1-phase5.6-20270102/schematic.asc) · [PCB netlist](hardware/output/pcb1-phase5.6-20270102/pcb.asc) · [SHA-256 manifest](hardware/output/pcb1-phase5.6-20270102/manifest.json).

To run the deterministic gate:

```sh
make check EXPORT_DIR=hardware/output/pcb1-phase5.6-20270102
```

## Release gates and roadmap

- [x] Phase 4.3–5.5: baseline architecture, ECOs, surgical tuning, U1 notch and I²C pull-up schematic update.
- [x] Phase 5.6: LED row `62/69/76/83/90 mm`, C16 silkscreen fix, R9/R10 PCB1 metadata mirror, power polygons, 45° chamfer pass, cold reopen and deterministic gate.
- [ ] Close owner visual review, F1 ERC/footprint and stencil review, `U2`/`U6` POFV, and `U8` (`C919459`) pilot allocation.
- [ ] Complete bench electrical, thermal, battery, I²C 400 kHz rise-time and RF qualification tests. Owner approval required before fabrication/order or shipping. **No order placed.**
- [ ] Firmware and enclosure verification.

## Documentation and history

- [Phase 5.6 review](hardware/output/pcb1-phase5.6-20270102/REVIEW.md) · [Execution state](STATE.md) · [Interface contract](hardware/interface-contract.json)
- [Phase 5.5 specification](docs/2026-12-31-phase55-spec.md) · [Phase 5.5 status](hardware/phase55/STATUS.md) · [Component datasheets](hardware/datasheets/) · [Repository operating rules](AGENTS.md)

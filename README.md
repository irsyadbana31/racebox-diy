# RaceBox DIY Compact

Standalone GPS lap timer, drag meter and telemetry logger for motorsport. The hardware targets a 25 Hz GNSS update rate, inertial sensing, a 3.5-inch touch display, shift lights and onboard microSD logging.

**Current hardware baseline: Phase 5.6 with perimeter thermal vias, 2 January 2027.** The board is a 132 × 68 mm, R8 rounded, four-layer design using the JLC04161H-3313 stackup and single-sided Top SMT assembly. The Phase 5.6 design was saved via GUI `Ctrl+S`, cold-reopened and exported; all deterministic checks passed (`make check` exit `0`). **Fabrication and shipping remain on hold** pending owner visual sign-off, U2/U6 thermal qualification, F1 stencil aperture review, and bench qualification. **No JLCPCB order has been placed.**

[Phase 5.6 review](hardware/output/pcb1-phase5.6-perimeter-20270102/REVIEW.md) · [Interface contract](hardware/interface-contract.json) · [Phase 5.6 export](hardware/output/pcb1-phase5.6-perimeter-20270102/) · [Phase 5.5 status](hardware/phase55/STATUS.md) · [Design specification](docs/2026-12-31-phase55-spec.md)

## PCB preview

[![Phase 5.6 PCB, top](hardware/output/pcb1-phase5.6-perimeter-20270102/top.png)](hardware/output/pcb1-phase5.6-perimeter-20270102/top.png)

[Bottom render](hardware/output/pcb1-phase5.6-perimeter-20270102/bottom.png) · [EasyEDA canvas](hardware/output/pcb1-phase5.6-perimeter-20270102/canvas.png) · [U1 notch & LED row](hardware/output/pcb1-phase5.6-perimeter-20270102/U1-LED.png) · [LED1 clearance](hardware/output/pcb1-phase5.6-perimeter-20270102/LED1-margin.png) · [C8/C50 mask web](hardware/output/pcb1-phase5.6-perimeter-20270102/C8-C50.png) · [C16 silkscreen](hardware/output/pcb1-phase5.6-perimeter-20270102/C16-silk.png)

## Economic PCBA + HASL target

On 2 January 2027 the owner removed 13 thermal vias from U2.25 and 3 from U6.15. POFV is no longer required. [Removed centers](hardware/output/pcb1-phase5.6-perimeter-20270102/removed.csv) · [U2 land](hardware/output/pcb1-phase5.6-perimeter-20270102/U2-EP.png) · [U2 copper](hardware/output/pcb1-phase5.6-perimeter-20270102/U2-copper.png) · [U6 land](hardware/output/pcb1-phase5.6-perimeter-20270102/U6-EP.png) · [U6 copper](hardware/output/pcb1-phase5.6-perimeter-20270102/U6-copper.png)

The board has [13 perimeter GND vias](hardware/output/pcb1-phase5.6-perimeter-20270102/perimeter.csv) with 0.50 mm copper and 0.25 mm drills, five at U2 and eight at U6. All [52 annular contacts](hardware/output/pcb1-phase5.6-perimeter-20270102/perimeter-contacts.csv) reach the four pours. Three Top GND polygons widen the original 0.254 mm exits to 0.880 mm north and 0.380 mm east at U2, and 1.440 mm west and east at U6. [Gerber checks](hardware/output/pcb1-phase5.6-perimeter-20270102/ep.log) confirm continuity. All existing vias, components and tracks match `8ccccae`.

**Thermal qualification remains open.** Heat spreads laterally through Top copper to the new barrels. The design also targets electrically insulating silicone thermal pads to the rear wall. The [enclosure blueprint](docs/PHASE56_ENCLOSURE_BLUEPRINT.md) records a missing mechanical bridge. Verify fit and compression before crediting this path. Perimeter placement departs from [TI’s BQ25601 layout guidance](https://www.ti.com/lit/ds/symlink/bq25601.pdf#page=52) for thermal vias under the charger. Keep the simulation limits of **1.0 A ICHG default, 1.5 A maximum only in a cool room, 2.0 A prohibited**. Recheck temperatures and ground drop under load before release. Confirm the full [fabrication target](docs/JLCPCB_CHECKOUT_CHECKLIST.md) with the vendor.

## GND stitching

The owner specified a rectangular GND grid with 2.54 mm pitch, 0.60 mm copper, 0.30 mm drill and 0.20 mm minimum clearance. The grid is centered on the board with its first point at (1.23, 0.98) mm. **All 532 grid vias remain**. The reopened design has 914 vias, including 660 GND.

[Top grid](hardware/output/pcb1-phase5.6-perimeter-20270102/top-grid.png) · [Bottom grid](hardware/output/pcb1-phase5.6-perimeter-20270102/bottom-grid.png) · [All 1,404 points and 872 exclusions](hardware/output/pcb1-phase5.6-perimeter-20270102/grid.csv) · [Four-layer contact measurements](hardware/output/pcb1-phase5.6-perimeter-20270102/contacts.csv)

Turquoise rings in the grid views identify the 532 grid sites only. Gerber measurements show 2,128 of 2,128 connections to the four GND pours. The smallest measured grid gap to other features is 0.20422 mm at a track. The board-edge minimum is 0.46799 mm.

## Phase 5.6 audit and changes

Measurements come from the reopened design and fabrication exports. See the [prior claim-by-claim audit](hardware/output/pcb1-phase5.6-audit-20270102/REVIEW.md) and [bend inventory](hardware/output/pcb1-phase5.6-perimeter-20270102/after-bends.csv).

- LED1–LED5 sit at X 62/69/76/83/90 mm, Y 63.27 mm and 270°. The GTL pad gap is 17.17497 mm. Estimated body gaps are 16.75 mm nominal and 16.70 mm at maximum width before placement tolerance.
- U1 and the routed notch are unchanged from 3e71089. The antenna clears lateral copper by at least 15.07254 mm in its Y projection. Its projection contains zero copper and zero carrier FR-4. The C8/C50 mask web measures 0.15238 mm.
- C16 moved left from X 112.95 to 112.76 mm at Y 34.45 mm to clear the footprint outline. C25, TP1 and D14–D19 were refitted. All nine labels clear adjacent text, openings and outlines.
- R9 and R10 now share R46’s 2.2 kΩ device, UNI-ROYAL 0402WGF2201TCE, C25879. The schematic, PCB device records, native CPL and assembly files agree. The original 3e71089 native CPL still named the 4.7 kΩ device.
- The L1 5V_LCD LED fill now measures 0.70 mm across the bus. All 31 power fills and three GND fills connect to their intended nets. All four GND pours were rebuilt and verified after reopening.
- The original pass chamfered 71 bends. The audit cleared 85 more, including all eight described as congested and 60 of 65 anchored corners. The remaining 19 protect USB (11), the GNSS launch and bias network (6) and U6 Top GND connections (2). One GNSS_RF_ANT segment exceeds 0.5° bearing tolerance. The [full inventory](hardware/output/pcb1-phase5.6-perimeter-20270102/after-segments.csv) includes small deviations and the audit lists 172 orthogonal branch pairs separately.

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
| Independent Gerber connectivity | `499` pads + `914` vias mapped to `93` nets (`0` shorts, `0` splits) |
| Perimeter vias | 13 GND vias, 0 SMT overlaps, 52/52 pour contacts |
| GND stitching | 532 retained grid vias, 532 plated 0.30 mm drills, 532 circular 0.60 mm flashes per layer, 0 missing GND contacts |
| Ratlines / Copper pours | `0` ratlines / `4/4` pours (`GND_TOP`, `GND_IN1`, `GND_IN2`, `GND_BOT`) |
| Board outline & antenna cutout | `132.000 × 68.000 mm`, cutout `X 24.5–44.5 / Y 62.3–68.0 mm R1.35`, `0.0 mm²` FR-4 under antenna |
| Antenna copper clearance (GTL / G1 / G2 / GBL) | Feed −X `15.502540 mm`, Open +X `15.072540 mm`, `0.000000 mm²` under antenna |
| LED1 clearance to U1 antenna | Pad `17.17497 mm`, nominal body `16.75 mm`, max-width body `16.70 mm` (`>= 15.0 mm`) |
| SMT assembly BOM | `146` Top SMT placements; **`57`** unique SMT parts (`R9, R10, R46` merged on `2.2 kΩ` `C25879` qty `3`) |
| Solid polygons (`Fill`) | 31 power + 3 GND = 34 connected fills, `0.0 mm²` in antenna keepout/cutout |
| 45-degree bend audit | Degree-two bends `175` → `104` → `19` protected, using 85–95° |
| Deterministic repo gate (`make check`) | `exit 0` (`manifest_sha_ok=104`, `errors=0`) |

## Simulation and signal integrity

| Workstream | Status / evidence |
|---|---|
| Simulation #1 — circuit-level ngspice | [Published report](hardware/sim/SIM1_NGSPICE_REPORT.md), [models](hardware/sim/models/) and [netlists](hardware/sim/netlists/). Datasheet-calibrated models; physical qualification remains open. |
| Simulation #2 / 4B — RF, USB openEMS & HIL | [Sim4B report](hardware/sim/SIM4B_REPORT.md), [Sim4 HIL report](firmware/sim_hil/SIM4_HIL_REPORT.md), [Interim Sim2 report](hardware/sim/SIM2_OPENEMS_REPORT.md). |

Simulation results are estimates under stated material, component, port and mesh assumptions; they do not certify production hardware.

## Current PCB package

Folder: [Phase 5.6 perimeter export](hardware/output/pcb1-phase5.6-perimeter-20270102/)

- [Gerber ZIP](hardware/output/pcb1-phase5.6-perimeter-20270102/Gerber_PCB1.zip) — four-layer PCB and drills.
- [Top SMT BOM](hardware/output/pcb1-phase5.6-perimeter-20270102/bom_jlc_smt_only.csv) · [Full JLC BOM](hardware/output/pcb1-phase5.6-perimeter-20270102/bom_jlc.csv) · [Manual BOM](hardware/output/pcb1-phase5.6-perimeter-20270102/manual-bom.csv).
- [SMT CPL](hardware/output/pcb1-phase5.6-perimeter-20270102/smt-cpl.csv) · [Full CPL](hardware/output/pcb1-phase5.6-perimeter-20270102/cpl.csv).
- [Schematic netlist](hardware/output/pcb1-phase5.6-perimeter-20270102/schematic.asc) · [PCB netlist](hardware/output/pcb1-phase5.6-perimeter-20270102/pcb.asc) · [SHA-256 manifest](hardware/output/pcb1-phase5.6-perimeter-20270102/manifest.json).

To run the deterministic gate:

```sh
make check EXPORT_DIR=hardware/output/pcb1-phase5.6-perimeter-20270102
```

## Release gates and roadmap

- [x] Phase 4.3–5.5: baseline architecture, ECOs, surgical tuning, U1 notch and I²C pull-up schematic update.
- [x] Phase 5.6: LED row `62/69/76/83/90 mm`, C16 silkscreen fix, R9/R10 PCB1 metadata mirror, power polygons, 45° chamfer pass, cold reopen and deterministic gate.
- [ ] Close owner visual review, F1 ERC/footprint and stencil review, U2/U6 thermal testing, and `U8` (`C919459`) pilot allocation.
- [ ] Complete bench electrical, thermal, battery, I²C 400 kHz rise-time and RF qualification tests. Owner approval required before fabrication/order or shipping. **No order placed.**
- [ ] Firmware and enclosure verification.

## Documentation and history

- [Phase 5.6 review](hardware/output/pcb1-phase5.6-perimeter-20270102/REVIEW.md) · [Execution state](STATE.md) · [Interface contract](hardware/interface-contract.json)
- [Phase 5.5 specification](docs/2026-12-31-phase55-spec.md) · [Phase 5.5 status](hardware/phase55/STATUS.md) · [Component datasheets](hardware/datasheets/) · [Repository operating rules](AGENTS.md)

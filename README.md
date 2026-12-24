# RaceBox DIY Compact

Standalone **25 Hz GPS lap timer, drag meter, and racing-line telemetry logger**
for motorcycles, karts, and cars — **ESP32-S3-WROOM-1-N16R8**,
**u-blox NEO-M9N-00B**, **ST LSM6DSV32XTR**, **MSP3520 3.5" SPI TFT**,
removable **21700** battery, compact 4-layer JLCPCB PCB (`110.0 × 79.5 mm`).

> **Status (24 Dec 2026):** **Phase 1–3 complete** — all schematic audit fixes
> applied (`ERC 0/0`), 4-layer PCB1 synced/routed/widened/stitched (`DRC 0/0`,
> 0 open SMT via-in-pads), and JLCPCB Gerbers + `bom_jlc.csv` + `cpl.csv`
> exported and raster-verified (`0.00000%` copper in `ESP32_ANT_KEEPOUT` across
> all 4 layers). Ready for owner visual review and checkout decision.
> Full gate report: [`docs/2026-12-24-phase1-to-3-release-gate.md`](docs/2026-12-24-phase1-to-3-release-gate.md).

## Locked architecture (24 Dec 2026)

| Subsystem | Decision |
|---|---|
| MCU | ESP32-S3-WROOM-1-N16R8 (`C2913202`), **DNP + hand-solder castellated**, original pin map, EPAD optional |
| GNSS | u-blox NEO-M9N-00B (`C49652916` in `bom_jlc.csv`), 25 Hz, 4-constellation |
| IMU | **ST LSM6DSV32XTR** (`C22461202`, `LGA-14L_L3.0-W2.5-P0.50-TL`, 4-wire SPI) |
| Fuel gauge | MAX17048 retained |
| Antenna | **QUESCAN QU1712B**: 1505–1606 MHz, GPS/GLONASS/Galileo/BeiDou/QZSS, LNA 30±2 dB, DC 3–6 V ≤40 mA, **SMA-J**, patch 25×25 mm |
| Power | `3V3_SYS` trimmed to `3.450 V` (`R29` 590k `C46007`), KEMET KO-CAP polymer `C1/C2` (`C600583`), `DW01A` `OD`/`OC` fixed, `PSEL` pull-up (`R44`), local caps `C42–C45` |
| Mounting | Parked, undecided |
| S3 EPAD coupon | Parked, not run |

## Release artifacts (24 Dec 2026 — Phase 3)

- **JLCPCB fabrication bundle (use this for checkout):** [`hardware/output/pcb1-phase3-20261224/`](hardware/output/pcb1-phase3-20261224/)
  - `gerbers.zip` (4-layer + Excellon drills)
  - `bom_jlc_basic_opt_20261224.csv` (**recommended checkout BOM:** 56 rows / 131 populated refs, `U4 → C49652916` + 2 exact Basic swaps `C15 → C1546`, `C17 → C19666`; 17 Basic / 39 Extended, 0 OOS; `FB1/FB2` kept as `C107335`)
  - `bom_jlc.csv` (pre-Basic-swap baseline, 15 Basic / 41 Extended)
  - `cpl.csv` (137 refs, 0 live centroid mismatches)
  - `gerber_verify_report.json` + `pcb1_live_audit_phase2_20261224.json` + `racebox_v3_native_netlist_phase1_20261224.asc`
  - Visual previews: `hardware/output/pcb1-phase3-20261224/inspect/`
- **Gate & decision logs:**
  - [`docs/2026-12-24-phase1-to-3-release-gate.md`](docs/2026-12-24-phase1-to-3-release-gate.md)
  - [`docs/2026-12-23-keputusan-terkini.md`](docs/2026-12-23-keputusan-terkini.md)

## Historical / reference artifacts (pre-Phase 1)

- Schematic v3 PDF/SVG draft: `hardware/output/v3/`
- Legacy BOM v2 CSV + audit: `hardware/bom/` — **do not order from BOM v2**
- EasyEDA blueprint JSON: `hardware/output/racebox-diy-blueprint-v2.json`
- PCB outline/CPWG spec: `hardware/pcb/`
- Datasheets + typical circuits: `hardware/datasheets/`
- Specs/plans: `docs/specs/`, `docs/plans/`

## Roadmap

- [x] Architecture + schematic draft v3 + BOM v2 + datasheet collection
- [x] Apply 23–24 Dec 2026 decisions + Phase 1 audit fixes in EasyEDA Pro (`ERC 0/0`)
- [x] Phase 2–3 PCB1 4-layer layout, `DRC 0/0`, Gerber/`bom_jlc.csv`/`cpl.csv` export & raster verification
- [ ] JLCPCB checkout & hardware bring-up
- [ ] Firmware (UBX 25 Hz, LSM6DSV32XTR fusion, SD logging, UI)
- [ ] Enclosure + mounting decision

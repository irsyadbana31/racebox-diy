# RaceBox DIY Compact

Standalone **25 Hz GPS lap timer, drag meter, and racing-line telemetry logger**
for motorcycles, karts, and cars — **ESP32-S3-WROOM-1-N16R8**,
**u-blox NEO-M9N-00B**, **ICM-42607-M**, **MSP3520 3.5" SPI TFT**,
removable **21700** battery, compact 4-layer JLCPCB PCB.

> **Status (23 Dec 2026):** schematic draft, audited — **not yet ready for
> layout/order**. Locked decisions and mandatory schematic fixes:
> [`docs/2026-12-23-keputusan-terkini.md`](docs/2026-12-23-keputusan-terkini.md).
> Schematic v3 / BOM v2 in this repo predate those decisions.

## Locked decisions (23 Dec 2026)

| Subsystem | Decision |
|---|---|
| MCU | ESP32-S3-WROOM-1-N16R8 (`C2913202`), **DNP + hand-solder castellated**, original pin map, EPAD optional |
| GNSS | u-blox NEO-M9N-00B (`C5119087`), 25 Hz, 4-constellation |
| IMU | **ICM-42607-M** (not ICM-42688-P / ICM-45686); LCSC + pinout to verify |
| Fuel gauge | MAX17048 retained |
| Antenna | **QUESCAN QU1712B**: 1505–1606 MHz, GPS/GLONASS/Galileo/BeiDou/QZSS, LNA 30±2 dB, DC 3–6 V ≤40 mA, **SMA-J**, patch 25×25 mm |
| Mounting | Parked, undecided |
| S3 EPAD coupon | Parked, not run |

## Mandatory schematic fixes before layout

U10 SN74AHCT1G125 A/GND pins swapped in v3; soft-power cannot turn the unit
off; reverse-polarity Q2 analysis/topology wrong; PTC F1 thermal derating
below charge current; NEO-M9N V_USB must be GND; antenna bias-tee must be
redesigned for SMA + QU1712B (current limit, ≥3 V at antenna, 34 dB total
gain vs 30 dB M9N max). Details:
[`docs/2026-12-23-keputusan-terkini.md`](docs/2026-12-23-keputusan-terkini.md),
BOM deltas:
[`hardware/bom/bom-v3-changes-20261223.md`](hardware/bom/bom-v3-changes-20261223.md).

## Existing artifacts (pre-decision draft)

- Schematic v3 PDF/SVG: `hardware/output/v3/`
- BOM v2 CSV + audit: `hardware/bom/` — **do not order from BOM v2**
- EasyEDA blueprint JSON: `hardware/output/racebox-diy-blueprint-v2.json`
- PCB outline/CPWG spec: `hardware/pcb/`
- Datasheets + typical circuits: `hardware/datasheets/`
- Specs/plans: `docs/specs/`, `docs/plans/`

## Roadmap

- [x] Architecture + schematic draft v3 + BOM v2 + datasheet collection
- [ ] Apply 23 Dec 2026 decisions + audit fixes in EasyEDA Pro, ERC/pin check
- [ ] PCB layout 4-layer, DRC, Gerber/CPL, order
- [ ] Firmware (UBX 25 Hz, ICM-42607-M fusion, SD logging, UI)
- [ ] Enclosure + mounting decision

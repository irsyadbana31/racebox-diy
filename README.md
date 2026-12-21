# RaceBox DIY Compact

Standalone GPS lap timer, drag meter, and racing-line telemetry logger for motorcycles, karts, and cars.

## Key Hardware Specs (Stage 1 — Rev 2.0 / Schematic v3)

| Subsystem | Part | Key Spec |
| :--- | :--- | :--- |
| **MCU** | `ESP32-S3-WROOM-1-N16R8` | 16 MB Flash, 8 MB Octal PSRAM (IO35–37 reserved) |
| **GNSS** | u-blox `NEO-M9N-00B` (`C5119087`) | 25 Hz, 4-constellation, 50 Ω CPWG + active antenna bias-tee |
| **IMU** | TDK `ICM-42688-P` (`C1850418`) | 6-axis LGA-14, shared SPI3 bus |
| **Display** | `MSP3520` 3.5" SPI (`ILI9488` + `XPT2046`) | 480×320, `SDO/MISO` NC fix, active-HIGH PWM backlight |
| **Power & Battery** | Removable `21700` + `BQ25601` + `MAX17048` | Isolated `B_NEG` (`DW01A`/`FS8205A`), PTC `F1` + `SS34` crowbar, `TPS63020` `3.38V`, `LP5907` `3.30V_RF`, `TPS61023` `4.99V` |
| **PCB** | 4-Layer JLCPCB `JLC04161H-3313` | `98.0 × 56.0 mm` L-shape, single-sided SMD PCBA (`115` SMD parts) |

## Repository Layout

- **Schematic v3 (6-sheet A3 Landscape PDF & SVGs):**
  - [`hardware/output/v3/racebox-diy-schematic-v3.pdf`](hardware/output/v3/racebox-diy-schematic-v3.pdf)
  - [`hardware/output/v3/racebox-diy-schematic-v3.svg`](hardware/output/v3/racebox-diy-schematic-v3.svg)
  - Per-sheet SVGs: [`P1`](hardware/output/v3/racebox-diy-v3-p1.svg) · [`P2`](hardware/output/v3/racebox-diy-v3-p2.svg) · [`P3`](hardware/output/v3/racebox-diy-v3-p3.svg) · [`P4`](hardware/output/v3/racebox-diy-v3-p4.svg) · [`P5`](hardware/output/v3/racebox-diy-v3-p5.svg) · [`P6`](hardware/output/v3/racebox-diy-v3-p6.svg)
- **BOM v2 (JLCPCB PCBA — live-stock audited, 0 errors / 0 warnings):**
  - [`hardware/bom/racebox-diy-bom-v2.csv`](hardware/bom/racebox-diy-bom-v2.csv) (`115` SMD parts = `57` unique lines: `19` Basic / `38` Extended)
  - [`hardware/bom/bom-audit-report-v2.md`](hardware/bom/bom-audit-report-v2.md)
- **EasyEDA Pro V4 Blueprint & ERC Report:**
  - [`hardware/output/racebox-diy-blueprint-v2.json`](hardware/output/racebox-diy-blueprint-v2.json)
  - [`hardware/output/v3/erc-verification-report-v3.txt`](hardware/output/v3/erc-verification-report-v3.txt)
- **Datasheets (54/57 BOM v2 lines, 36 unique PDFs straight from JLCPCB) + Typical Circuits:**
  - [`hardware/datasheets/README.md`](hardware/datasheets/README.md) (`48.09 MB`, indexed by designator, LCSC code, and source)
  - [`hardware/datasheets/typical-circuits/README.md`](hardware/datasheets/typical-circuits/README.md) (19 cropped diagrams: GPS antenna circuits, CPWG 50 Ω, ESP32-S3, ICM-42688-P, BQ25601, MAX17048, TPS63020, LP5907, TPS61023, DW01A, USBLC6, SK6812, TF-01A, MLT-5020, **MSP3520 schematic & dimensions** + [`PDF booklet`](hardware/datasheets/typical-circuits/typical-circuits-reference.pdf))
- **PCB Stackup & 50 Ω CPWG Spec:**
  - [`hardware/pcb/l-shape-outline-and-cpwg-50ohm-spec.md`](hardware/pcb/l-shape-outline-and-cpwg-50ohm-spec.md)
- **Design Specs & Implementation Plans:**
  - [`docs/specs/2026-12-18-racebox-diy-hardware-pcb-design.md`](docs/specs/2026-12-18-racebox-diy-hardware-pcb-design.md)
  - [`docs/plans/2026-12-18-tahap1-implementasi-skematik-bom-pcb.md`](docs/plans/2026-12-18-tahap1-implementasi-skematik-bom-pcb.md)

## Important Assembly Notes

- **`BT1` (GNSS backup):** Install a **primary `CR1220` coin cell ONLY** (`BAT54CLT1G` blocks charging; do NOT install `ML1220`).
- **`MSP3520` jumper `J1`:** Leave **`OPEN`** when powered from `5V_LCD`.
- **`B_NEG` isolation:** Never short `21700` negative (`B_NEG`) directly to system `GND` (`P-`).

## Regenerating Outputs

```bash
node hardware/schematic/render-schematic-v3.mjs
node hardware/schematic/export-blueprint-v2.mjs
```

## Status

- **Stage 1 (Hardware / Schematic v3 / BOM v2 / PCB Spec):** Complete, audited & ready for EasyEDA Pro V4 PCB layout.
- **Stage 2 (Firmware ESP-IDF / LVGL):** Planned.
- **Stage 3 (3D-printed Enclosure):** Planned.

# RaceBox DIY Compact

Standalone **25 Hz GPS lap timer, drag meter, and racing-line telemetry logger** designed for motorcycles, karts, and cars — built around **ESP32-S3-WROOM-1-N16R8**, **u-blox NEO-M9N-00B**, **ICM-42688-P**, **MSP3520 3.5" SPI TFT**, and a **removable 21700 battery** on a compact **4-layer JLCPCB PCBA**.

> **Status:** Stage 1 Hardware **complete & verified** (`Schematic v3` · `BOM v2` `115` SMD 1-to-1 · `0` ERC electrical errors · live JLCPCB stock audited `0` errors / `0` warnings). Ready for EasyEDA Pro V4 4-layer PCB layout.

---

## Hardware Architecture (Rev 2.0 / Schematic v3)

| Subsystem | Part / LCSC | Key Spec |
| :--- | :--- | :--- |
| **MCU** | `ESP32-S3-WROOM-1-N16R8` (`C2913202`) | 16 MB Flash, 8 MB Octal PSRAM (`IO35–37` strictly reserved) |
| **GNSS** | u-blox `NEO-M9N-00B` (`C5119087`) | 25 Hz, 4-constellation, 50 Ω CPWG + active antenna bias-tee (`VCC_RF`) |
| **IMU** | TDK `ICM-42688-P` (`C1850418`) | 6-axis LGA-14, shared `SPI3` bus (Pins `7` & `9` tied to `GND`) |
| **Display** | `MSP3520` 3.5" SPI (`ILI9488` + `XPT2046`) | 480×320, `98.00 × 56.34 mm`, `SDO` NC fix, active-HIGH PWM backlight |
| **Storage** | `TF-01A` (`C91145`) | microSD `SDMMC 1-bit` + 10k pull-ups on `CMD`/`DAT0–3` |
| **Charger & Gauge** | `BQ25601RTWR` (`C468236`) + `MAX17048G+T10` (`C2682616`) | 2 A NVDC power-path, JEITA `TS` divider (`10k NTC`), `QON#` ship-mode |
| **Battery Protection** | `DW01A` (`C351410`) + `FS8205A` (`C908265`) + `F1`/`D2`/`Q2` | Isolated `B_NEG`, `2.5 A` PTC + `SS34` crowbar reverse-polarity protection |
| **Power Rails** | `TPS63020` / `LP5907-3.3` / `TPS61023` | `3.380 V` sys · `3.30 V` low-noise RF (GNSS + IMU) · `4.992 V` LCD & LEDs |
| **Racing UI** | `5× SK6812SIDE-A` + `SN74AHCT1G125` + `MLT-5020` | 5 V level-shifted RGB delta bar, buzzer + `1N4148WS` flyback, `JST-SH` ESD |
| **PCB Stackup** | 4-Layer JLCPCB `JLC04161H-3313` | `98.0 × 56.0 mm` L-shape, single-sided SMD PCBA (`115` SMD / `57` unique lines) |

---

## Quick Downloads & Documentation

### 1. Schematic v3 — 6-Sheet A3 Landscape (Final)
- **Full PDF (6 pages, printable A3):** [`hardware/output/v3/racebox-diy-schematic-v3.pdf`](hardware/output/v3/racebox-diy-schematic-v3.pdf)
- **Stacked master SVG:** [`hardware/output/v3/racebox-diy-schematic-v3.svg`](hardware/output/v3/racebox-diy-schematic-v3.svg)

| Sheet | Contents | Direct SVG |
| :---: | :--- | :--- |
| **P1** | USB-C Input, ESD (`USBLC6`), `21700` Protection (`DW01A`/`FS8205A`), PTC + `SS34` Crowbar | [`racebox-diy-v3-p1.svg`](hardware/output/v3/racebox-diy-v3-p1.svg) |
| **P2** | `BQ25601` Charger, `MAX17048` Fuel Gauge, `TPS63020` `3.38V`, `LP5907` `3.30V_RF`, `TPS61023` `5.0V` | [`racebox-diy-v3-p2.svg`](hardware/output/v3/racebox-diy-v3-p2.svg) |
| **P3** | `ESP32-S3-WROOM-1-N16R8` Core, Boot/Reset, I2C Pull-Ups, Reserved Pins Table (`41/41` pins) | [`racebox-diy-v3-p3.svg`](hardware/output/v3/racebox-diy-v3-p3.svg) |
| **P4** | `NEO-M9N-00B` (25 Hz), 50 Ω RF Bias-Tee, `CR1220` OR-ing, `ICM-42688-P` IMU & Unused Pins | [`racebox-diy-v3-p4.svg`](hardware/output/v3/racebox-diy-v3-p4.svg) |
| **P5** | `MSP3520` 14-Pin Header (`SDO=NC`, no `Q3`), `TF-01A` microSD, Bus & Jumper Reference Table | [`racebox-diy-v3-p5.svg`](hardware/output/v3/racebox-diy-v3-p5.svg) |
| **P6** | `5× SK6812SIDE-A` (`74AHCT1G125` 5 V shifter), Buttons, `MLT-5020` + Flyback, `JST-SH` ESD | [`racebox-diy-v3-p6.svg`](hardware/output/v3/racebox-diy-v3-p6.svg) |

### 2. BOM v2, EasyEDA Pro Blueprint & PCB Spec
- **JLCPCB PCBA BOM v2 (`115` SMD = `19` Basic / `38` Extended, exact 1-to-1 with Schematic v3):** [`hardware/bom/racebox-diy-bom-v2.csv`](hardware/bom/racebox-diy-bom-v2.csv)
- **Audit Report v2 (all 8+ datasheet fixes v2 → v3):** [`hardware/bom/bom-audit-report-v2.md`](hardware/bom/bom-audit-report-v2.md)
- **EasyEDA Pro V4 Blueprint JSON:** [`hardware/output/racebox-diy-blueprint-v2.json`](hardware/output/racebox-diy-blueprint-v2.json)
- **ERC Verification Report (`0` electrical errors):** [`hardware/output/v3/erc-verification-report-v3.txt`](hardware/output/v3/erc-verification-report-v3.txt)
- **4-Layer L-Shape PCB & 50 Ω CPWG Spec (incl. verified `MSP3520` M3 dims):** [`hardware/pcb/l-shape-outline-and-cpwg-50ohm-spec.md`](hardware/pcb/l-shape-outline-and-cpwg-50ohm-spec.md)

### 3. Datasheets & Typical Application Circuits
- **JLCPCB Component Datasheets (`54/57` BOM v2 lines, `36` unique PDFs):** [`hardware/datasheets/README.md`](hardware/datasheets/README.md)
  - Includes **u-blox `NEO-M9N` Integration Manual (`UBX-19014286`)** with antenna & RF layout chapters: [`pdf/UBLOX_NEO-M9N_IntegrationManual_UBX-19014286.pdf`](hardware/datasheets/pdf/UBLOX_NEO-M9N_IntegrationManual_UBX-19014286.pdf)
  - Includes **LCDWiki `MSP3520` official package**: [`Schematic`](hardware/datasheets/pdf/MSP3520_Schematic.pdf) · [`Mechanical Size / M3 Holes`](hardware/datasheets/pdf/MSP3520_Size.pdf) · [`User Manual (EN)`](hardware/datasheets/pdf/MSP3520_User_Manual_EN.pdf) · [External `ILI9488` Datasheet](https://www.lcdwiki.com/res/MSP3520/ILI9488%20Data%20Sheet.pdf)
  - 3 mechanical BOM parts without raw PDF on JLCPCB API (`IPEX-1`, `CR1220-A1`, `TS-1187A-S16`) are linked to their product pages in [`hardware/datasheets/README.md`](hardware/datasheets/README.md).
- **19 Cropped Typical Circuit & Antenna Diagrams Gallery:** [`hardware/datasheets/typical-circuits/README.md`](hardware/datasheets/typical-circuits/README.md)
- **19-Page Compiled Reference PDF Booklet:** [`hardware/datasheets/typical-circuits/typical-circuits-reference.pdf`](hardware/datasheets/typical-circuits/typical-circuits-reference.pdf)

<details>
<summary><b>Preview: Key Reference Diagrams (GPS Active Antenna Bias-Tee & MSP3520)</b></summary>

![NEO-M9N Active Antenna Bias-Tee](hardware/datasheets/typical-circuits/03_NEO-M9N_Active_Antenna_BiasTee.png)
![MSP3520 Module Schematic](hardware/datasheets/typical-circuits/18_MSP3520_Module_Schematic.png)

</details>

### 4. Design Specs & Plans
- [`docs/specs/2026-12-18-racebox-diy-hardware-pcb-design.md`](docs/specs/2026-12-18-racebox-diy-hardware-pcb-design.md)
- [`docs/plans/2026-12-18-tahap1-implementasi-skematik-bom-pcb.md`](docs/plans/2026-12-18-tahap1-implementasi-skematik-bom-pcb.md)

---

## Verified Critical Notes (Before Assembly / Layout)

- **`BT1` (GNSS backup):** Install a **primary `CR1220` coin cell ONLY** (`BAT54CLT1G` blocks charging; do **NOT** install `ML1220`).
- **`MSP3520` jumper `J1`:** Leave **`OPEN`** when powered from `5V_LCD` (verified against `MSP3520_Schematic.pdf`).
- **`MSP3520` mounting holes:** `4× Ø3.20 mm` (`Ø4.70 mm` keepout), pattern `92.00 × 49.50 mm` (inset `3.00 × 3.42 mm`); 14-pin header span `33.02 mm` (`11.66 mm` offset, `2.00 mm` inset).
- **`B_NEG` isolation:** Never short raw `21700` negative (`B_NEG`) directly to system `GND` (`P-`).
- **`ESP32-S3-N16R8` PSRAM:** `GPIO35`, `GPIO36`, `GPIO37` are internally wired to Octal PSRAM — leave unconnected.

---

## Repository Structure

```text
racebox-diy/
├── docs/
│   ├── specs/                     # Approved hardware & PCB architecture spec
│   └── plans/                     # Stage 1 implementation plan
└── hardware/
    ├── bom/                       # BOM v2 CSV (115 SMD) & audit report
    ├── datasheets/
    │   ├── pdf/                   # 36 JLCPCB PDFs + UBX-19014286 + 3 MSP3520 PDFs
    │   ├── typical-circuits/      # 19 cropped reference PNGs + gallery + PDF booklet
    │   ├── fetch-datasheets.mjs   # Reproducible JLCPCB File API fetcher
    │   ├── manifest.json          # Full metadata & SHA-256 manifest
    │   └── README.md              # 57-line BOM datasheet index
    ├── output/
    │   ├── racebox-diy-blueprint-v2.json
    │   └── v3/                    # 6-sheet A3 Schematic v3 PDF, SVGs & ERC report
    ├── pcb/                       # 4-layer L-shape outline & 50 Ω CPWG spec
    └── schematic/                 # Schematic v3 source, renderer & blueprint exporter
```

## Regenerating Outputs

```bash
node hardware/schematic/render-schematic-v3.mjs
node hardware/schematic/export-blueprint-v2.mjs
node hardware/datasheets/fetch-datasheets.mjs
```

---

## Roadmap

- [x] **Stage 1 — Hardware:** Schematic v3 (6-sheet A3), BOM v2 (live-audited), Blueprint v2 JSON, PCB 4-layer spec, JLCPCB datasheets, `UBX-19014286` antenna guides, `MSP3520` docs & 19 typical-circuit crops.
- [ ] **Stage 2 — PCB Layout & Fabrication:** Import `racebox-diy-blueprint-v2.json` into EasyEDA Pro V4, route 4-layer `JLC04161H-3313` + CPWG 50 Ω, DRC, Gerber/CPL export & JLCPCB order.
- [ ] **Stage 3 — Firmware:** ESP-IDF / LVGL (`UBX` 25 Hz, `ICM-42688-P` fusion, SD logging, drag/lap-timer/racing-line UI).
- [ ] **Stage 4 — Enclosure:** 3D-printed housing with removable `21700` leaf-spring bay & motorcycle/kart/car mounts.

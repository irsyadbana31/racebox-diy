# Phase 5.5 pre-freeze • 2027-01-01 • fabrication hold

[Current review and verification](../output/pcb1-phase5.5-prefreeze-20270101/REVIEW.md) supersedes the historical snapshot below. Measured after GUI save and cold reopen, R24 is C25768 22 kΩ and USB_90R is 0.160 mm wide with 0.220 mm parallel gap. ERC retains the F1 warning. Review the existing C8/C50 paste contact and silk clipping. Both CR1220 ONLY legends conflict with the new manual BR1220 recommendation. See the [updated specification](../../docs/2026-12-31-phase55-spec.md) for owner firmware limits.

## Historical tuned baseline

Measured on 2026-12-31 UTC from EasyEDA project `4208571c8bd9425db59c62cdd44b830c`, PCB `e28c279a3001edce`. The original EasyEDA project name still contains `Phase 5.2 WIP`; schematic sheet versions are `Phase 5.5`. All surgical tuning edits were journaled in `hardware/phase55/tune-journal.jsonl`, saved via GUI `Ctrl+S`, cold-reopened after graceful Close All, and freshly exported here. Owner review of `top.png`, `bottom.png`, and `canvas.png` is pending. **No JLCPCB order has been placed.**

## Surgical Tuning Delta (Pre-Tune -> Cold-Reopened Tuned)

| Item | Pre-Tune | Tuned (Cold-Reopen) | Provenance | Status |
|---|---|---|---|---|
| **1. VBUS (`J1.A4B9/B4A9 -> U2.1/24`)** | `29.915 / 34.618 mΩ` *(1D `vbus.py`: `35.36 / 40.92 mΩ`)* | **`17.430 / 20.170 mΩ`** (`20 °C / 60 °C`) | **Mesh estimate** (`resistance.py`, 0.05 mm) | **PASS** (`<= 25.9 / 30.0 mΩ`) |
| **2a. BAT_RAW (`J5.1 -> F1.1`)** | `0.722 / 0.836 mΩ` | **`0.722 / 0.836 mΩ`** (`20 °C / 60 °C`) | **Mesh estimate** (0.05 mm) | **PASS** |
| **2b. BAT_FUSED (`F1.2 -> Q2.2`)** | `1.209 / 1.399 mΩ` | **`1.209 / 1.399 mΩ`** (`20 °C / 60 °C`) | **Mesh estimate** (0.05 mm) | **PASS** |
| **2c. VBAT_PROT (`Q3.2 -> U2.13/14`)** | `27.957 / 32.352 mΩ` | **`13.593 / 15.730 mΩ`** (`20 °C / 60 °C`) | **Mesh estimate** (0.05 mm) | **PASS** |
| **2d. VSYS (`L1.2 -> U6.10..13`)** | `34.832 / 40.308 mΩ` *(to `U2.15/16`: `5.818 / 6.733`)* | **`9.709 / 11.235 mΩ`** *(to `U2.15/16`: `5.818 / 6.733`)* | **Mesh estimate** (0.05 mm) | **PASS** |
| **2e. 3V3_SYS (`U6.4/5 -> loads`)** | `U8: 26.48 / 30.65`, `U1: 98.27 / 113.72`, `U5: 115.64 / 133.81`, `J3: 112.56 / 130.25 mΩ` | **`U8: 12.019 / 13.908`**, **`U1: 46.302 / 53.581`**, **`U5: 74.141 / 85.796`**, **`J3: 78.017 / 90.281 mΩ`** | **Mesh estimate** (0.05 mm) | **U8 PASS**; long `U1/U5/J3` runs reduced 31–53% within guardrails |
| **3. SPI3_MISO reference gap** | `10.0109 mm` (7 Bottom intervals) | **`3.4171 mm`** (`-65.9%`, 4 short Bottom crossings; `0.0 mm` Top gap) | **Measured** (`reference.log`, Gerber G2) | Improved + 4 companion GND stitching vias |
| **4. C23 (`V_BCKP`, 100 nF)** | `24.79 mm` from `U4.22` | **`2.990 mm`** from `U4.22` at `(96.20, 36.60)` rot `0°` | **Measured** (`FlyingProbeTesting.json`) | **PASS** (`< 5 mm`) |
| **5a. Native ERC (`F1`)** | `0 errors / 1 warning` | **`0 errors / 1 warning`** (`ATTRMATCHCODE` on `F1`) | **Measured** (`erc.json`) | Kept approved custom footprint; no rules suppressed |
| **5b. GBO `"+ BAT 21700"` vs `J6`** | `0.000 mm` overlap on `J6.3` | **`1.906 mm`** min clearance to any `J6` pad | **Measured** (`Gerber_BottomSilkscreenLayer.GBO`) | **PASS** |

## Measured Guardrails & Design Checks

- **Cold-reopen persistence:** `157` components, `1846` tracks, `386` vias, `4/4` copper pours persisted (`pours=4`, `poured=4`).
- **Native DRC:** `0 errors / 0 warnings` (`drc.json`, `passed: true`).
- **Native ERC:** `0 errors / 1 warning` (`ATTRMATCHCODE` on `F1` custom device `BSMD1812-300-16V_RaceBox` / approved footprint `RaceBox_F1_BHFUSE_1812_P5.23` vs stock `F1812`; removing `C883162` breaks BOM parity and reverting to `F1812` violates ECO-02). No rules suppressed.
- **Netlist parity:** Schematic (`schematic.asc`), PCB (`pcb.asc`), and `FlyingProbeTesting.json` match across **`489` pins / `93` nets** (`0` symmetric differences).
- **F1 lands:** Measured `1.780 x 3.150 mm`, pitch `5.231 mm`, inner gap `3.451 mm` (owner target `1.78 x 3.15 mm`, gap `3.45 mm`, ECO-02).
- **USB differential pair:** `USB_DP`/`USB_DM` Bottom-to-G2 non-GND crossings **`0`**, G2 uncovered corridor **`0.0 mm²`** (`verify.log`).
- **InnerLayer1 (G1 / L15):** **`0`** signal tracks (`checks_extra.log`).
- **ESP32_ANT_KEEPOUT:** **`0.0 mm²`** copper across all 4 layers (`reference.log` + `check_contract.py`).
- **GNSS_RF_* CPWG:** **`0.145 mm`** trace width preserved (`checks_extra.log`).
- **Non-EP SMT via overlaps:** **`0`** (`16` EP overlaps remain strictly on `U2.25` and `U6.15`; the owner removed these in the Phase 5.6 Economic PCBA + HASL revision).
- **Locked decisions preserved:** Pi-pad `R41` 18 ohm, `R42=R43` 300 ohm; `CR1220` stays; `ESP32-S3` Bottom DNP hand-solder; no teardrops; IMU remains `LSM6DSV32XTR` (`C22461202`).

## Estimates, Sourcing & Remaining Holds

- **DC copper resistance model (`resistance.py`):** 0.05 mm square mesh over measured native traces, fills, pads, and vias assuming 35 um outer foil, 17.5 um inner foil, 20 um barrel plating, 1.4/0.2 mm spans, ideal equipotential pads/rims, and 20 °C / 60 °C copper resistivity (`1.1572x`). Excludes contact, component, etch, and manufacturing tolerances. Physical four-wire `J1 -> U2` VBUS resistance (`< 40 mΩ` including transitions) and loaded thermal verification remain bench gates.
- **BOM & cost estimate:** Measured `157` design references, `146` Top SMT placements (`57` SMT part numbers); `RT1` (`103AT-2`) is manual hand-fit; `FID1`–`FID3` are optical marks. Estimated **`$28.4295` / board** (`$142.1475` for 5 boards; `$149.8471` pilot including catalog floor and loss) from `stock.csv` snapshot (excludes manual parts, PCB fab, assembly, setup, shipping, and taxes).
- **Pilot sourcing hold (`U8` `C919459`):** Refreshed `stock.csv` (2026-12-31 12:02 UTC) shows `stock = 1158` but `available_order_qty (canPresaleNumber) = 0` versus estimated pilot need `6`. Confirm allocation / presale before ordering.
- **Other open holds:** Owner visual sign-off on `top.png`, `bottom.png`, and `canvas.png`; thermal requalification of `U2`/`U6` and F1 stencil aperture review; bench qualification tests listed in `hardware/interface-contract.json`.

## Deterministic Gate

`make check EXPORT_DIR=hardware/output/pcb1-phase5.5-tuned-20261231` verified `exit 0` (see commit report). Deterministic checks do not replace the open ERC `F1` review, `U8` pilot allocation, bench VBUS four-wire/thermal qualification, or owner visual sign-off.

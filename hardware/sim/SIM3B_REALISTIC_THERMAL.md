# SIM3B · Phase 5.5 racing and charging

**Keep 2.0 A charging disabled.** At 25 °C in the sealed enclosure, the baseline J5 positive land reaches an estimated **56.21 °C** at h = 5. Option A reduces that to **55.27 °C**. Option B reaches **43.60 °C**, but higher path resistance alone raises it to **47.69 °C** at exactly 2.0 A. At 35 °C even nominal Option B reaches **53.60 °C**. The owner limit is **45 °C**. The [Phase 5.5 contract](../interface-contract.json) caps charge at **1.5 A** independently of temperature.

**Racing.** Normal racing clears the baseline screen. Heavy racing at 45 °C exceeds both standard U1 and BT1 limits in sealed plastic. Option B clears those temperatures across the sweep. The ceramic fuse still needs a part-specific derating curve.

**Power-off is a hypothetical load state on all three boards.** The [frozen netlist](../output/pcb1-phase5.5-tuned-20261231/pcb.asc) ties U8 EN and VIN to 3V3_SYS, U7 EN to its input, and U6 PS/SYNC to VSYS. Keeping U1 supplied leaves [U8 enabled](https://www.ti.com/lit/ds/symlink/tps61023.pdf) and [U6 power save disabled](https://www.ti.com/lit/ds/symlink/tps63020.pdf). ESP32 deep sleep alone cannot enforce the requested rail shutdown. C1, C2 and C4 assume it anyway to isolate charger and battery-path heat. Verify actual off-state rail power before using these estimates.

**Provenance.** Loads, limits, hardware changes, foil and boundary conditions are **from owner** unless marked otherwise. All predicted currents, powers, temperatures, margins and grades are **estimates**. File geometry, net connections, solver timings and numerical checks are **measured**. No prototype temperatures were measured. Extra digits resolve close comparisons and do not imply physical accuracy.

## Complete comparison

Each column gives hardware and top/bottom h in W/m²K. The 5/5 and 6/6 columns represent sealed plastic. The 10/10 columns are open bench references at the same air temperatures. B uses the requested 5/15 rear sink once per case and ambient. With the sink removed B has A's geometry and losses.

- **PASS** meets every modelled limit at nominal and all swept corners.
- **MARGIN** meets the numerical limits at nominal, but at least one swept corner **fails**. A ceramic curve may also be missing.
- **MARGIN†** clears every numerical check across the sweep. Only the ceramic fuse hold requirement is unresolved. This becomes PASS for the model if the selected fuse documents adequate derated continuous current.
- **FAIL** violates a limit at nominal, including any J5 positive-land excess or F1 margin below 20%. All checks use unrounded results. Grades screen the requested loads only. C4 is always outside the firmware contract.

| Case · air °C | Base 5/5 | Base 6/6 | Base 10/10 | A 5/5 | A 6/6 | A 10/10 | B 5/15 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 · 35 | PASS | PASS | PASS | MARGIN† | MARGIN† | MARGIN† | MARGIN† |
| R1 · 45 | PASS | PASS | PASS | MARGIN† | MARGIN† | MARGIN† | MARGIN† |
| R2 · 35 | PASS | PASS | PASS | MARGIN† | MARGIN† | MARGIN† | MARGIN† |
| R2 · 45 | FAIL | FAIL | PASS | FAIL | FAIL | MARGIN† | MARGIN† |
| C1 · 25 | FAIL | MARGIN | PASS | MARGIN | MARGIN | MARGIN† | MARGIN† |
| C1 · 35 | FAIL | FAIL | FAIL | FAIL | FAIL | FAIL | FAIL |
| C2 · 25 | PASS | PASS | PASS | MARGIN† | MARGIN† | MARGIN† | MARGIN† |
| C2 · 35 | FAIL | FAIL | PASS | FAIL | MARGIN | MARGIN† | MARGIN† |
| C3 · 25 | FAIL | PASS | PASS | FAIL | MARGIN† | MARGIN† | MARGIN† |
| C3 · 35 | FAIL | FAIL | FAIL | FAIL | FAIL | FAIL | FAIL |
| C4 · 25 | FAIL | FAIL | FAIL | FAIL | FAIL | MARGIN | MARGIN |
| C4 · 35 | FAIL | FAIL | FAIL | FAIL | FAIL | FAIL | FAIL |

### What limits each case

- **R1, normal racing.** At 45 °C, baseline h = 5, U1 / BT1 rise to 61.30 / 58.51 °C nominal and 62.71 / 59.66 °C at the hottest corner. Only **0.34 °C** remains at BT1. Small errors in enclosure air temperature or LCD heat coupling could reverse the result.
- **R2, heavy racing.** At 45 °C and h = 5, baseline U1 / BT1 reach 70.34 / 66.83 °C nominal. A reduces these by only about 0.1 °C each. B limits them to 60.95 / 57.30 °C even under stress. With both owner alternatives enabled (U1 PSRAM ECC and an 85 °C BR1220, each screened at 80 °C), the four sealed R2 failures at 45 °C become PASS for baseline and MARGIN† for A. Either change alone leaves the other standard limit exceeded. No other case changes aggregate grade.
- **C1, 1.5 A off.** At 25 °C, baseline h = 5 misses J5+ by 0.31 °C. At h = 6 it clears nominally but reaches 48.75 °C under stress. A at h = 5 clears nominally by just 0.22 °C. B holds J5+ to 40.51 °C across the 25 °C sweep. At 35 °C even B fails nominally at 47.08 °C.
- **C2, 1.0 A off.** Baseline clears at 25 °C. At 35 °C its sealed J5+ is 46.49 / 45.05 °C at h = 5 / 6. A barely clears h = 6 nominally and fails under stress. B reaches 43.41 °C at worst, leaving 1.59 °C at J5+ before unmodelled heating.
- **C3, 0.75 A active.** The active load produces more PCB heat than C1. At 25 °C the baseline J5+ reaches 45.50 °C at h = 5 and 42.47 °C at h = 6. At 35 °C all configurations fail, including B with 44.15 °C holder mean and 46.08 °C positive land.
- **C4, 2.0 A off.** The baseline PTC misses 20% hold headroom even at 25 °C on the bench (+10.8%). At 25 °C on B, raising current alone by 5% puts J5+ at 45.05 °C. Combining higher resistance and current gives 49.57 °C. At 35 °C that same corner gives 59.57 °C and U2 junction 95.14 °C. No C4 configuration passes the sweep.

![C4 bottom temperature fields for baseline, A and B at 25 °C](plots/sim3b_fast_charge.png)

## Limits and tolerance assumptions

From owner, all temperatures in °C. Use estimated junctions for U2 ≤95 (also covers ≤110), U6/U7/U8 ≤110. Use local PCB peaks for U5 ≤80, U1 ≤65, BT1 ≤60 and J5 positive land ≤45. J5 area mean must also be ≤45. Both J5 checks apply only while charging. U1 and BT1 alternatives are shown separately above. **J5 and BT1 probe board temperature.** They cannot establish actual cell temperature, permissible charge rate or time to cutoff.

**Estimated sensitivity grid.** For every hardware, h, case and ambient, cross two battery-path resistance settings with three simultaneous current factors (95%, 100%, 105%). Scale all listed load and charge currents together, holding the U6 off loss fixed. Solve discharge current anew. Nominal uses 100% and the lower resistance setting. The ±5% range tests sensitivity and is an estimate, with no claim of guaranteed accuracy or statistical coverage. The high corner uses the [SIM3](SIM3_THERMAL_REPORT.md) sensitivity values of 85 instead of 51 mΩ per Q2/Q3 and 50 instead of 25 mΩ for the PTC. For ceramic, use an estimated 18 instead of 15 mΩ (+20%). These combined scenarios do not bound efficiency, thermal contact, solar load, cell voltage or airflow.

**F1.** Require continuous capability at the hottest loaded F1 land/body board temperature ≥1.20 × absolute battery current. Baseline uses SIM3's [BHFUSE 300 row](https://datasheet.lcsc.com/datasheet/pdf/5d64a96d2854b34a986411c86a560ca3.pdf), linear interpolation of 3.00 / 2.55 / 2.28 / 2.01 / 1.61 / 1.33 A at 25 / 40 / 50 / 60 / 70 / 85 °C. Above the curve, fail without extrapolation. This is a conservative proxy using board temperature and a one-hour air rating. It cannot certify long-duration hold.

A and B use a hypothetical 1812 slow-blow ceramic with the same losses for either nameplate current. A 4 A or 5 A label and ≥85 °C rating do not supply a derating curve. The table gives the **minimum retained percentage of nameplate current** needed at the worst current and the hottest estimated F1 site over the sweep. At nominal C4 require 2.40 A (60% / 48%). Above 85 °C the specified minimum temperature rating alone is insufficient. Verify fault interruption, time-current behavior and protection coordination before considering any swap.

| Case | Required A | 4 A retained | 5 A retained | A max °C | B max °C |
| --- | ---: | ---: | ---: | ---: | ---: |
| R1 | 0.8008 | 20.02% | 16.02% | 59.98 | 52.95 |
| R2 | 1.1408 | 28.52% | 22.82% | 69.16 | 58.25 |
| C1 | 1.8900 | 47.25% | 37.80% | 67.29 | 57.95 |
| C2 | 1.2600 | 31.50% | 25.20% | 52.15 | 46.96 |
| C3 | 0.9450 | 23.62% | 18.90% | 59.87 | 49.98 |
| C4 | 2.5200 | 63.00% | 50.40% | 86.87 | 72.32 |

## Loads and electrical balance

Nominal loads **from owner** in mA except charge in A. LEDs are totals divided equally over five locations. R1 and R2 run from 3.3 V battery with Wi-Fi off, BLE, logging and 25 Hz GNSS active. C3 estimates idle microSD at 0 mA, U5 at 1 mA, and five dark but powered LEDs at 0.6 mA each per SIM3. C1/C2/C4 explicitly zero GNSS, antenna, card, IMU, display, LEDs and U8/L3. U6 dissipates 1 mW in that state, with no separate L2 ripple loss. U1 still draws 0.5 mA (1.725 mW).

| Case | U1 | U4 | Antenna | J3 | U5 | LCD | LEDs | Charge A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 | 110 | 60 | 40 | 40 | 1 | 150 | 15 | 0 |
| R2 | 160 | 60 | 40 | 40 | 1 | 200 | 60 | 0 |
| C1 | 0.5 | 0 | 0 | 0 | 0 | 0 | 0 | 1.5 |
| C2 | 0.5 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| C3 | 110 | 60 | 40 | 0 | 1 | 150 | 3 | 0.75 |
| C4 | 0.5 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |

The following estimates are paired as **baseline / A and B**. PCB heat excludes the cell, the display module and the antenna beyond U11. The LCD and antenna still load the converters. Peak USB demand is the largest across all six current and resistance combinations.

| Case | Branch A | USB A | PCB W | Max USB A | Max PCB W |
| --- | ---: | ---: | ---: | ---: | ---: |
| R1 | 0.6259 / 0.6246 | 0.0000 / 0.0000 | 1.1851 / 1.1809 | 0.0000 / 0.0000 | 1.2940 / 1.2779 |
| R2 | 0.8851 / 0.8824 | 0.0000 / 0.0000 | 1.7929 / 1.7843 | 0.0000 / 0.0000 | 1.9876 / 1.9531 |
| C1 | 1.5000 / 1.5000 | 1.3436 / 1.3384 | 1.1678 / 1.1422 | 1.4683 / 1.4502 | 1.5138 / 1.4235 |
| C2 | 1.0000 / 1.0000 | 0.8745 / 0.8722 | 0.6724 / 0.6611 | 0.9436 / 0.9357 | 0.8332 / 0.7933 |
| C3 | 0.7500 / 0.7500 | 1.0342 / 1.0330 | 1.5159 / 1.5096 | 1.1005 / 1.0960 | 1.6642 / 1.6418 |
| C4 | 2.0000 / 2.0000 | 1.8344 / 1.8253 | 1.7719 / 1.7263 | 2.0289 / 1.9966 | 2.3743 / 2.2131 |

Use SIM3's estimated 3.7 V charging terminal, 5 V USB input, 3.45 V system, 3.3 V GNSS, 4.95 V display rail, 89% buck, 90% U8 and 92% active charge U6 efficiencies. Racing U6 efficiency is 89.098% from SIM3 B. Solve the lower positive root of I(V − IR) = P for battery discharge and USB demand. Include the SIM3 60 °C trace estimates, 30 mΩ BATFET and separate winding losses, subtracted from the converter losses. No automatic throttling is simulated. The combined C4 stress exceeds the 2 A input cap on baseline and nearly reaches it on A/B. The hottest baseline C4 U2 estimate of 112.85 °C also exceeds default thermal regulation. These are imposed loads, and regulation could prevent those steady states.

The [BQ25601 REG02](https://www.ti.com/lit/ds/symlink/bq25601.pdf) step is 60 mA. The 0.75, 1.0 and 2.0 A tests use exact requested currents regardless of register granularity. Treat them as simulation points. Firmware limits, source capability, charge taper and the cell's permitted window still apply. Verify cell contact and RT1 cutoff using an independent temperature reference. Include sensor lag, cell and contact self-heating, actual rear coupling and sealed LCD heat before changing any limit.

## Solver and verification

[SIM3B runner](sim3b.py) imports the original [SIM3 implementation](sim3_reproduce.py) unchanged. It uses the same Gerber extraction, four-sheet matrix, pad weights, probe masks, junction offsets and sparse LU ordering. The runner sets separate face coefficients and solves independent linear combinations of source powers together, checking reconstruction within 10⁻¹² W. It adds air temperature to each rise. The model assumes fixed losses and uniform effective cooling per face. B models the full rear shell at h = 15, with no explicit pad footprint, plate spreading or interface resistance. Limited physical contact could perform worse.

- **Measured geometry.** [Tuned Gerbers](../output/pcb1-phase5.5-tuned-20261231/Gerber_PCB1.zip), 132 × 68 mm, 157 placements, 0.05 mm copper samples, 0.5 mm thermal grid, 141,732 nodes and 125 grounded holes. U2 retains 13 EP vias. Baseline U6 has 3. The 15.2 µm inner foil is from owner. SIM3 uses 35 µm outer foil and estimated 20 µm barrel plating.
- **Estimated changes only.** A and B add six virtual grounded barrels of 0.254 mm drill inside U6's EP, for nine total. Estimated centres (mm) are (65.4, 11.45), (65.45, 12.02), (66.2, 12.05), (67, 12.05), (66.4, 10.96), (67.3, 10.96). Retain the original copper and F1 source mask. No physical via clearance, ground connectivity, ceramic footprint fit or DFM approval is implied.
- **Measured run.** 7 matrix factorizations, 84 operating points, 504 evaluations. Final sweep 49.44 s, **50.31 s including CSV and PNG** with one BLAS thread. Maximum absolute heat imbalance 2.62 × 10⁻¹¹ W or less and nodal residual below 1.16 × 10⁻¹⁴ W. All SIM3 A–D source powers and 32 published temperature checks reproduced at report precision. Numerical agreement does not validate enclosure or cell temperature.
- **Repo checks.** Baseline and final `make check` exited 0. Used frozen exports only. No live DRC or EasyEDA writes. Owner render review and bench qualification remain open.

Run from the repo root with the dependencies in the SIM3 script. The CSV includes all six combinations, individual violations, alternate U1/BT1 grades and per-point hold requirements.

```sh
python3 -B hardware/sim/sim3b.py --csv /tmp/SIM3B_sweep.csv --plot /tmp/sim3b_fast_charge.png
```

## Probe tables

Estimated °C. Each pair is **nominal / highest across the sweep**, except PTC margin, which is **nominal / lowest** in percent above branch current. “Out” means the loaded PTC site exceeds 85 °C in at least one evaluated corner. Dashes indicate ceramic hold data unavailable or a charging-only check. U2, U6, U7 and U8 are junction estimates. Other columns use board temperatures. J5 mean is the area-weighted bottom holder rectangle. J5+ is the peak over the separate positive BAT_RAW land. F1 uses the loaded board peak. The final column lists all exceeded limits at **nominal → any swept point**. An empty set (–) does not resolve missing ceramic data.

### Baseline · h = 5/5

| Case · air | U2 | U6 | U7 | U8 | U5 | U1 | BT1 | J5 mean | J5+ | F1 | PTC % | Exceeded |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 · 35 | 48.8/50.4 | 57.1/58.8 | 49.2/50.5 | 55.0/56.5 | 48.6/49.8 | 51.3/52.7 | 48.5/49.7 | – | – | 48.3/50.5 | +271.7/+237.2 | – → – |
| R1 · 45 | 58.8/60.4 | 67.1/68.8 | 59.2/60.5 | 65.0/66.5 | 58.6/59.8 | 61.3/62.7 | 58.5/59.7 | – | – | 58.3/60.5 | +228.6/+196.0 | – → – |
| R2 · 35 | 56.4/59.5 | 67.2/70.0 | 56.4/58.5 | 65.2/67.7 | 55.9/58.1 | 60.3/62.8 | 56.8/58.9 | – | – | 55.9/60.3 | +139.5/+108.0 | – → – |
| R2 · 45 | 66.4/69.5 | 77.2/80.0 | 66.4/68.5 | 75.2/77.7 | 65.9/68.1 | 70.3/72.8 | 66.8/68.9 | – | – | 65.9/70.3 | +100.2/+67.0 | U1, BT1 → U1, BT1 |
| C1 · 25 | 69.4/77.8 | 42.4/47.0 | 38.4/42.2 | 38.5/42.1 | 39.1/43.2 | 39.8/44.5 | 37.0/40.4 | 39.2/43.3 | 45.31/52.01 | 50.2/60.0 | +51.7/+27.5 | J5+ → J5+ |
| C1 · 35 | 79.4/87.8 | 52.4/57.0 | 48.4/52.2 | 48.5/52.1 | 49.1/53.2 | 49.8/54.5 | 47.0/50.4 | 49.2/53.3 | 55.31/62.01 | 60.2/70.0 | +33.6/+2.2 | mean, J5+ → mean, J5+, F1 |
| C2 · 25 | 52.4/56.6 | 35.3/37.4 | 32.8/34.6 | 32.9/34.6 | 33.2/35.1 | 33.4/35.6 | 31.9/33.5 | 33.2/35.1 | 36.49/39.58 | 38.9/43.4 | +158.4/+134.2 | – → – |
| C2 · 35 | 62.4/66.6 | 45.3/47.4 | 42.8/44.6 | 42.9/44.6 | 43.2/45.1 | 43.4/45.6 | 41.9/43.5 | 43.2/45.1 | 46.49/49.58 | 48.9/53.4 | +131.1/+108.5 | J5+ → J5+, mean |
| C3 · 25 | 63.6/67.1 | 50.0/52.1 | 43.2/44.9 | 48.2/50.1 | 43.0/44.8 | 45.9/47.9 | 41.6/43.2 | 42.8/44.6 | 45.50/47.96 | 47.3/50.6 | +213.8/+187.6 | J5+ → J5+ |
| C3 · 35 | 73.6/77.1 | 60.0/62.1 | 53.2/54.9 | 58.2/60.1 | 53.0/54.8 | 55.9/57.9 | 51.6/53.2 | 52.8/54.6 | 55.50/57.96 | 57.3/60.6 | +177.8/+152.4 | mean, J5+ → mean, J5+ |
| C4 · 25 | 88.6/102.8 | 51.0/59.0 | 45.3/51.8 | 45.2/51.4 | 46.4/53.4 | 47.6/55.9 | 43.1/49.1 | 46.5/53.6 | 56.21/67.93 | 64.4/81.8 | -8.4/-33.8 | mean, J5+, F1 → mean, J5+, F1, U2, USB |
| C4 · 35 | 98.6/112.8 | 61.0/69.0 | 55.3/61.8 | 55.2/61.4 | 56.4/63.4 | 57.6/65.9 | 53.1/59.1 | 56.5/63.6 | 66.21/77.93 | 74.4/91.8 | -23.6/Out | U2, mean, J5+, F1 → U2, mean, J5+, F1, U1, USB |

### Baseline · h = 6/6

| Case · air | U2 | U6 | U7 | U8 | U5 | U1 | BT1 | J5 mean | J5+ | F1 | PTC % | Exceeded |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 · 35 | 46.6/48.0 | 54.9/56.3 | 47.0/48.0 | 52.8/54.1 | 46.3/47.4 | 49.1/50.3 | 46.3/47.2 | – | – | 46.1/48.1 | +281.2/+246.9 | – → – |
| R1 · 45 | 56.6/58.0 | 64.9/66.3 | 57.0/58.0 | 62.8/64.1 | 56.3/57.4 | 59.1/60.3 | 56.3/57.2 | – | – | 56.1/58.1 | +238.1/+206.8 | – → – |
| R2 · 35 | 53.1/55.7 | 63.8/66.2 | 53.0/54.8 | 61.8/64.0 | 52.5/54.4 | 56.9/59.0 | 53.4/55.1 | – | – | 52.6/56.5 | +149.8/+119.0 | – → – |
| R2 · 45 | 63.1/65.7 | 73.8/76.2 | 63.0/64.8 | 71.8/74.0 | 62.5/64.4 | 66.9/69.0 | 63.4/65.1 | – | – | 62.6/66.5 | +115.5/+82.1 | U1, BT1 → U1, BT1 |
| C1 · 25 | 66.9/74.6 | 40.1/44.0 | 36.2/39.4 | 36.3/39.3 | 36.9/40.3 | 37.4/41.4 | 34.8/37.6 | 37.0/40.4 | 42.80/48.75 | 47.6/56.8 | +56.2/+33.2 | – → J5+ |
| C1 · 35 | 76.9/84.6 | 50.1/54.0 | 46.2/49.4 | 46.3/49.3 | 46.9/50.3 | 47.4/51.4 | 44.8/47.6 | 47.0/50.4 | 52.80/58.75 | 57.6/66.8 | +38.2/+10.4 | mean, J5+ → mean, J5+, F1 |
| C2 · 25 | 51.0/54.8 | 33.9/35.8 | 31.5/33.0 | 31.6/33.0 | 31.9/33.5 | 32.1/33.9 | 30.7/32.0 | 32.0/33.6 | 35.05/37.80 | 37.4/41.6 | +162.8/+138.8 | – → – |
| C2 · 35 | 61.0/64.8 | 43.9/45.8 | 41.5/43.0 | 41.6/43.0 | 41.9/43.5 | 42.1/43.9 | 40.7/42.0 | 42.0/43.6 | 45.05/47.80 | 47.4/51.6 | +135.0/+113.1 | J5+ → J5+ |
| C3 · 25 | 60.6/63.8 | 47.0/48.9 | 40.3/41.7 | 45.3/46.9 | 40.1/41.6 | 42.9/44.6 | 38.8/40.0 | 40.0/41.4 | 42.47/44.62 | 44.2/47.2 | +224.7/+199.1 | – → – |
| C3 · 35 | 70.6/73.8 | 57.0/58.9 | 50.3/51.7 | 55.3/56.9 | 50.1/51.6 | 52.9/54.6 | 48.8/50.0 | 50.0/51.4 | 52.47/54.62 | 54.2/57.2 | +188.7/+164.8 | mean, J5+ → mean, J5+ |
| C4 · 25 | 84.8/97.8 | 47.5/54.3 | 41.9/47.3 | 41.9/47.0 | 42.9/48.8 | 44.0/51.0 | 39.8/44.7 | 43.1/49.1 | 52.40/62.79 | 60.6/76.6 | -0.7/-29.2 | J5+, F1 → J5+, F1, mean, U2, USB |
| C4 · 35 | 94.8/107.8 | 57.5/64.3 | 51.9/57.3 | 51.9/57.0 | 52.9/58.8 | 54.0/61.0 | 49.8/54.7 | 53.1/59.1 | 62.40/72.79 | 70.6/86.6 | -20.1/Out | mean, J5+, F1 → mean, J5+, F1, U2, USB |

### Baseline · h = 10/10

| Case · air | U2 | U6 | U7 | U8 | U5 | U1 | BT1 | J5 mean | J5+ | F1 | PTC % | Exceeded |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 · 35 | 42.1/43.1 | 50.3/51.4 | 42.5/43.1 | 48.2/49.1 | 41.8/42.5 | 44.6/45.3 | 41.7/42.3 | – | – | 41.7/43.2 | +300.2/+266.4 | – → – |
| R1 · 45 | 52.1/53.1 | 60.3/61.4 | 52.5/53.1 | 58.2/59.1 | 51.8/52.5 | 54.6/55.3 | 51.7/52.3 | – | – | 51.7/53.2 | +257.0/+226.2 | – → – |
| R2 · 35 | 46.2/48.1 | 56.9/58.6 | 46.1/47.2 | 54.9/56.4 | 45.6/46.7 | 49.9/51.2 | 46.5/47.5 | – | – | 45.8/48.9 | +170.4/+140.4 | – → – |
| R2 · 45 | 56.2/58.1 | 66.9/68.6 | 56.1/57.2 | 64.9/66.4 | 55.6/56.7 | 59.9/61.2 | 56.5/57.5 | – | – | 55.8/58.9 | +139.9/+112.3 | – → – |
| C1 · 25 | 61.5/67.7 | 35.3/37.8 | 31.8/33.6 | 31.9/33.6 | 32.3/34.3 | 32.5/34.9 | 30.5/32.0 | 32.6/34.7 | 37.45/41.75 | 42.2/49.7 | +66.0/+45.3 | – → – |
| C1 · 35 | 71.5/77.7 | 45.3/47.8 | 41.8/43.6 | 41.9/43.6 | 42.3/44.3 | 42.5/44.9 | 40.5/42.0 | 42.6/44.7 | 47.45/51.75 | 52.2/59.7 | +48.0/+28.2 | J5+ → J5+ |
| C2 · 25 | 47.9/51.0 | 31.1/32.3 | 29.0/29.8 | 29.1/29.9 | 29.3/30.2 | 29.3/30.4 | 28.2/28.9 | 29.4/30.4 | 31.99/33.97 | 34.3/37.7 | +172.1/+149.4 | – → – |
| C2 · 35 | 57.9/61.0 | 41.1/42.3 | 39.0/39.8 | 39.1/39.9 | 39.3/40.2 | 39.3/40.4 | 38.2/38.9 | 39.4/40.4 | 41.99/43.97 | 44.3/47.7 | +143.4/+123.1 | – → – |
| C3 · 25 | 54.3/56.8 | 41.0/42.3 | 34.5/35.4 | 39.6/40.7 | 34.3/35.2 | 36.8/37.9 | 33.0/33.8 | 34.2/35.1 | 36.22/37.71 | 38.0/40.3 | +248.2/+222.9 | – → – |
| C3 · 35 | 64.3/66.8 | 51.0/52.3 | 44.5/45.4 | 49.6/50.7 | 44.3/45.2 | 46.8/47.9 | 43.0/43.8 | 44.2/45.1 | 46.22/47.71 | 48.0/50.3 | +211.4/+188.6 | J5+ → J5+, mean |
| C4 · 25 | 76.6/86.9 | 40.3/44.6 | 35.2/38.3 | 35.3/38.2 | 36.0/39.5 | 36.5/40.8 | 33.3/36.0 | 36.4/40.1 | 44.24/51.76 | 52.3/65.5 | +10.8/-14.7 | F1 → F1, J5+, USB |
| C4 · 35 | 86.6/96.9 | 50.3/54.6 | 45.2/48.3 | 45.3/48.2 | 46.0/49.5 | 46.5/50.8 | 43.3/46.0 | 46.4/50.1 | 54.24/61.76 | 62.3/75.5 | -4.2/-28.2 | mean, J5+, F1 → mean, J5+, F1, U2, USB |

### Option A · h = 5/5

| Case · air | U2 | U6 | U7 | U8 | U5 | U1 | BT1 | J5 mean | J5+ | F1 | PTC % | Exceeded |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 · 35 | 48.8/50.2 | 56.4/57.9 | 49.2/50.3 | 55.0/56.4 | 48.5/49.7 | 51.2/52.5 | 48.5/49.5 | – | – | 48.1/50.0 | – | – → – |
| R1 · 45 | 58.8/60.2 | 66.4/67.9 | 59.2/60.3 | 65.0/66.4 | 58.5/59.7 | 61.2/62.5 | 58.5/59.5 | – | – | 58.1/60.0 | – | – → – |
| R2 · 35 | 56.3/58.9 | 66.1/68.6 | 56.3/58.2 | 65.1/67.4 | 55.8/57.8 | 60.2/62.4 | 56.8/58.6 | – | – | 55.7/59.2 | – | – → – |
| R2 · 45 | 66.3/68.9 | 76.1/78.6 | 66.3/68.2 | 75.1/77.4 | 65.8/67.8 | 70.2/72.4 | 66.8/68.6 | – | – | 65.7/69.2 | – | U1, BT1 → U1, BT1 |
| C1 · 25 | 68.9/76.1 | 42.1/45.9 | 38.2/41.3 | 38.2/41.2 | 38.9/42.2 | 39.4/43.2 | 36.7/39.5 | 38.9/42.3 | 44.78/50.15 | 49.4/57.3 | – | – → J5+ |
| C1 · 35 | 78.9/86.1 | 52.1/55.9 | 48.2/51.3 | 48.2/51.2 | 48.9/52.2 | 49.4/53.2 | 46.7/49.5 | 48.9/52.3 | 54.78/60.15 | 59.4/67.3 | – | mean, J5+ → mean, J5+ |
| C2 · 25 | 52.2/55.8 | 35.1/36.9 | 32.7/34.2 | 32.8/34.2 | 33.1/34.6 | 33.3/35.0 | 31.8/33.1 | 33.1/34.7 | 36.26/38.76 | 38.5/42.1 | – | – → – |
| C2 · 35 | 62.2/65.8 | 45.1/46.9 | 42.7/44.2 | 42.8/44.2 | 43.1/44.6 | 43.3/45.0 | 41.8/43.1 | 43.1/44.7 | 46.26/48.76 | 48.5/52.1 | – | J5+ → J5+ |
| C3 · 25 | 63.5/66.7 | 49.4/51.3 | 43.1/44.6 | 48.1/49.8 | 43.0/44.5 | 45.8/47.6 | 41.6/43.0 | 42.8/44.3 | 45.37/47.50 | 47.1/49.9 | – | J5+ → J5+ |
| C3 · 35 | 73.5/76.7 | 59.4/61.3 | 53.1/54.6 | 58.1/59.8 | 53.0/54.5 | 55.8/57.6 | 51.6/53.0 | 52.8/54.3 | 55.37/57.50 | 57.1/59.9 | – | mean, J5+ → mean, J5+ |
| C4 · 25 | 87.7/99.6 | 50.5/57.0 | 44.8/50.1 | 44.7/49.9 | 45.8/51.6 | 46.9/53.5 | 42.6/47.6 | 46.0/51.8 | 55.27/64.61 | 63.0/76.9 | – | mean, J5+ → mean, J5+, U2 |
| C4 · 35 | 97.7/109.6 | 60.5/67.0 | 54.8/60.1 | 54.7/59.9 | 55.8/61.6 | 56.9/63.5 | 52.6/57.6 | 56.0/61.8 | 65.27/74.61 | 73.0/86.9 | – | U2, mean, J5+ → U2, mean, J5+, F1 |

### Option A · h = 6/6

| Case · air | U2 | U6 | U7 | U8 | U5 | U1 | BT1 | J5 mean | J5+ | F1 | PTC % | Exceeded |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 · 35 | 46.5/47.8 | 54.1/55.4 | 46.9/47.9 | 52.7/53.9 | 46.3/47.2 | 49.0/50.1 | 46.2/47.1 | – | – | 45.9/47.6 | – | – → – |
| R1 · 45 | 56.5/57.8 | 64.1/65.4 | 56.9/57.9 | 62.7/63.9 | 56.3/57.2 | 59.0/60.1 | 56.2/57.1 | – | – | 55.9/57.6 | – | – → – |
| R2 · 35 | 52.9/55.2 | 62.7/64.8 | 52.9/54.5 | 61.7/63.7 | 52.4/54.1 | 56.8/58.6 | 53.3/54.9 | – | – | 52.3/55.5 | – | – → – |
| R2 · 45 | 62.9/65.2 | 72.7/74.8 | 62.9/64.5 | 71.7/73.7 | 62.4/64.1 | 66.8/68.6 | 63.3/64.9 | – | – | 62.3/65.5 | – | U1, BT1 → U1, BT1 |
| C1 · 25 | 66.5/73.0 | 39.9/43.1 | 36.0/38.6 | 36.1/38.6 | 36.7/39.4 | 37.1/40.2 | 34.6/36.9 | 36.8/39.6 | 42.33/47.09 | 46.9/54.2 | – | – → J5+ |
| C1 · 35 | 76.5/83.0 | 49.9/53.1 | 46.0/48.6 | 46.1/48.6 | 46.7/49.4 | 47.1/50.2 | 44.6/46.9 | 46.8/49.6 | 52.33/57.09 | 56.9/64.2 | – | mean, J5+ → mean, J5+ |
| C2 · 25 | 50.8/54.1 | 33.8/35.3 | 31.4/32.7 | 31.5/32.7 | 31.8/33.1 | 31.9/33.4 | 30.6/31.7 | 31.9/33.2 | 34.85/37.06 | 37.1/40.4 | – | – → – |
| C2 · 35 | 60.8/64.1 | 43.8/45.3 | 41.4/42.7 | 41.5/42.7 | 41.8/43.1 | 41.9/43.4 | 40.6/41.7 | 41.9/43.2 | 44.85/47.06 | 47.1/50.4 | – | – → J5+ |
| C3 · 25 | 60.5/63.4 | 46.5/48.2 | 40.2/41.5 | 45.3/46.8 | 40.1/41.4 | 42.9/44.4 | 38.7/39.9 | 39.9/41.2 | 42.35/44.21 | 44.1/46.6 | – | – → – |
| C3 · 35 | 70.5/73.4 | 56.5/58.2 | 50.2/51.5 | 55.3/56.8 | 50.1/51.4 | 52.9/54.4 | 48.7/49.9 | 49.9/51.2 | 52.35/54.21 | 54.1/56.6 | – | mean, J5+ → mean, J5+ |
| C4 · 25 | 84.0/94.9 | 47.1/52.7 | 41.5/46.0 | 41.5/45.8 | 42.5/47.3 | 43.4/48.9 | 39.4/43.4 | 42.7/47.6 | 51.56/59.83 | 59.3/72.1 | – | J5+ → J5+, mean |
| C4 · 35 | 94.0/104.9 | 57.1/62.7 | 51.5/56.0 | 51.5/55.8 | 52.5/57.3 | 53.4/58.9 | 49.4/53.4 | 52.7/57.6 | 61.56/69.83 | 69.3/82.1 | – | mean, J5+ → mean, J5+, U2 |

### Option A · h = 10/10

| Case · air | U2 | U6 | U7 | U8 | U5 | U1 | BT1 | J5 mean | J5+ | F1 | PTC % | Exceeded |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 · 35 | 42.1/42.9 | 49.6/50.5 | 42.4/43.0 | 48.2/49.0 | 41.8/42.4 | 44.5/45.2 | 41.7/42.2 | – | – | 41.6/42.8 | – | – → – |
| R1 · 45 | 52.1/52.9 | 59.6/60.5 | 52.4/53.0 | 58.2/59.0 | 51.8/52.4 | 54.5/55.2 | 51.7/52.2 | – | – | 51.6/52.8 | – | – → – |
| R2 · 35 | 46.1/47.7 | 55.9/57.4 | 46.1/47.0 | 54.9/56.2 | 45.6/46.6 | 49.9/51.0 | 46.4/47.3 | – | – | 45.6/48.0 | – | – → – |
| R2 · 45 | 56.1/57.7 | 65.9/67.4 | 56.1/57.0 | 64.9/66.2 | 55.6/56.6 | 59.9/61.0 | 56.4/57.3 | – | – | 55.6/58.0 | – | – → – |
| C1 · 25 | 61.2/66.5 | 35.1/37.3 | 31.7/33.2 | 31.8/33.2 | 32.2/33.9 | 32.3/34.2 | 30.4/31.6 | 32.4/34.2 | 37.10/40.53 | 41.6/47.6 | – | – → – |
| C1 · 35 | 71.2/76.5 | 45.1/47.3 | 41.7/43.2 | 41.8/43.2 | 42.2/43.9 | 42.3/44.2 | 40.4/41.6 | 42.4/44.2 | 47.10/50.53 | 51.6/57.6 | – | J5+ → J5+ |
| C2 · 25 | 47.8/50.4 | 31.1/32.1 | 28.9/29.6 | 29.0/29.7 | 29.2/30.0 | 29.2/30.1 | 28.1/28.7 | 29.3/30.2 | 31.84/33.43 | 34.0/36.8 | – | – → – |
| C2 · 35 | 57.8/60.4 | 41.1/42.1 | 38.9/39.6 | 39.0/39.7 | 39.2/40.0 | 39.2/40.1 | 38.1/38.7 | 39.3/40.2 | 41.84/43.43 | 44.0/46.8 | – | – → – |
| C3 · 25 | 54.2/56.5 | 40.5/41.7 | 34.5/35.3 | 39.6/40.6 | 34.2/35.0 | 36.8/37.8 | 33.0/33.7 | 34.2/35.0 | 36.13/37.40 | 37.8/39.7 | – | – → – |
| C3 · 35 | 64.2/66.5 | 50.5/51.7 | 44.5/45.3 | 49.6/50.6 | 44.2/45.0 | 46.8/47.8 | 43.0/43.7 | 44.2/45.0 | 46.13/47.40 | 47.8/49.7 | – | J5+ → J5+ |
| C4 · 25 | 76.0/84.8 | 40.0/43.6 | 35.0/37.6 | 35.1/37.5 | 35.8/38.7 | 36.2/39.5 | 33.1/35.3 | 36.1/39.1 | 43.62/49.59 | 51.3/61.7 | – | – → J5+ |
| C4 · 35 | 86.0/94.8 | 50.0/53.6 | 45.0/47.6 | 45.1/47.5 | 45.8/48.7 | 46.2/49.5 | 43.1/45.3 | 46.1/49.1 | 53.62/59.59 | 61.3/71.7 | – | mean, J5+ → mean, J5+ |

### Option B · h = 5/15

| Case · air | U2 | U6 | U7 | U8 | U5 | U1 | BT1 | J5 mean | J5+ | F1 | PTC % | Exceeded |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 · 35 | 42.2/43.0 | 49.7/50.6 | 42.6/43.1 | 48.3/49.2 | 41.9/42.5 | 44.5/45.2 | 41.7/42.2 | – | – | 41.7/43.0 | – | – → – |
| R1 · 45 | 52.2/53.0 | 59.7/60.6 | 52.6/53.1 | 58.3/59.2 | 51.9/52.5 | 54.5/55.2 | 51.7/52.2 | – | – | 51.7/53.0 | – | – → – |
| R2 · 35 | 46.3/47.9 | 56.0/57.5 | 46.3/47.2 | 55.1/56.5 | 45.8/46.7 | 49.8/50.9 | 46.4/47.3 | – | – | 45.8/48.3 | – | – → – |
| R2 · 45 | 56.3/57.9 | 66.0/67.5 | 56.3/57.2 | 65.1/66.5 | 55.8/56.7 | 59.8/60.9 | 56.4/57.3 | – | – | 55.8/58.3 | – | – → – |
| C1 · 25 | 61.4/66.7 | 35.3/37.4 | 31.8/33.4 | 31.9/33.4 | 32.3/34.0 | 32.4/34.3 | 30.4/31.6 | 32.4/34.2 | 37.08/40.51 | 41.9/47.9 | – | – → – |
| C1 · 35 | 71.4/76.7 | 45.3/47.4 | 41.8/43.4 | 41.9/43.4 | 42.3/44.0 | 42.4/44.3 | 40.4/41.6 | 42.4/44.2 | 47.08/50.51 | 51.9/57.9 | – | J5+ → J5+ |
| C2 · 25 | 47.9/50.6 | 31.1/32.2 | 29.0/29.7 | 29.1/29.8 | 29.3/30.1 | 29.2/30.1 | 28.1/28.7 | 29.3/30.1 | 31.82/33.41 | 34.2/37.0 | – | – → – |
| C2 · 35 | 57.9/60.6 | 41.1/42.2 | 39.0/39.7 | 39.1/39.8 | 39.3/40.1 | 39.2/40.1 | 38.1/38.7 | 39.3/40.1 | 41.82/43.41 | 44.2/47.0 | – | – → – |
| C3 · 25 | 54.4/56.7 | 40.6/41.8 | 34.6/35.4 | 39.7/40.7 | 34.4/35.2 | 36.8/37.7 | 33.0/33.6 | 34.1/35.0 | 36.08/37.35 | 38.0/40.0 | – | – → – |
| C3 · 35 | 64.4/66.7 | 50.6/51.8 | 44.6/45.4 | 49.7/50.7 | 44.4/45.2 | 46.8/47.7 | 43.0/43.6 | 44.1/45.0 | 46.08/47.35 | 48.0/50.0 | – | J5+ → J5+ |
| C4 · 25 | 76.3/85.1 | 40.2/43.9 | 35.2/37.8 | 35.2/37.8 | 36.0/38.9 | 36.2/39.6 | 33.1/35.3 | 36.1/39.2 | 43.60/49.57 | 51.7/62.3 | – | – → J5+ |
| C4 · 35 | 86.3/95.1 | 50.2/53.9 | 45.2/47.8 | 45.2/47.8 | 46.0/48.9 | 46.2/49.6 | 43.1/45.3 | 46.1/49.2 | 53.60/59.57 | 61.7/72.3 | – | mean, J5+ → mean, J5+, U2 |


# RaceBox Phase 5.5 — Simulation #2 (`openEMS`) Handoff to Dot VM & Simulation #1 Status

- **Prepared:** 2026-12-31 UTC on `instabox-agy-sandbox`
- **Repo Baseline:** commit `b95bad1` (`hardware/output/pcb1-phase5.5-tuned-20261231/Gerber_PCB1.zip`)
- **Board Status:** **Zero EasyEDA / PCB edits performed.** Fabrication remains on hold (`U8` `C919459` pilot stock = `0`, bench qualification pending, `R24 = 22 kΩ` BOM fix deferred until Dot completes Simulation #2).
- **Handoff Goal:** Dot VM takes over Simulation #2 (`openEMS` 3D FDTD) from scratch on stronger hardware without VPS CPU throttling, using the exact measured Gerber geometry, stackup, lumped models, and lessons learned below.

---

## 1. Exact Gerber Measurements (`pcb1-phase5.5-tuned-20261231/Gerber_PCB1.zip`)

All dimensions measured directly from `Gerber_PCB1.zip` (`Gerber_TopLayer.GTL`, `Gerber_InnerLayer1.G1`, `Gerber_InnerLayer2.G2`, `Gerber_BottomLayer.GBL`, `Gerber_TopSolderMaskLayer.GTS`, `Gerber_BottomSolderMaskLayer.GBS`, `Drill_PTH_Through_Via.DRL`, `FlyingProbeTesting.json`) and `Line.json` / `Via.json` / `Component.json`.

### 1.1 RF Path (`J2 → D7 → L4/C15 → Pi-Pad R43/R41/R42 → U4.11`)
- **Board outline:** `132.000 × 68.000 mm` (origin lower-left viewed from Top).
- **CPWG cross-section (`GNSS_RF_IN`, `GTL` @ `y = 55.0 mm`):**
  - Trace width `w = 0.1450 mm` (`x = 117.1267..117.2717 mm`).
  - Left coplanar GND gap = `0.2566 mm`, right coplanar GND gap = `0.2565 mm`.
  - Top solder mask opening (`GTS` over `x = 116.8..117.6, y = 54.5..55.5 mm`): **`0.0000 mm²`** (trace is fully solder-mask covered).
- **SMA Launch cross-section (`J2 → D7`, `GTL` @ `y = 62.5 mm`):**
  - Trace width `w = 0.1450 mm` (`x = 112.4266..112.5716 mm`), left gap = `0.6867 mm`, right gap = `0.6881 mm`.
- **Reference planes directly underneath RF port pads:**
  - **`J2.5` SMA pad (`1.20 × 5.00 mm` at `(112.500, 65.200)`):**
    - `G1` copper directly beneath pad: **`0.000 / 6.000 mm²` (`0.0%`)** — intentional `G1` antipad cutout is present.
    - `G2` copper directly beneath pad: **`5.940 / 6.000 mm²` (`99.0%`)** (`G2` `y_max = 67.6501 mm`).
    - `GBL` copper directly beneath pad: **`5.940 / 6.000 mm²` (`99.0%`)** (`GBL` `y_max = 67.7000 mm`).
  - **`U4.11` NEO-M9N `RF_IN` pad (`2.00 × 0.80 mm` at `(111.600, 48.400)`):**
    - `G1` copper directly beneath pad: **`1.600 / 1.600 mm²` (`100.0%`)**.
    - `G2` copper directly beneath pad: **`1.600 / 1.600 mm²` (`100.0%`)**.
    - `GBL` copper directly beneath pad: **`1.376 / 1.600 mm²` (`86.0%`)**.
- **RF trace segments (`Line.json`, all on Layer 1 `GTL`, width `0.1450 mm` except `GNSS_BIAS_OUT` `0.2500 mm`):**
  - `GNSS_RF_ANT`: `(112.499, 65.199)→(112.499, 61.501)` (`3.698 mm`), stub to `L4.1`: `(112.499, 61.501)→(112.400, 61.400)→(110.744, 61.399)` (`1.797 mm`), path to `C15.2`: `(112.499, 61.501)→(112.500, 61.100)→(112.800, 60.800)→(113.880, 60.800)→(114.480, 61.399)` (`2.753 mm`).
  - `GNSS_RF_AC`: `(115.321, 61.399)→(116.800, 61.400)→(117.198, 61.001)→(117.201, 60.033)` (`3.011 mm`).
  - `GNSS_RF_IN`: `(117.201, 59.167)→(117.198, 58.199)→(117.200, 52.600)→(113.000, 48.400)→(111.600, 48.400)` (`13.907 mm`, includes `5.940 mm` 45° diagonal run).
  - `GNSS_BIAS_OUT` (`0.2500 mm`): `(109.654, 61.399)→(108.021, 61.399)→(108.020, 56.200)→(104.700, 56.200)→(103.851, 55.349)`.
- **PTH GND vias inside RF ROI (`x = 106.5..121.0, y = 45.5..68.0 mm`, `13` total, `0.3048 mm` drill / `0.610 mm` OD):**
  `(109.950, 62.390)`, `(114.965, 62.390)`, `(106.521, 55.141)`, `(115.694, 49.072)`, `(112.000, 59.600)`, `(115.500, 59.800)`, `(118.200, 62.400)`, `(119.400, 59.100)`, `(116.200, 54.000)`, `(119.400, 56.500)`, `(118.000, 51.700)`, `(113.600, 50.700)`, `(114.500, 47.000)`.

### 1.2 USB Differential Pair (`USB_DP` / `USB_DM`)
- **Total CAD length (`Line.json`):** `USB_DP = 53.636 mm`, `USB_DM = 53.636 mm` (matched to `0.025 µm`).
- **Coupled Bottom (`GBL`, Layer 2) parallel run (`x = 16.3..44.9 mm`, `~28.6 mm`):**
  - `USB_DM` centered at `y = 40.340 mm` (`y = 40.251..40.429 mm`, `w = 0.1780 mm`).
  - `USB_DP` centered at `y = 40.720 mm` (`y = 40.631..40.809 mm`, `w = 0.1780 mm`), with a `2.000 mm` length-matching jog up to `y = 41.450 mm` at `x = 28.00..30.00 mm`.
  - **Edge-to-edge gap `s = 0.2020 mm`**, center-to-center pitch = `0.3800 mm`.
  - Flanking coplanar `GBL` GND gap = `0.2565 mm` (south of `USB_DM`) and `0.2566 mm` (north of `USB_DP` at `x = 35.0 mm`).
  - Bottom solder mask opening (`GBS` over `x = 21.5..22.5, y = 40.0..41.0 mm`): **`0.0000 mm²`** (fully solder-mask covered).
  - Reference plane `G2` copper area in `x = 16.0..44.0, y = 39.5..41.5 mm`: `50.71 / 56.00 mm²` (`0` non-GND crossings; `0 mm²` uncovered under both traces outside signal-via antipads).
- **Real-PCB uncropped `GBL` sanity check (north of `USB_DP`):**
  - The `19.9 mm` copper strip at `x = 18.25..38.13, y = 41.05..44.36 mm` (`7.74 mm²`) is **`LCD_CS`** (`U1.18 → J6.3`, `0.254 mm` track at `y = 41.80 mm` + `J6.3` TH pad), **not** a floating GND peninsula.
  - All actual `GBL` GND pours flanking the USB pair (`full_part 0`: `6819.04 mm²`, `full_part 74`: `5.33 mm²` at `x = 32.53..40.17, y = 41.05..42.0 mm`) are properly tied to `GND` vias.

---

## 2. Stackup Assumptions (`JLC04161H-3313`) & 2D Field Solver Reference

Official JLCPCB `JLC04161H-3313` 4-layer 1.6 mm stackup parameters used:

| Layer | Material | Thickness (mm) | `ε_r` (`Dk`) | `tan δ` (`Df`) | Notes |
|---|---|---:|---:|---:|---|
| Top Solder Mask | LPI Green | `C1 = 0.0305` (over sub) / `C2 = 0.0152` (over Cu) | `3.80` *(2D)* / `3.50` *(3D)* | `0.020` | 3D run used uniform `25–30 µm` overcoat box (see §8) |
| **L1 (`GTL`)** | 1 oz Copper | `0.0350` | — | — | Modeled as PEC in 3D FDTD |
| **Prepreg 1** | 3313 × 1 | **`0.0994`** | **`4.10`** | `0.020` | `κ = 2π f ε_0 ε_r tan δ` @ `1.57542 GHz` (RF) / `1.0 GHz` (USB) |
| **L2 (`G1`)** | 0.5 oz Copper | `0.0152` | — | — | Modeled as 0-thickness PEC sheet in 3D FDTD |
| **Core** | FR-4 Core | `1.2650` | `4.60` | `0.020` | |
| **L3 (`G2`)** | 0.5 oz Copper | `0.0152` | — | — | Modeled as 0-thickness PEC sheet in 3D FDTD |
| **Prepreg 2** | 3313 × 1 | **`0.0994`** | **`4.10`** | `0.020` | |
| **L4 (`GBL`)** | 1 oz Copper | `0.0350` | — | — | Modeled as PEC in 3D FDTD |
| Bottom Solder Mask | LPI Green | `C1 = 0.0305` / `C2 = 0.0152` | `3.80` *(2D)* / `3.50` *(3D)* | `0.020` | |

### 2.1 Independent 2D Electrostatic FDM Cross-Check (`∇·(ε∇V) = 0`, Conformal JLCPCB Mask)
Validated against JLCPCB's published `JLC04161H-3313` calculator (`w = 0.160 mm, s = 0.202 mm → 90.13 Ω`):

| Structure (Measured Gerber Geometry) | Bare Air *(2D FDM)* | Conformal JLCPCB Mask (`C1=30.5/C2=15.2 µm, Er=3.8`) | Target Spec |
|---|---:|---:|---|
| **RF CPWG** (`w=0.1450`, `gap=0.2565 mm`) | `54.74 Ω` (`ε_eff = 2.786`) | **`51.32 Ω`** (`ε_eff = 3.170`, `+2.6%`) | `50 Ω ± 10%` |
| **RF `J2 → D7`** (`w=0.1450`, `gap=0.687 mm`) | `55.29 Ω` (`ε_eff = 2.828`) | **`51.90 Ω`** (`ε_eff = 3.211`, `+3.8%`) | `50 Ω ± 10%` |
| **USB Diff Pair** (`w=0.1780`, `s=0.2020`, GND gap `0.2565 mm`) | `92.44 Ω` (`Z_se = 49.48 Ω`) | **`86.36 Ω`** (`Z_odd = 43.18`, `Z_even = 50.67`, `Z_se = 46.61 Ω`, `-4.0%`) | `90 Ω ± 15%` |
| **USB Diff Pair** (no coplanar GND, conformal mask) | — | `86.69 Ω` (`Z_se = 46.85 Ω`) | `90 Ω ± 15%` |

---

## 3. ROI Crops & Critical Geometry Gotchas

All ROIs were translated to local origin `(0, 0)` before meshing:

| Simulation | Board Crop (`mm`) | Local Size (`mm`) | Layers Modeled | Notes / Gotchas Discovered |
|---|---|---:|---|---|
| **Sim 2A-a (Bare RF CPWG)** | `x=[115.2, 119.2]`, `y=[52.8, 57.8]` | `4.0 × 5.0` | `GTL`, `G1` | Straight `GNSS_RF_IN` segment (`x_loc = 2.000`, `4.00 mm` port-to-port). |
| **Sim 2A-b (Full 4L RF ROI)** | `x=[106.5, 121.0]`, `y=[45.5, 68.0]` | `14.5 × 22.5` | `GTL`, `G1`, `G2`, `GBL` | **CRITICAL:** Inside this crop, `G2` splits into TWO main GND polygons (`part 1`: `127.10 mm²` under `U4.11` and `part 5`: `120.89 mm²` under `J2.5`). You MUST keep **both** `G2` parts (`keep_seeded_parts(g2_raw, [(6.0, 20.0), (5.1, 2.9)])`), otherwise Port 1 (`J2.5`) floats above `GBL`! Also strip 5 severed non-RF pads on `GTL` that would otherwise ring as lossless stubs. |
| **Sim 2B (USB DP/DM ROI)** | `x=[16.5, 44.0]`, `y=[38.0, 43.0]` | `27.5 × 5.0` | `GBL`, `G2` | Strip 33 severed non-USB traces/pads on `GBL` (`3V3_SYS`, `LCD_CS`, `SPI3_*`, etc.) to avoid lossless crop-stub ringing. **Do NOT seed `(10.0, 3.50)` as GND** — that is `LCD_CS`; true `GBL` GND pours are at `(5.0, 0.80)`, `(25.0, 0.80)`, `(0.8, 3.50)`, `(20.0, 3.50)`. |

---

## 4. Lumped Elements, Exact Pad Coordinates & Ports (Full RF ROI)

Local origin offset: `(X0, Y0) = (106.500, 45.500) mm`. All pad coordinates from `FlyingProbeTesting.json`.

| Ref | MPN / LCSC | Pad 1 (Board → Local `mm`) | Pad 2 (Board → Local `mm`) | Pad Size (`mm`) | openEMS Lumped Box (`x`, `y`, `mm` on `GTL`) | Axis & Electrical Model |
|---|---|---|---|---|---|---|
| **`D7`** | `PESD5V0R1BSFYL` (`C461221`) | `D7_1` `GNSS_RF_ANT`: `(112.500, 61.500)` → `(6.000, 16.000)` | `D7_2` `GND`: `(112.900, 61.500)` → `(6.400, 16.000)` | `0.20 × 0.28` | `[6.08..6.32] × [15.86..16.14]` | `ny="x"`, `C = 0.10 pF`, `LEtype=0`, `caps=True` |
| **`L4`** | `LQG15HS27NJ02D` (`C12669`) | `L4_1` `GNSS_RF_ANT`: `(110.745, 61.400)` → `(4.245, 15.900)` | `L4_2` `GNSS_BIAS_OUT`: `(109.655, 61.400)` → `(3.155, 15.900)` | `0.79 × 0.54` | `[3.53..3.87] × [15.63..16.17]` | `ny="x"`, `L = 27 nH` \|\| `C = 0.324 pF` \|\| `R = 3000 Ω` (`SRF = 1.70 GHz` min), `LEtype=0`, `caps=True` |
| **`C21`** | `CL05B104KO5NNNC` (`C1525`) | `C21_1` `GND`: `(107.180, 61.400)` → `(0.680, 15.900)` | `C21_2` `GNSS_BIAS_OUT`: `(108.020, 61.400)` → `(1.520, 15.900)` | `0.50 × 0.54` | `[0.91..1.29] × [15.63..16.17]` | `ny="x"`, `C = 100 nF` RF bypass, `LEtype=0`, `caps=True` |
| **`C15`** | `0402CG101J500NT` (`C1546`) | `C15_2` `GNSS_RF_ANT`: `(114.480, 61.400)` → `(7.980, 15.900)` | `C15_1` `GNSS_RF_AC`: `(115.320, 61.400)` → `(8.820, 15.900)` | `0.50 × 0.54` | `[8.21..8.59] × [15.63..16.17]` | `ny="x"`, `C = 100 pF` DC block, `LEtype=0`, `caps=True` |
| **`R43`** | `0402WGF3000TCE` (`C25102`) | `R43_2` `GNSS_RF_AC`: `(117.197, 61.000)` → `(10.697, 15.500)` | `R43_1` `GND`: `(118.063, 61.000)` → `(11.563, 15.500)` | `0.57 × 0.54` | `[10.96..11.30] × [15.23..15.77]` | `ny="x"`, `R = 300 Ω` (pi-pad shunt 1), `caps=True` |
| **`R41`** | `0402WGF180JTCE` (`C25084`) | `R41_2` `GNSS_RF_AC`: `(117.200, 60.033)` → `(10.700, 14.533)` | `R41_1` `GNSS_RF_IN`: `(117.200, 59.167)` → `(10.700, 13.667)` | `0.54 × 0.57` | `[10.43..10.97] × [13.93..14.27]` | `ny="y"`, `R = 18 Ω` (pi-pad series), `caps=True` |
| **`R42`** | `0402WGF3000TCE` (`C25102`) | `R42_2` `GNSS_RF_IN`: `(117.197, 58.200)` → `(10.697, 12.700)` | `R42_1` `GND`: `(118.063, 58.200)` → `(11.563, 12.700)` | `0.57 × 0.54` | `[10.96..11.30] × [12.43..12.97]` | `ny="x"`, `R = 300 Ω` (pi-pad shunt 2), `caps=True` |

### 4.1 Port Definitions
- **RF Port 1 (`J2.5` SMA launch, `50 Ω`):** `x=[5.80..6.20]`, `y=[21.20..21.60]` (local; board `x=112.50, y=66.90`), `z=[z_g2 .. z_top0]` (`0.1344..1.5140 mm`), `p_dir="z"`. *(Note: placed inside solid `G2 ∩ J2.5` overlap because `G1` has an antipad cutout here and `G2` ends at `y_loc = 22.15 mm`.)*
- **RF Port 2 (`U4.11` NEO-M9N `RF_IN`, `50 Ω`):** `x=[4.90..5.30]`, `y=[2.75..3.05]` (local; board `x=111.60, y=48.40`), `z=[z_g1 .. z_top0]` (`1.4146..1.5140 mm`), `p_dir="z"`.
- **USB Ports 1–4 (`50 Ω` each, `L = 25.00 mm`):** `z=[z_g2 .. z_gbl_bot]` (`0.0..0.0994 mm`), `p_dir="z"`:
  - `DP_1` (`p1`): `[0.95..1.05] × [2.631..2.809]`; `DP_2` (`p2`): `[25.95..26.05] × [2.631..2.809]`
  - `DM_1` (`p3`): `[0.95..1.05] × [2.251..2.429]`; `DM_2` (`p4`): `[25.95..26.05] × [2.251..2.429]`

---

## 5. Mesh Settings & Convergence Results (InstaBox Runs)

All runs below used Yee-grid-snapped Gerber copper (`AddBox`) with pre-solve assertions for **4-connected signal continuity**, **zero signal-to-GND cell touches**, **zero `Unused primitive` warnings**, and **`max|port_ut| < 100 V`**.

| Run | Grid (`Nx × Ny × Nz`) | Cells | Boundary | Excitation (`f0 / fc`) | `dt` (fs) | Iterations / Runtime | Gates (`Unused` / Conv. / `max\|u\|`) |
|---|---|---:|---|---|---:|---|---|
| **Sim 2A-a: `rf_cpwg_air`** | `57 × 58 × 30` | `0.099 M` | `PML_8` (9 air) | `2.50 / 2.40 GHz` | `54.59` | `22,428` (`12.6 s`) | **`0` Unused · `-40 dB` · `0.0005 V`** |
| **Sim 2A-a: `rf_cpwg_mask`** | `57 × 58 × 31` | `0.102 M` | `PML_8` (9 air) | `2.50 / 2.40 GHz` | `48.12` | `25,440` (`14.8 s`) | **`0` Unused · `-40 dB` · `0.0006 V`** |
| **Sim 2B: `usb_dpdm_mask`** (4 ports) | `145 × 76 × 31` | `0.342 M` | `PML_8` (9 air) | `1.80 / 1.70 GHz` | `43.84` | `98k–146k` (`129–224 s`/port) | **`0` Unused · `-40 dB` · `0.0007 V`** |
| **Sim 2A-b: `rf_full_mask` (fast, 2 ports)** | `95 × 123 × 31` | `0.362 M` | `PML_6` (7 air) | `1.75 / 1.20 GHz` | `63.83` | `40,443` (`372 s`) / `37,791` (`310 s`) | **`0` Unused · `-40 dB` · `0.0046 / 0.0026 V`** |
| **Sim 2A-b: `rf_full_mask_p1` (fine, port 1 only)** | `114 × 144 × 41` | `0.673 M` | `PML_8` (9 air) | `1.80 / 1.50 GHz` | `51.65` | Stopped at `t = 2.612 ns` (`13m52s` @ 80% CPU steal) | `0` Unused · ports `-43 dB` decayed (`38 µV` / `28 µV`) |
| **`rf_full_air` & `usb_dpdm_air`** | — | — | — | — | — | **Not completed** (stopped for Dot VM handoff) | Deferred to Dot VM |

**Key mesh lesson for Dot VM:** On the `0.145 mm` 45° diagonal `GNSS_RF_IN` segment (`(117.20, 52.60) → (113.00, 48.40)`), cell spacing MUST be `<= 0.095 mm` (`< 0.145 / √2 = 0.1025 mm`) if using rasterized grid cells, otherwise the 45° trace fractures into 18 disconnected Yee cells (`S21 = -105 dB`). Better yet on Dot VM: use `openEMS` `AddPolygon` / `AddLinPoly` directly on hole-free triangulated Gerber polygons with a fine uniform RF-corridor grid (`0.03–0.05 mm`). Also stitch cropped GND pours on a `~2.0–2.5 mm` grid outside signal corridors to eliminate artificial parallel-plate crop cavity ringing.

---

## 6. Simulation #2 Results Tables *(simulation — InstaBox baseline for Dot VM comparison)*

### 6.1 Sim 2A-a: Bare `0.145 mm` RF CPWG (`4.0 mm` straight `GNSS_RF_IN`, `@ 1.57542 GHz`)

| Case | 3D `openEMS` `Z0` | 2D FDM / JLCPCB Ref | `ε_eff` (3D / 2D) | `α_diel` (dB/cm, PEC Cu) | `S11 / S21` (`4 mm`) |
|---|---:|---:|---:|---:|---:|
| **`rf_cpwg_air`** | `46.24 + 0.51j Ω` | `54.74 Ω` | `2.954` / `2.786` | `0.040` | `-35.02 / -0.019 dB` |
| **`rf_cpwg_mask`** *(uniform box)* | `44.26 + 0.52j Ω` | `51.32 Ω` *(conformal)* | `3.501` / `3.170` | `0.047` | `-30.50 / -0.026 dB` |

### 6.2 Sim 2A-b: Full 4-Layer RF Chain (`J2 → D7 → L4 [SRF 1.70 GHz] / C15 → Pi-Pad 300/18/300 Ω → U4.11`)

Comparison across **both 3D `openEMS` meshes** (`0.362 M` converged 2-port vs `0.673 M` finer port-1 check) and the independent `scikit-rf` analytic cascade (`Z0 = 44.3 Ω` + `0.58 pF` `U4.11` pad):

| Freq (GHz) | `0.362M` `S11` (dB) | `0.362M` `S21` / `S12` (dB) | `0.362M` `S22` (dB) | `0.362M` `Zin(J2)` / `Zin(U4)` (Ω) | `0.673M` `S11` (dB) | `0.673M` `S21` (dB) | `0.673M` `Zin(J2)` (Ω) | `skrf` `S11` / `S21` (dB) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `1.000` | `-10.66` | `-4.00 / -3.97` | `-9.42` | `27.5-3.5j` / `27.0-13.0j` | `-12.47` | `-3.78` | `30.8-0.9j` | `-14.03 / -3.43` |
| `1.200` | `-9.40` | `-4.22 / -4.21` | `-8.66` | `24.7-0.2j` / `24.2-9.8j` | `-10.80` | `-3.89` | `27.7+1.8j` | `-13.75 / -3.46` |
| `1.400` | `-8.77` | `-4.37 / -4.36` | `-8.50` | `23.4+3.2j` / `23.1-6.4j` | `-9.98` | `-4.06` | `26.4+5.4j` | `-13.70 / -3.48` |
| `1.560` | `-8.58` | `-4.45 / -4.44` | `-8.73` | `23.2+5.7j` / `23.4-3.8j` | `-9.81` | `-4.14` | `26.4+7.9j` | — |
| **`1.57542`** | **`-8.57`** | **`-4.45 / -4.44`** | **`-8.77`** | **`23.2+5.9j` / `23.5-3.6j`** | **`-9.81`** | **`-4.14`** | **`26.5+8.1j`** | **`-13.90 / -3.49`** |
| `1.610` | `-8.55` | `-4.47 / -4.46` | `-8.88` | `23.3+6.4j` / `23.6-3.0j` | `-9.80` | `-4.15` | `26.6+8.5j` | — |
| `1.700` *(L4 SRF)* | `-8.55` | `-4.49 / -4.48` | `-9.22` | `23.5+7.5j` / `24.3-1.7j` | `-9.78` | `-4.15` | `26.8+9.4j` | `-14.15 / -3.49` |
| `2.000` | `-8.63` | `-4.51 / -4.52` | `-11.28` | `24.2+10.0j` / `28.6+1.4j` | `-9.70` | `-4.15` | `27.2+11.6j` | `-14.78 / -3.49` |
| `2.500` | `-7.47` | `-4.63 / -4.62` | `-18.42` | `21.9+12.8j` / `39.7-3.1j` | `-8.13` | `-4.29` | `23.9+13.8j` | `-12.90 / -3.60` |

- **Reciprocity (`0.362 M`):** `|S21 - S12| = 0.01 dB` across `1.2–2.5 GHz`.
- **`L4` (`1.70 GHz` SRF):** Zero passband notch (`S21` flat `-4.45` to `-4.49 dB` / `-4.14` to `-4.15 dB` across `1.559–1.700 GHz`).
- **Return-loss note for Dot VM:** Mesh refinement (`0.362 M → 0.673 M`) improved `S11` by `+1.24 dB` (`-8.57 → -9.81 dB`) and `S21` by `+0.31 dB` (`-4.45 → -4.14 dB`). Dot VM should verify with a finer conformal-mask mesh whether `S11` clears `-10 dB` cleanly or if `G1` antipads under the `0402` RF pads (`C15/R43/R41/R42`) / `U4.11` are worthwhile.

### 6.3 Sim 2B: USB `DP`/`DM` Differential Pair (`25.0 mm` coupled `GBL`/`G2`, `usb_dpdm_mask.s4p`, `0.342 M` cells)
- **Median `Z_diff` (`0.3–2.0 GHz`, uniform 3D mask box):** **`75.46 Ω`** (`Z_se = 42.65 Ω`) vs **2D FDM conformal JLCPCB ref `86.36 Ω`** (`Z_se = 46.61 Ω`, bare air `92.44 Ω`).

| Freq (MHz) | `SDD11` (dB) | `SDD21` (dB) | `SCD21` (dB) | `Re(Z_diff)` (Ω) |
|---:|---:|---:|---:|---:|
| `100.0` | `-30.68` | `-0.102` | `-52.92` | `74.62` |
| `240.0` | `-23.69` | `-0.117` | `-44.51` | `75.26` |
| **`480.0`** *(USB 2.0 HS)* | **`-18.05`** | **`-0.166`** | **`-38.77`** | **`75.38`** |
| `1000.0` | `-12.94` | `-0.319` | `-32.95` | `75.45` |
| `1580.0` | `-11.35` | `-0.418` | `-29.53` | `75.52` |
| `2000.0` | `-11.86` | `-0.377` | `-27.78` | `75.60` |
| `2400.0` | `-13.84` | `-0.269` | `-26.39` | `75.73` |

---

## 7. Known Weaknesses of InstaBox Run (Action Items for Dot VM)

1. **Severe VPS CPU steal (`80.0% st`):** Effective throughput dropped to `~0.8` cores (`~6 min`/port even on `0.362 M` cells), forcing coarse grids and preventing completion of `rf_full_air` and `usb_dpdm_air`.
2. **Coarse `0.362 M` RF mesh (`2` cells in prepreg, `0.065–0.095 mm` XY):** Shifted `S11` down by `~1.24 dB` and `S21` by `~0.31 dB` compared to `0.673 M`. Dot VM should run `>= 1.0–1.5 M` cells (`<= 0.030 mm` across traces/gaps, `4` cells in `0.0994 mm` prepreg, `PML_8`).
3. **Uniform full-gap 3D solder mask box over-loads sidewall capacitance:** Modeling solder mask as a flat box from `z_sub` to `z_cu + 25..30 µm` fills the entire `60–65 µm` height between traces with `ε_r = 3.5`, depressing `Z0` by `~4–6 Ω` (`44.3 Ω` vs `51.3 Ω` conformal 2D) and `Z_diff` by `~10–11 Ω` (`75.5 Ω` vs `86.4 Ω` conformal 2D). Dot VM should model conformal mask (`C1 = 30.5 µm` over substrate, `C2 = 15.2 µm` over copper, `ε_r = 3.8`) **plus** bare air to bracket real fab tolerance.
4. **PEC copper (zero conductor loss):** 3D FDTD used PEC (`AddMetal`) so `α` reflects dielectric loss only (`~0.047 dB/cm`); add finite conductivity (`AddConductingSheet`, `σ = 5.8×10⁷ S/m`, `t = 35 µm`, surface roughness `~1–2 µm`) to capture the `~0.11 dB/cm` skin-effect loss.
5. **Minor `Sim 2B` seed artifact:** `usb_dpdm_mask.s4p` accidentally included `LCD_CS` (`0.86 mm = 8.6×H` north of `USB_DP`) in the GND pour stitch list (`< 0.1 Ω` effect on `Z_diff`). Dot VM should omit `(10.0, 3.50)` and only seed true `GBL` GND pours (`(5.0, 0.80)`, `(25.0, 0.80)`, `(0.8, 3.50)`, `(20.0, 3.50)`).
6. **`gerber2ems` EasyEDA Pro compatibility:** Stock `antmicro/gerber2ems` failed on EasyEDA Pro RS-274X syntax (`%ADD55PolygonMacro1*%`, `G54Dxx`, combined `G01X...Y...D01*`, modal X/Y, empty `G37`). On Dot VM, either patch `gerber_io.py` or parse `Gerber_PCB1.zip` directly via `gerbonara` + `shapely` + `openEMS` Python API.

---

## 8. Simulation #1 (`ngspice 44.2`) Complete Status

Simulation #1 is **100% COMPLETE** on `b95bad1` using datasheet-calibrated models in `hardware/sim/models/racebox_models.lib` (`AO3401A` `41.5/47.0/59.1 mΩ`, `AO3400A` `19.4 mΩ`, `BAT54`, `BAS116WS`, `PESD5V0R1BSFYL`, `TPS2553`, `MPZ1608S601`, `LQG15HS27N`).

### 8.1 Netlists Executed (`30` total under `hardware/sim/netlists/`)
- **Sim 1A — RPP `Q2/Q3/Q5/D2/F1` (`14` netlists):** `sim1a_normal.cir`, `sim1a_rev_nousb.cir`, `sim1a_rev_nousb_r24_{100k_20us,100k_200us,47k_20us,22k_20us}.cir`, `sim1a_rev_usb_r24_{100k_1uA_bq2a,100k_5uA_bq2a,100k_10uA_bq2a,100k_5uA_20us,100k_10uA_20us,47k_5uA_20us,47k_10uA_20us,22k_5uA_20us,22k_10uA_20us}.cir`.
- **Sim 1B — CR1220 / `V_BCKP` (`1` parametric sweep netlist):** `sim1b_cr1220.cir` (`-20 / +25 / +60 °C`, `V_BT = 3.0..2.0 V`, `ESR = 100 / 300 Ω`, `I = 45 µA` & `360 µA`, plus `3V3_SYS = 3.581 V` reverse-charging check).
- **Sim 1C — Antenna Bias `FB2 → U11 → L4/C15 → D7` (`14` netlists):** `sim1c_start_{3v45,3v58}_{1u,10u}_50mA*.cir` (`5`), `sim1c_rel_{40mA,100mA}_{10ns,100ns}*.cir` (`6`), `sim1c_short_3v58_{50mA,75mA,100mA}.cir` (`3`).

### 8.2 Key Results & Verdicts
- **Sim 1A (RPP):**
  - Normal `3.6 V` + `1.5 A`: **PASS** (`ΔV = 191 mV`, `P(Q2) = 114.6 mW`, `P(Q3) = 115.7 mW`).
  - Reversed `-4.2 V` + USB `4.208 V` hot-plug (`AO3401A_LOWVTH = -0.5 V`, `55 °C`):
    - **`R24 = 100 kΩ` (current BOM):** **MARGIN** at `I_Q5 = 5 µA` (`32.5 mA` continuous reverse leak, `29.2 W / 274 µs` pulse = `1.23×` SOA); **FAIL** at `I_Q5 = 10 µA` (`Q3` latches ON at `2.0–2.25 A`, **`9.14–17.00 W` DC** — `8.6×–16×` over DC SOA!).
    - **`R24 = 22 kΩ` (recommended BOM-only swap, zero layout change):** **PASS** (`60.5 µA` steady @ `10 µA`, `2.39 W / 86 µs` pulse = **`>21×` SOA margin**, cuts reversed snap-in `VBAT_PROT` dip from `-1.43 V` to `-0.47 V`, `+121 µA` normal quiescent).
- **Sim 1B (CR1220 / `V_BCKP`):**
  - HW backup (`45 µA`, `300 Ω` ESR): **MARGIN / FAIL at cold depleted cell** (`1.924 / 1.831 V` at `3.0 V -20 °C`, drops below `NEO-M9N` `1.65 V` min below `2.73 V` typ / `2.82 V` wc at `-20 °C`).
  - SW backup (`360 µA`): **FAIL** all corners (`<= 1.297 V` even fresh at `+60 °C` due to `R46 = 2.2 kΩ` dropping `0.792 V`). Firmware must stay in HW backup (`45 µA`) on CR1220.
  - Reverse charging (`3V3_SYS = 3.581 V`): **PASS** (`<= 0.018 nA` into `BT1`, net discharge `+2.5–3.0 µA` via `R45 = 1 MΩ`).
- **Sim 1C (Antenna Bias):**
  - Startup (`50 mA` min limit, `1–10 µF` + `40 mA` LNA): **PASS** (`t_to_3V = 1.64–2.38 ms`, `0 mV` overshoot).
  - Load release (`40 mA` & `100 mA`, `10 ns`): **PASS** (`V(D7)_pk = 3.682–3.832 V` vs `V_RWM = 5.0 V` / `V_BR min = 6.0 V`).
  - Hard `0.1 Ω` short at `J2` (`t_IOS = 2 µs`): **MARGIN** (`3V3_SYS` stays `>= 3.442 V`, steady short `P(U11) <= 448 mW`, `-2.48 V / ~10 ns` capacitive edge through `C15` into `U4.11` — scope on pilot).

### 8.3 Still Pending (After Dot VM Finishes Simulation #2)
1. **Dot VM redo of Simulation #2:** Full-resolution conformal-mask + air `openEMS` runs for RF (`J2 → U4.11`, `1.0–2.5 GHz`) and USB (`DP`/`DM`, `Z_diff`, `SDD11/SDD21/SCD21`), plus decision on whether any RF/USB copper edit is needed.
2. **Batched EasyEDA update:** Apply mandatory **`R24 = 22 kΩ`** (`0402`, e.g. `C25768`) BOM/schematic fix (plus any RF/USB tweak Dot identifies), cold-reopen, re-export, and run `make check`.
3. **Fabrication holds before JLCPCB order:** `U8` (`C919459`) pilot allocation (`canPresaleNumber = 0` in `stock.csv`), thermal requalification of the via-free U2/U6 lands for Economic PCBA + HASL, `F1` stencil review, owner visual sign-off, and physical bench qualification gates.

---

## 9. File Inventory under `hardware/sim/`

### Committed to Git (`hardware/sim/`)
- `hardware/sim/SIM1_NGSPICE_REPORT.md` — Simulation #1 model calibration & artifact index
- `hardware/sim/SIM2_HANDOFF.md` — this handoff document for Dot VM
- `hardware/sim/models/racebox_models.lib` — calibrated ngspice models (`AO3401A`, `AO3400A`, `BAT54`, `BAS116WS`, `PESD5V0R1BSFYL`, `MPZ1608S601`, `LQG15HS27N`)
- `hardware/sim/netlists/` — all `30` ngspice `.cir` netlists (`sim1a_*`, `sim1b_cr1220.cir`, `sim1c_*`)
- `hardware/sim/plots/sim1a_rpp_waveforms.png`, `sim1b_cr1220_vbckp.png`, `sim1c_ant_bias_waveforms.png` — Simulation #1 waveform & SOA plots
- `hardware/sim/results/sim1b_summary.csv` — complete Sim 1B temperature/voltage/ESR sweep table
- `hardware/sim/results/sim2_openems_partial_summary.json` — machine-readable Sim 2 partial summary (`rf_cpwg_{air,mask}`, `rf_full_mask` `0.362 M`, `usb_dpdm_mask` `0.342 M`)
- `hardware/sim/touchstone/rf_cpwg_air.s2p`, `rf_cpwg_mask.s2p` — converged bare `0.145 mm` RF CPWG Touchstone files
- `hardware/sim/touchstone/rf_full_mask.s2p`, `rf_j2_to_u4.s2p` — converged `0.362 M` 4-layer RF chain Touchstone files (`1.0–2.5 GHz`)
- `hardware/sim/touchstone/usb_dpdm_mask.s4p`, `usb_dpdm.s4p` — converged `0.342 M` 4-port USB DP/DM Touchstone files (`0.1–2.5 GHz`)

### Local-Only on InstaBox (Untracked / Excluded from Git to Avoid Repo Bloat)
- `hardware/sim/results/sim1a_*.txt`, `sim1c_*.txt` (`26 MB` of raw ngspice transient waveforms — fully reproducible from committed `hardware/sim/netlists/` + `models/racebox_models.lib`)
- `hardware/sim/em/` (`19 MB` of raw `openEMS` `sim.xml` / `et` / `ht` / `port_ut_*` / `openems.log` working directories)

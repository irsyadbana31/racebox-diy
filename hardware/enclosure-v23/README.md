# RaceBox DIY — Phase 5.6 Faceted Enclosure v2.3 Slim (SolidCraft)

Parametric motorsport enclosure built with **SolidCraft 0.80.0** (`solidcraft-cli`) for the **RaceBox DIY Phase 5.6** PCB (read-only Gerber/CPL/contract reference from `/data/home/repos/racebox-diy`; **zero PCB edits, zero `git push`**).

> **Version isolation:** Original slab enclosure lives in `/data/home/cad/racebox-enclosure/`. All v2.3 slimmed parametric sources, STEP/STL exports, `J6=5.5` low-profile exports, GNSS patch/90° SMA/coax model, 3D PCB model, renders, scripts, and reports live in `/data/home/cad/racebox-enclosure-v2/`.

---

## 1. Slimming Pass Results & Honest Minimum-Thickness Assessment

### Z-Stack & Footprint Comparison (v1 vs v2 vs v2.2 vs v2.3 Slim)

Measured from `Z = 0.00 mm` (PCB bottom face).

| Metric | v1 slab (mm) | v2 no-patch (mm) | v2.2 current (mm) | v2.3 `J6=8.5` std (mm) | v2.3 `J6=5.5` low-prof (mm) | Delta v2.3 (`8.5` / `5.5`) vs v2 |
|---|---:|---:|---:|---:|---:|---:|
| **Main shell / pod total Z** | `54.54` | `45.69` | `45.69` | **`44.64`** | **`41.64`** | **`-1.05` / `-4.05 mm`** |
| **With rigid button caps** | `56.34` | `47.09` | `47.09` | **`45.84`** | **`42.84`** | **`-1.25` / `-4.25 mm`** |
| **CoG M8 mount total Z** *(v2/v2.2 monolithic bridge vs v2.3 bolt-on `M8Saddle`)* | `59.54` | `54.69` | `54.69` | **`50.64`** | **`47.64`** | **`-4.05` / `-7.05 mm`** |
| **Slim outer wings Z** | `54.54` | `29.69` | `29.69` | **`27.24`** | **`24.24`** | **`-2.45` / `-5.45 mm`** |
| **Tapered GNSS brow nose Z** *(underside ramped `+3.70 mm`)* | — | — | `29.69` | **`23.54`** | **`20.54`** | **`-6.15` / `-9.15 mm`** vs v2.2 |
| **Overall Y span (`Y_min..Y_max`)** | — | `74.2` | `112.6` | **`103.0`** | **`103.0`** | **`-9.6 mm`** vs v2.2 |
| **Overall X span (`X_min..X_max`)** | — | `143.6` | `143.6` | **`142.0`** | **`142.0`** | **`-1.6 mm`** |

### Where Every Millimeter Was Recovered (Z-Stack Breakdown)

| Layer / Feature | v2 / v2.2 (mm) | v2.3 Slim (mm) | Recovered | Notes / Limit |
|---|---:|---:|---:|---|
| `FRONT_WALL` | `2.00` | **`1.80`** | `-0.20` | Within `1.6–2.0 mm` structural target; `GEGAZ` deboss reduced `0.50 → 0.40 mm` (`1.40 mm` solid plastic remaining) |
| `DISPLAY_GAP` | `0.25` | **`0.20`** | `-0.05` | Minimum safe air gap above `MSP3520` RTP glass |
| `BTN_PROTRUDE` | `1.20` | **`1.00`** | `-0.20` | `+0.20 mm` top bevel (`21.64 mm` max Z @ `J6=8.5`) |
| `REAR_WING_DEPTH` | `7.00` | **`5.00`** | `-2.00` | Clears `BT1` (`-4.50`) by `0.50 mm`, `J2` 90° SMA nut (`-3.82`) by `1.18 mm`, `U1` (`-3.20`) by `1.80 mm` |
| `CELL_BAY_DEPTH` | `23.00` | **`22.40`** | `-0.60` | Clears `Ø21.2` 21700 cell bottom (`-22.10`) by `0.30 mm`; redundant `0.50 mm` door ribs removed |
| `REAR_WALL` | `2.00` | **`1.80`** | `-0.20` | `DOOR_RABBET_D = 1.00 mm`, inner plug `0.80 mm` (flush at `Z = -22.40 mm`) |
| `PATCH_WALL` (GNSS radome) | `1.40` | **`1.30`** | `-0.10` | Within `1.2–1.4 mm` plain-plastic radome spec, zero ribs |
| `WALL_T` / `ANT_WALL` | `2.20` / `2.00` | **`1.80` / `1.80`** | `-0.40` / `-0.20` | Tightens overall X span `-1.6 mm` |
| `BROW_EXT` (`+Y` nose) | `37.80` | **`29.00`** | `-8.80` (Y) | Enabled by 90° right-angle SMA plug (`16.0 mm` past `Y=68`) & tighter coax loop (`R_min = 10.50 mm`) |
| Ramped brow underside | `0.00` | **`+3.70`** (Z) | `-3.70` (nose) | Slopes upward from `Y=84.5` to `Y=98.8`, `≥2.19 mm` floor thickness inside cavity |
| `M8Saddle` vs monolithic bridge | `+9.00` | **`+6.00`** | `-3.00` | `1.00 mm` door gap + `5.00 mm` flat-printable arch; `RearShell` stays flat |
| Optional `J6_HEIGHT = 5.5 mm` | `8.50` | **`5.50`** | `-3.00` | Pre-exported `*_j6_5p5.step/.stl` verified zero-interference (53/53 bodies) |

**Honest minimum-thickness assessment:**
- The **internal `25 × 25 × 4.0 mm` GNSS patch (`7.5 mm` total height) does NOT block returning to v2 thickness at all** — v2.3 is actually **thinner than v2 on every single Z metric** (`-1.05 mm` pod, `-2.45 mm` wings, `-4.05 mm` CoG mount @ `J6=8.5`, and **`-4.05 mm` / `-5.45 mm` / `-7.05 mm` @ `J6=5.5`**).
- What genuinely sets the **physical thickness floor** is NOT the GNSS patch, it is:
  1. The **bottom `21700` cell stack** (`Ø21.2 mm` cell bottom at `Z = -22.10 mm` + `0.30 mm` clearance + `1.80 mm` rear wall = **`24.20 mm` below PCB bottom**), and
  2. The **top `MSP3520` display stack** (`1.60 mm` PCB + `J6_HEIGHT` + `2.54 mm` header plastic + `5.80 mm` module + `0.20 mm` gap + `1.80 mm` front bezel = **`20.44 mm` @ `J6=8.5` or `17.44 mm` @ `J6=5.5`**).
  Further thinning below `41.64 mm` (`J6=5.5`) would require switching from a `21700` to an `18650` / LiPo pouch cell or soldering/recess-mounting the display without `J6`.

---

## 2. All 5 Mandatory v2.2 Audit Fixes (Verified)

1. **LED baffles (opaque closed chambers + thin flat diffuser):**
   - `FrontShell` integrates **5 fully closed opaque chambers** (`5.2 × 4.2 mm` chimneys, `1.80 mm` inter-LED walls, `1.60 mm` left & right end walls, `1.20 mm` front/back walls) running from `Z = 2.95 mm` (`0.25 mm` clear above `SK6812mini-012` LED tops) all the way up to `Z_FRONT_OUTER - 0.80 mm`.
   - `LedDiffuser` is a **thin flat `0.80 mm` clear plate only** (`33.6 × 4.2 × 0.80 mm`) — **zero transparent baffle walls, zero grooves, zero divider fins**.
   - Verified: `5/5 OPEN` diagonal, `20/20 BLOCKED` off-diagonal, `20/20 SEALED` chamber walls, `9/9` flat diffuser thickness `0.800 mm`.
2. **M8 mount (bolt-on CoG `M8Saddle` + fixed optional `offset_boss`):**
   - **Primary (`rear_shell` + `m8_saddle`):** Flat-printable bolt-on `M8Saddle` puts the M8 stud at CoG **`(66.0, 32.0 mm)`**, bolted via 4× M3×10 socket screws into `RearShell` Tier 1 brass inserts at `(34.0, 4.5)`, `(98.0, 4.5)`, `(49.5, 50.0)`, `(88.5, 50.0)`. `Ø22.0 mm` boss gives **`3.38 mm` radial wall** past `13.2 mm AF` DIN 934 hex nut corners (`≥ 3.0 mm`). `1.00 mm` clear behind `BatteryDoor`. Both `RearShell` (`Z = -24.20`) and `M8Saddle` (arch face down at `Z = -30.20`) print **100% flat without excess supports**.
   - **Optional (`rear_shell_offset_boss`):** Fixed flush-nested `Ø22.0 mm` boss at **`(94.5, 55.5 mm)`** — `3.38 mm` wall past hex corners, **`2.10 mm` clear** of battery pod chamfer, **`3.40 mm` clear** of `M3_4_TR` counterbore, **`3.00 mm` clear** of `Br1220Door`, **`25.62 mm` clear** of `U1` keepout.
3. **Battery door (4× M3 screws into brass inserts, no plastic tabs):**
   - **4× M3 screws** (2 left at `X=26.5`, 2 right at `X=109.5`, `Y=21.8 / 35.8`) thread into `RearShell` heat-set brass inserts inside an **L-notched flush rabbet** that clears all 3× `BZ1` acoustic slots at `(109.6/112.0/114.4, 14.5)`.
   - Zero plastic tuck-in tabs, zero redundant internal cell ribs (`1.80 mm` uniform thickness).
4. **Internal GNSS patch + 90° SMA + compact coax:**
   - **90° right-angle SMA male plug** on `J2 (112.5, 65.2)` extends **`16.0 mm`** past PCB edge `Y = 68.0` (max `Y = 84.0 mm`), side-exit ferrule at `(109.25, 80.65, 0.80)`.
   - Compact **`79.48 mm` `RG174` (`Ø2.8 mm`) coax**, exact C1-tangent arcs, **`min R = 10.50 mm` (`≥ 10.0 mm`)**, captured by 2 molded U-clip saddles.
   - `25 × 25 × 4.0 mm` ceramic faces **`+Z` sky** directly beneath **`1.300 mm`** pure-plastic radome (`9/9` grid, zero ribs), **`10.96 mm` north of `MSP3520`**, **`32.53 mm` north of `21700` cell**, and **`10.50 mm` (`base`) / `12.00 mm` (`ceramic`) clear of `U1` keepout**.
5. **Button guide sleeves vs `MSP3520` TFT edge:**
   - `SW1–SW4` sleeves: **`Ø8.6 mm` OD**, **`Ø4.35 mm` bore ID**, **`Ø3.80 mm` rigid shaft** (**`0.275 mm` radial clearance**), **`8.0 mm` deep**.
   - Minimum edge clearance to `MSP3520` PCB (`X = 17.0 / 115.0 mm`): **`4.20 mm`** (including lower-left `SW2`).

---

## 3. GNSS Separation & Coax Summary

| Feature | Separation / Value |
|---|---:|
| `GNSS_Patch_Base` → `U1` keepout (`X=[10..58.5], Y>=62.2`) | **`10.50 mm`** |
| `GNSS_Patch_Base` → `U1` element (`X=[25.5..43.5], Y=[62.25..68.885]`) | **`25.50 mm`** |
| `GNSS_Patch_Ceramic` → `U1` keepout / element | **`12.00 mm` / `27.01 mm`** |
| `GNSS_Patch_Ceramic` → `MSP3520` (`+Y`) / `21700` cell (`+Y`) | **`10.96 mm` / `32.53 mm`** |
| `GNSS_Coax` outer → `U1` keepout | **`8.60 mm`** |
| `GNSS_SMA_Plug` (90°) → `U1` keepout | **`50.75 mm`** |
| `J2` 90° SMA extension past `Y = 68.0` | **`16.00 mm`** |
| Coax minimum bend radius / total length | **`10.50 mm` / `79.48 mm`** |
| Closest metal hardware (`M3_3_TL` foot) → `U1` keepout | **`2.88 mm`** |

---

## 4. Material Constraints & Flat Printability

| Part | Required Material | Prohibited | Print Orientation |
|---|---|---|---|
| **`front_shell`** (over GNSS & `U1`) | **Plain PLA / PETG / ASA** | **NO CF, metallic, glitter, or conductive filaments** | Bezel face down, plain non-CF |
| **`rear_shell`** (`saddle_mount` primary) | **Plain ASA / PETG** (non-CF near `U1`) | NO CF/metal near `X=[10..58.5], Y>=62.2` | Flat pod base down (no bridge supports!) |
| **`m8_saddle`** (CoG bolt-on mount) | **ASA / PETG / PA6-CF** (`100%` infill or `6` perimeters) | — | Flat arch face down (**zero supports!**) |
| **`button_caps`** (`SW1–SW4`) | **Rigid ASA / PETG / PA6-CF** (`100%` infill) | **NOT TPU** | Cap face down (`0.12–0.16 mm` layers) |
| **`led_diffuser`** | **Clear / Frosted PETG** or acrylic (`0.80 mm` flat) | — | Flat |
| **`battery_door` / `br1220_door`** | **ASA / PETG** | — | Flat exterior face down |
| **`thermal_bridge`** | **ASA / PETG** or optional `2.0 mm` aluminum | — | Side/spine flat |

---

## 5. Parametric Rebuild Commands

```bash
SC=/data/home/apps/solidcraft/solidcraft-cli-0.80.0-linux-x86_64/solidcraft-cli

# Pre-exported low-profile J6=5.5 mm parts are already in exports/step/*_j6_5p5.step & exports/stl/*_j6_5p5.stl
# Re-export any custom parameter directly:
$SC run --in sc/rear_shell.sc --param CELL_BAY_DEPTH=25.0 --param THERMAL_PAD_T=2.0 \
  --out exports/step/rear_shell_d25_tp2.step --out exports/stl/rear_shell_d25_tp2.stl --quality fine
$SC run --in sc/front_shell.sc --param PATCH_WALL=1.4 \
  --out exports/step/front_shell_pw1p4.step --out exports/stl/front_shell_pw1p4.stl --quality fine
```

---

## 6. Verification Summary

Executed via `python3 verify_enclosure.py` — full outputs: [`reports/verification_report.json`](reports/verification_report.json) and [`reports/verification_report.md`](reports/verification_report.md).

**Result: 78 / 78 PASS (`failed = 0`)** — including:
- `19 / 19` `.sc` eval exit `0`, zero failed features
- Exact bboxes (`max_diff <= 0.0002 mm`) & `closed = True` on all solids
- `inspect.interference`: `count = 0, unchecked = []` on all 5 assemblies + `assembly_with_pcb` at `J6_HEIGHT = 5.5` (`53/53` bodies!)
- All 5 mandatory audit checks PASS
- All `12 / 12` parametric rebuild proofs PASS (`J6_HEIGHT=5.5`, `CELL_BAY_DEPTH=25.0`, `WALL_T=2.2`, `THERMAL_PAD_T=2.0`, `PATCH_WALL=1.4`)
- All 15 renders + STEP/STL + `J6=5.5` exports present and non-empty
- `/data/home/repos/racebox-diy/` untouched (zero PCB edits)

---

## 7. File List

```
/data/home/cad/racebox-enclosure-v2/
├── build_enclosure.py              # Parametric v2.3 Slim SolidCraft CAD builder
├── render_enclosure.py             # 15-view SolidCraft snapshot renderer
├── verify_enclosure.py             # 78-check deterministic verification suite
├── README.md                       # This document
├── sc/                             # 19 SolidCraft parametric source files (.sc)
├── scripts/                        # 19 generated SolidCraft JSON command scripts
├── exports/
│   ├── step/                       # 16 exact B-rep STEP files (incl. J6=5.5 set + gnss + pcb_3d)
│   └── stl/                        # 13 fine-tessellation STL files (incl. J6=5.5 set)
├── renders/                        # 15 1600×1000 PNG renders
└── reports/
    ├── pcb_3d_provenance.json
    ├── verification_report.json
    └── verification_report.md
```

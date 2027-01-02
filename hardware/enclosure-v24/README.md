# RaceBox DIY — Phase 5.6 Enclosure v2.4 (MyChron 5S/6 Clean Silhouette)

Parametric motorsport enclosure built with **SolidCraft 0.80.0** (`solidcraft-cli`) for the **RaceBox DIY Phase 5.6** PCB (`55dad18`, read-only reference from `hardware/output/pcb1-phase5.6-perimeter-20270102/`; **zero PCB edits**).

## IP65 gasket prototype

Use the [TPU kit and matching shells and doors](exports/tpu_kit/), the [SolidCraft models](sc/ip65/) and the [fit and print report](reports/verification_report.md) together. The original IP54+ files below remain the baseline. The kit replaces both shells, both doors, the earlier TPU seals and the Poron insert. Use the flat TPU exports for slicing and the seated assemblies for checking fit. Physical ingress, touchscreen and load tests are pending.

[Exploded kit](renders/tpu_gasket_kit_exploded.png) · [Seal sections](renders/cross_section_ip65_seals.png)

---

## 1. Key Changes vs v2.3

| Feature | v2.3 Slim | v2.4 Clean Silhouette |
|---|---|---|
| **Outer plan silhouette** | `142.0 × 103.0 mm` faceted 10-vertex w/ center brow (`Y_max = 98.8 mm`) | **`142.0 × 91.0 mm`** full-width straight rounded rect (`X=[-5..137]`, `Y=[-3.4..87.6]`, `R_corner = 11.0 mm`) — **zero brow bulge (`-12.0 mm` Y)** |
| **Surface polish** | Flat 45° chamfers, abrupt pod block | **Compound fillets (`R = 3.0 mm` bezel, `R = 3.5 mm` rear wing, `R = 2.2 mm` pod rear) + 3-section tangent-lofted `21700` pod** |
| **Primary Z stack** | `J6_HEIGHT = 8.5 mm` primary | **`J6_HEIGHT = 5.5 mm` primary** (`-3.0 mm` thinner); `J6_HEIGHT = 8.5 mm` pre-exported as `*_j6_8p5.step/.stl` |
| **Total Z (pod / wing)** | `44.64 / 27.24 mm` (`J6=8.5`), `41.64 / 24.24 mm` (`J6=5.5`) | **`42.94 / 24.64 mm`** (`J6=5.5` primary, includes `2.20 mm` M3 door flange + `1.00 mm` Poron recess) / `45.94 / 27.64 mm` (`J6=8.5`) |
| **GNSS antenna & `J2`** | 90° SMA plug (`16.0 mm` past `Y=68`), `28×28` patch in brow | **`J2` DNP direct-coax solder** at `(112.5, 65.2)` + RTV silicone strain relief + molded coax U-clip (`R = 10.50 mm`); internal **QUESCAN `QU1712B`** (`25×25×6.3 mm`) at `X=[95..120], Y=[59.4..84.4]` beneath `1.30 mm` plain non-CF radome |
| **`QU1712B` → `U1` keepout** | `10.50 mm` | **`36.50 mm` (`>= 35.0 mm`)** |
| **Branding** | Subtle `0.40 mm` self-color deboss | **High-contrast `GEGAZ` 2-color flush insert emblem** (`0.60 mm` pocket, satin dark carrier + crisp motorsport white bold lettering) balancing the LED bar |
| **Side I/O bays (`J1`, `J3`, `J4`)** | Straddled parting plane, open to buttons | **100% inside `FrontShell` (`Z_SPLIT = -1.80 mm`)**, solid internal bulkheads isolating `SW1–SW4`, captive TPU flap/plug seats (`J1` relief `14.2×8.2 mm`, `J3` finger scoop, `J4` SH1.0 for RPM Pod v2.0) |
| **LEDs & Buttons** | Baffles ended above LEDs, `Ø7.6 mm` caps | **Opaque LED chambers drop to `0.25 mm` above PCB (`Z = 1.85 mm`)** + flat `0.80 mm` diffuser; **`Ø9.2 mm` proud chamfered tactile-dish glove caps** + **`0.35 mm` axial pre-travel** |
| **Battery door & `M8Saddle`** | Thin M3 flange, no cell cushion, rectangular saddle | **`2.20 mm` solid M3 flange** (`>= 2.0 mm`), **`1.00 mm` Poron vibration-pad recess**, unobstructed **`Br1220Door`**, sculpted X-frame **`M8Saddle`** with lightened arms & **`R = 3.5 mm` root gussets** |
| **Thermal (`U2`/`U6`)** | Rigid `ThermalBridge` C-clamp | **Compliant `1.8 mm` (`1.5–2.0 mm` parametric) silicone gap-pad pockets** + optional flush rear aluminum heat-slug pocket (`HeatSlug_Al`, `1.20 mm` watertight, `54.6 mm` from `U1` keepout) |
| **Weatherproofing** | Flat butt joint | **IP54+ 360° tongue-and-groove + `1.55 mm` TPU O-ring groove + `0.40 mm` external shadow groove** |

---

## 2. Print Material & Orientation Guide

| Part | Recommended Material | Print Orientation / Notes |
|---|---|---|
| **`front_shell`** | **Plain non-CF PLA / PETG / ASA** | Bezel face down; **NO CF / metallic / conductive filament** over `QU1712B` radome & `U1` keepout |
| **`rear_shell`** | **Plain non-CF ASA / PETG** | Flat rear wing down; supports only under exterior pod lip |
| **`m8_saddle`** | **ASA / PETG / PA6-CF** (`6` perimeters / `100%` infill) | Flat arch face down (`Z = -31.90`); self-supporting `R = 3.5 mm` arm-aligned gussets |
| **`battery_door` / `br1220_door`** | **ASA / PETG** | Flat outer face down |
| **`button_caps`** (`SW1–SW4`) | **Rigid ASA / PETG / PA6-CF** (`100%` infill) | Cap face down (`0.12–0.16 mm` layers) |
| **`gegaz_logo`** | **2-color PETG / PLA** (`#11151b` base + `#f4f6f9` white text) | Flat face up |
| **`led_diffuser`** | **Clear / frosted PETG** or acrylic (`0.80 mm`) | Flat |
| **`tpu_seals`** | **95A TPU** (`TpuFlap_J1`, `TpuFlap_J3`, `TpuPlug_J4`, `O_Ring_TPU` or `Ø1.5 mm` cord) | Flat |
| **`heat_slug`** | **Optional `1.16 mm` CNC / cut aluminum** | Bonds flush into watertight rear pocket (`54.6 mm` from `U1` keepout) |

---

## 3. Parametric Rebuilds

```bash
SC=/data/home/apps/solidcraft/solidcraft-cli-0.80.0-linux-x86_64/solidcraft-cli

# Pre-exported J6=8.5 mm variant files already live in exports/step/*_j6_8p5.step & exports/stl/*_j6_8p5.stl
$SC run --in sc/front_shell.sc --param J6_HEIGHT=8.5 --param PATCH_WALL=1.4 \
  --out exports/step/front_shell_j6_8p5_pw1p4.step --quality fine
$SC run --in sc/rear_shell.sc --param CELL_BAY_DEPTH=25.0 --param THERMAL_PAD_T=2.0 \
  --out exports/step/rear_shell_d25_tp2.step --quality fine
```

---

## 4. Verification & Renders

- Deterministic report: [`verification_report.md`](verification_report.md) (`reports/verification_report.json`)
- Key renders in `renders/`:
  - `front_34_hero.png`, `front_orthographic.png`, `side_profile.png`, `side_profile_with_saddle.png`
  - `rear_34.png`, `rear_34_m8_saddle.png`, `top_edge.png`, `side_ports_j1_j3.png`
  - **`cutaway_j2_coax_qu1712b.png`** & **`cutaway_coax_u1_separation.png`** — dedicated direct-coax + `QU1712B` + `U1` separation views
  - `cutaway_full_assembly.png`, `exploded.png`, `test_fit_jig.png`
  - `cross_section_leds.png`, `cross_section_buttons_io.png`, `cross_section_cell_bay_seam.png`, `cross_section_u2_u6_thermal.png`

---

## 5. Directory Layout

```
hardware/enclosure-v24/
├── build_enclosure.py              # Parametric v2.4 SolidCraft CAD builder
├── render_enclosure.py             # 17-view 1600×1000 render suite
├── verify_enclosure.py             # Deterministic verification suite
├── verification_report.md          # Verification summary (mirrors reports/verification_report.md)
├── README.md                       # This file
├── sc/                             # 19 parametric .sc CAD files
├── scripts/                        # 19 generated SolidCraft JSON scripts
├── exports/
│   ├── step/                       # Exact B-rep STEP files (J6=5.5 primary + *_j6_8p5 variants)
│   └── stl/                        # Fine STL files (J6=5.5 primary + *_j6_8p5 variants)
├── renders/                        # 17 1600×1000 PNG renders
└── reports/                        # verification_report.json/.md & pcb_3d_provenance.json
```

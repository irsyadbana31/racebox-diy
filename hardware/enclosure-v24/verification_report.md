# RaceBox Enclosure v2.4 — Deterministic Verification Report

**Summary:** **72 / 72 PASS** (`failed = 0`)

## Headline Geometry (v2.3 Brow vs v2.4 Clean Full-Width Silhouette)

| Metric | v2.3 (`J6=8.5` / `5.5`) | v2.4 (`J6=5.5` primary / `8.5` variant) | Delta |
|---|---:|---:|---:|
| Outer footprint (`X × Y`) | `142.0 × 103.0 mm` (center brow) | **`142.0 × 91.0 mm`** (full-width straight, `Y_max=87.6`) | **`-12.0 mm` Y** |
| Main pod total Z | `44.64 / 41.64 mm` | **`42.94 / 45.94 mm`** (+`1.0 mm` pod floor for `2.2 mm` M3 flange + `1.0 mm` Poron!) | clean DFM |
| Slim outer wing Z | `27.24 / 24.24 mm` | **`24.64 / 27.64 mm`** | full compound fillets |
| Button caps OD / pre-travel | `Ø7.6 mm` / `0.25 mm` | **`Ø9.2 mm` glove rim / `0.35 mm`** | tactile karting spec |
| `QU1712B` → `U1` keepout | `10.50 mm` | **`36.50 mm`** | **`+26.0 mm`** |
| `J2` 90° SMA protrusion | `16.00 mm` past `Y=68` | **`0.00 mm`** (DNP direct-coax + RTV + clip) | eliminated |
| Parting line seal | Flat butt joint | **Tongue-and-groove + `1.55 mm` O-ring + `0.40 mm` shadow groove** | IP54+ |

## QU1712B Direct-Coax Separation & Clearances

- `qu1712b_to_U1_keepout_mm`: `36.5` mm
- `qu1712b_to_LED5_pkg_mm`: `3.25` mm
- `qu1712b_to_LED_shroud_mm`: `1.3` mm
- `qu1712b_north_of_MSP3520_mm`: `0.86` mm
- `qu1712b_above_U4_mm`: `6.02` mm
- `qu1712b_above_J4_mm`: `5.47` mm
- `coax_to_U1_keepout_mm`: `52.7` mm
- `coax_min_bend_R_mm`: `10.5` mm

## All Checks

| Status | Check | Measured | Expected |
|---|---|---|---|
| PASS | `eval:front_shell` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:rear_shell` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:m8_saddle` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:battery_door` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:br1220_door` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:heat_slug` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:led_diffuser` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:gegaz_logo` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:button_caps` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:tpu_seals` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:test_fit_jig` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:gnss_antenna` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:pcb_3d` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:assembly` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:assembly_no_saddle` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:assembly_with_pcb` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:assembly_exploded` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:assembly_cutaway` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:assembly_cutaway_coax` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `bodies:front_shell` | `count=1, closed=True` | `count=1, closed=True` |
| PASS | `bbox:front_shell` | `[-5.0, 137.0, -3.4, 87.6, -2.4, 17.64]` | `[-5.0, 137.0, -3.4, 87.6, -2.4, 17.64]` |
| PASS | `bodies:rear_shell` | `count=1, closed=True` | `count=1, closed=True` |
| PASS | `bbox:rear_shell` | `[-5.0, 137.0, -3.4, 87.6, -25.3, 8.49]` | `[-5.0, 137.0, -3.4, 87.6, -25.3, 8.49]` |
| PASS | `bodies:m8_saddle` | `count=1, closed=True` | `count=1, closed=True` |
| PASS | `bbox:m8_saddle` | `[28.5, 103.5, -1.0, 57.5, -31.9, -7.05]` | `[28.5, 103.5, -1.0, 57.5, -31.9, -7.05]` |
| PASS | `bodies:battery_door` | `count=1, closed=True` | `count=1, closed=True` |
| PASS | `bbox:battery_door` | `[23.05, 112.95, 13.05, 39.55, -25.3, -22.3]` | `[23.05, 112.95, 13.05, 39.55, -25.3, -22.3]` |
| PASS | `bodies:br1220_door` | `count=1, closed=True` | `count=1, closed=True` |
| PASS | `bbox:br1220_door` | `[56.45, 81.2, 44.05, 60.45, -7.0, -3.8]` | `[56.45, 81.2, 44.05, 60.45, -7.0, -3.8]` |
| PASS | `bodies:heat_slug` | `count=1, closed=True` | `count=1, closed=True` |
| PASS | `bbox:heat_slug` | `[41.7, 71.3, 2.2, 7.4, -6.98, -5.82]` | `[41.7, 71.3, 2.2, 7.4, -6.98, -5.82]` |
| PASS | `bodies:led_diffuser` | `count=1, closed=True` | `count=1, closed=True` |
| PASS | `bbox:led_diffuser` | `[59.2, 92.8, 61.17, 65.37, 16.84, 17.64]` | `[59.2, 92.8, 61.17, 65.37, 16.84, 17.64]` |
| PASS | `bodies:gegaz_logo` | `count=6, closed=True` | `count=6, closed=True` |
| PASS | `bbox:gegaz_logo` | `[19.2, 54.8, 60.47, 66.07, 17.06, 17.64]` | `[19.2, 54.8, 60.47, 66.07, 17.06, 17.64]` |
| PASS | `bodies:button_caps` | `count=4, closed=True` | `count=4, closed=True` |
| PASS | `bbox:button_caps` | `[3.9, 128.1, 16.4, 51.6, 3.45, 19.24]` | `[3.9, 128.1, 16.4, 51.6, 3.45, 19.24]` |
| PASS | `bodies:tpu_seals` | `count=4, closed=True` | `count=4, closed=True` |
| PASS | `bbox:tpu_seals` | `[-4.95, 136.95, -2.2, 87.55, -3.56, 8.25]` | `[-4.95, 136.95, -2.2, 87.55, -3.56, 8.25]` |
| PASS | `bodies:test_fit_jig` | `count=1, closed=True` | `count=1, closed=True` |
| PASS | `bbox:test_fit_jig` | `[-5.0, 137.0, -3.4, 87.6, 0.0, 2.0]` | `[-5.0, 137.0, -3.4, 87.6, 0.0, 2.0]` |
| PASS | `bodies:gnss_antenna` | `count=6, closed=True` | `count=6, closed=True` |
| PASS | `bbox:gnss_antenna` | `[95.0, 120.0, 59.4, 84.4, 1.68, 16.29]` | `[95.0, 120.0, 59.4, 84.4, 1.68, 16.29]` |
| PASS | `bodies:pcb_3d` | `count=32, closed=True` | `count=32, closed=True` |
| PASS | `bbox:pcb_3d` | `[0.0, 132.0, 0.0, 68.885, -22.1, 15.44]` | `[0.0, 132.0, 0.0, 68.885, -22.1, 15.44]` |
| PASS | `bodies:assembly_with_pcb` | `count=62, closed=True` | `count=62, closed=True` |
| PASS | `bbox:assembly_with_pcb` | `[-5.0, 137.0, -3.4, 87.6, -31.9, 19.24]` | `[-5.0, 137.0, -3.4, 87.6, -31.9, 19.24]` |
| PASS | `interference:assembly` | `checked=21, count=0, unchecked=0` | `checked=21, count=0, unchecked=[]` |
| PASS | `interference:assembly_no_saddle` | `checked=20, count=0, unchecked=0` | `checked=20, count=0, unchecked=[]` |
| PASS | `interference:assembly_with_pcb` | `checked=62, count=0, unchecked=0` | `checked=62, count=0, unchecked=[]` |
| PASS | `interference:assembly_with_pcb:J6_HEIGHT=8.5` | `checked=62, count=0, unchecked=0` | `checked=62, count=0, unchecked=[]` |
| PASS | `qu1712b_radome_3x3` | `pts=9/9, min=1.300mm, max=1.300mm` | `9/9 pts ceil Z=16.34, wall=1.30mm ±0.02 (zero ribs)` |
| PASS | `qu1712b_clearances_and_direct_coax` | `U1=36.50, LED5=3.25, MSP=0.86, U4=6.02, J4=5.47, coax->U1=52.70` | `U1>=35mm, LED5>0, north MSP>0.5, above U4>5 / J4>4, coax R=10.5mm` |
| PASS | `u1_keepout_metal_free:analytical` | `min=2.88mm (M3_3_TL)` | `all metal hardware > 0 mm clear of U1 keepout` |
| PASS | `u1_keepout_metal_free:ray_probe` | `front=[15.64, 15.64, 15.64], rear=[-5.0, -5.0, -5.0]` | `front ceil Z=15.64, rear floor Z=-5.00` |
| PASS | `led_5x5_sealed_and_0p25mm_bottom_gap` | `diag=5/5, offdiag=20/20, walls=20/20, pcb_gap=0.250mm, diff=0.800mm` | `diag=5/5, offdiag=20/20, walls=20/20, pcb_gap=0.25±0.02, diff=0.80mm` |
| PASS | `buttons_pretravel_glove_cap_sleeves` | `pretravel=0.350mm, capØ=9.20mm, rad_clr=0.275mm, protrude=1.60mm` | `pretravel=0.35±0.02, capØ=9.0-9.5, rad_clr=0.25-0.30, protrude=1.60` |
| PASS | `isolated_io_bulkheads_and_single_shell_ports` | `J1=(41.1,26.9,8.4), J3=(41.2,26.8), J4=(97.0,106.0)` | `J1/J3/J4 bulkheads sealed & rim solid @ Z=-1.4 above Z_SPLIT=-1.8` |
| PASS | `battery_door_poron_br1220_m8saddle` | `flange=2.20mm, poron=1.00mm, Br1220_clear=True, M8_wall=4.38mm, gusset_R=3.5mm` | `M3 flange>=2.0, Poron=1.00, Br1220 unobstructed, M8 wall>=3.0` |
| PASS | `compliant_u2_u6_thermal_and_heatslug` | `U2=-1.80, U6=-1.80, slug_depth=1.20mm, slug->U1=54.6mm` | `U2/U6 ped Z=-1.80 (1.8mm pad), HeatSlug pocket 1.20mm watertight` |
| PASS | `ip54_oring_tongue_and_shadow_groove` | `floors=[-3.6, -3.6, -3.6, -3.6], shadow_X=-4.60` | `4/4 O-ring floor Z=-3.60, shadow groove 0.40mm` |
| PASS | `gegaz_contrast_insert_pocket` | `depth=0.600mm, remaining=1.400mm` | `depth=0.60mm, remaining=1.40mm` |
| PASS | `param:front_shell:J6_HEIGHT=8.5` | `delta=+3.0000 (20.04 -> 23.04)` | `delta=+3.00 ±0.05` |
| PASS | `param:led_diffuser:J6_HEIGHT=8.5` | `delta=+3.0000 (17.64 -> 20.64)` | `delta=+3.00 ±0.05` |
| PASS | `param:button_caps:J6_HEIGHT=8.5` | `delta=+3.0000 (15.79 -> 18.79)` | `delta=+3.00 ±0.05` |
| PASS | `param:gnss_antenna:J6_HEIGHT=8.5` | `delta=+3.0000 (16.29 -> 19.29)` | `delta=+3.00 ±0.05` |
| PASS | `param:rear_shell:CELL_BAY_DEPTH=25.0` | `delta=+2.7000 (33.79 -> 36.49)` | `delta=+2.70 ±0.05` |
| PASS | `param:m8_saddle:CELL_BAY_DEPTH=25.0` | `delta=-2.7000 (-31.90 -> -34.60)` | `delta=-2.70 ±0.05` |
| PASS | `param:battery_door:CELL_BAY_DEPTH=25.0` | `delta=-2.7000 (-25.30 -> -28.00)` | `delta=-2.70 ±0.05` |
| PASS | `param:rear_shell:THERMAL_PAD_T=2.0` | `ped Z=-2.000` | `ped Z=-2.00` |
| PASS | `param:front_shell:PATCH_WALL=1.4` | `radome ceil Z=16.240` | `radome ceil Z=16.24` |
| PASS | `artifacts_complete` | `missing=0` | `all .sc/.step/.stl (incl. j6_8p5) & 17 renders >=35KB` |

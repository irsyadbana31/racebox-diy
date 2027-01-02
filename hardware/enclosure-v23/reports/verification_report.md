# RaceBox Enclosure v2.3 (Slim) — Deterministic Verification Report

**Summary:** **78 / 78 PASS** (`failed = 0`)

## Z-Stack Comparison (v1 vs v2 vs v2.2 vs v2.3 Slim)

| Metric | v1 (mm) | v2 no-patch (mm) | v2.2 current (mm) | v2.3 `J6=8.5` (mm) | v2.3 `J6=5.5` (mm) | Delta v2.3 (`8.5` / `5.5`) vs v2 |
|---|---:|---:|---:|---:|---:|---:|
| Main shell / pod total Z | 54.54 | 45.69 | 45.69 | **44.64** | **41.64** | **-1.05 / -4.05** |
| With rigid button caps | — | 47.09 | 47.09 | **45.84** | **42.84** | **-1.25 / -4.25** |
| CoG M8 mount total Z | 59.54 | 54.69 | 54.69 | **50.64** | **47.64** | **-4.05 / -7.05** |
| Slim outer wings Z | 54.54 | 29.69 | 29.69 | **27.24** | **24.24** | **-2.45 / -5.45** |
| Tapered GNSS brow nose Z | — | — | 29.69 | **23.54** | **20.54** | **-6.15 / -9.15** vs v2.2 |
| Overall Y span | — | 74.2 | 112.6 | **103.0** | **103.0** | **-9.6 vs v2.2** |
| Overall X span | — | 143.6 | 143.6 | **142.0** | **142.0** | **-1.6 vs v2.2** |

## GNSS Antenna Separation & Coax

- `patch_base_to_U1_keepout`: `10.5` mm
- `patch_base_to_U1_element`: `25.5` mm
- `patch_ceramic_to_U1_keepout`: `12.0` mm
- `patch_ceramic_to_U1_element`: `27.01` mm
- `patch_ceramic_to_MSP3520_Y`: `10.96` mm
- `patch_ceramic_to_21700_Y`: `32.53` mm
- `coax_outer_to_U1_keepout`: `8.6` mm
- `sma_plug_to_U1_keepout`: `45.75` mm
- `sma_90deg_ext_past_Y68_mm`: `16.0` mm
- `coax_min_bend_R_mm`: `10.5` mm
- `coax_total_length_mm`: `79.48` mm

## All Checks

| Status | Check | Measured | Expected |
|---|---|---|---|
| PASS | `eval:front_shell` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:rear_shell` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:m8_saddle` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:rear_shell_offset_boss` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:battery_door` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:br1220_door` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:thermal_bridge` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:led_diffuser` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:button_caps` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:test_fit_jig` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:gnss_antenna` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:pcb_3d` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:assembly` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:assembly_no_saddle` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:assembly_offset_boss` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:assembly_with_pcb` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:assembly_offset_boss_with_pcb` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:assembly_exploded` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `eval:assembly_cutaway` | `exit=0, failed=0` | `exit=0, failed=0` |
| PASS | `bodies:front_shell` | `count=1, closed=True` | `count=1, closed=True` |
| PASS | `bbox:front_shell` | `[-5.0, 137.0, -4.2, 98.8, 1.6, 20.44]` | `[-5.0, 137.0, -4.2, 98.8, 1.6, 20.44]` |
| PASS | `bodies:rear_shell` | `count=1, closed=True` | `count=1, closed=True` |
| PASS | `bbox:rear_shell` | `[-5.0, 137.0, -4.2, 98.8, -24.2, 10.04]` | `[-5.0, 137.0, -4.2, 98.8, -24.2, 10.04]` |
| PASS | `bodies:m8_saddle` | `count=1, closed=True` | `count=1, closed=True` |
| PASS | `bbox:m8_saddle` | `[29.5, 102.5, 0.3, 54.2, -30.2, -6.85]` | `[29.5, 102.5, 0.3, 54.2, -30.2, -6.85]` |
| PASS | `bodies:rear_shell_offset_boss` | `count=1, closed=True` | `count=1, closed=True` |
| PASS | `bbox:rear_shell_offset_boss` | `[-5.0, 137.0, -4.2, 98.8, -24.2, 10.04]` | `[-5.0, 137.0, -4.2, 98.8, -24.2, 10.04]` |
| PASS | `bodies:battery_door` | `count=1, closed=True` | `count=1, closed=True` |
| PASS | `bbox:battery_door` | `[23.05, 112.95, 13.05, 39.55, -24.2, -22.4]` | `[23.05, 112.95, 13.05, 39.55, -24.2, -22.4]` |
| PASS | `bodies:br1220_door` | `count=1, closed=True` | `count=1, closed=True` |
| PASS | `bbox:br1220_door` | `[56.45, 81.2, 43.55, 60.45, -6.8, -3.8]` | `[56.45, 81.2, 43.55, 60.45, -6.8, -3.8]` |
| PASS | `bodies:thermal_bridge` | `count=1, closed=True` | `count=1, closed=True` |
| PASS | `bbox:thermal_bridge` | `[43.8, 69.0, -2.2, 13.5, -4.95, 5.9]` | `[43.8, 69.0, -2.2, 13.5, -4.95, 5.9]` |
| PASS | `bodies:led_diffuser` | `count=1, closed=True` | `count=1, closed=True` |
| PASS | `bbox:led_diffuser` | `[59.2, 92.8, 61.17, 65.37, 19.64, 20.44]` | `[59.2, 92.8, 61.17, 65.37, 19.64, 20.44]` |
| PASS | `bodies:button_caps` | `count=4, closed=True` | `count=4, closed=True` |
| PASS | `bbox:button_caps` | `[4.7, 127.3, 17.2, 50.8, 3.35, 21.64]` | `[4.7, 127.3, 17.2, 50.8, 3.35, 21.64]` |
| PASS | `bodies:test_fit_jig` | `count=1, closed=True` | `count=1, closed=True` |
| PASS | `bbox:test_fit_jig` | `[-5.0, 137.0, -4.2, 98.8, 0.0, 2.0]` | `[-5.0, 137.0, -4.2, 98.8, 0.0, 2.0]` |
| PASS | `bodies:gnss_antenna` | `count=6, closed=True` | `count=6, closed=True` |
| PASS | `bbox:gnss_antenna` | `[67.1, 116.5, 68.0, 96.0, -3.819, 19.09]` | `[67.1, 116.5, 68.0, 96.0, -3.819, 19.09]` |
| PASS | `bodies:pcb_3d` | `count=32, closed=True` | `count=32, closed=True` |
| PASS | `bbox:pcb_3d` | `[0.0, 132.0, 0.0, 77.5, -22.1, 18.44]` | `[0.0, 132.0, 0.0, 77.5, -22.1, 18.44]` |
| PASS | `bodies:assembly_with_pcb` | `count=53, closed=True` | `count=53, closed=True` |
| PASS | `bbox:assembly_with_pcb` | `[-5.0, 137.0, -4.2, 98.8, -30.2, 21.64]` | `[-5.0, 137.0, -4.2, 98.8, -30.2, 21.64]` |
| PASS | `bodies:assembly_offset_boss_with_pcb` | `count=52, closed=True` | `count=52, closed=True` |
| PASS | `bbox:assembly_offset_boss_with_pcb` | `[-5.0, 137.0, -4.2, 98.8, -24.2, 21.64]` | `[-5.0, 137.0, -4.2, 98.8, -24.2, 21.64]` |
| PASS | `interference:assembly` | `checked=11, count=0, unchecked=0` | `checked=11, count=0, unchecked=[]` |
| PASS | `interference:assembly_no_saddle` | `checked=10, count=0, unchecked=0` | `checked=10, count=0, unchecked=[]` |
| PASS | `interference:assembly_offset_boss` | `checked=10, count=0, unchecked=0` | `checked=10, count=0, unchecked=[]` |
| PASS | `interference:assembly_with_pcb` | `checked=53, count=0, unchecked=0` | `checked=53, count=0, unchecked=[]` |
| PASS | `interference:assembly_offset_boss_with_pcb` | `checked=52, count=0, unchecked=0` | `checked=52, count=0, unchecked=[]` |
| PASS | `interference:assembly_with_pcb:J6_HEIGHT=5.5` | `checked=53, count=0, unchecked=0` | `checked=53, count=0, unchecked=[]` |
| PASS | `gegaz_deboss:front_shell` | `deboss_Z=20.04, bezel_Z=20.44, ceil_Z=18.64` | `strokes Z=20.04 (depth 0.40), bezel Z=20.44, ceiling Z=18.64 (1.40 wall)` |
| PASS | `audit5_button_guide_sleeves_vs_tft` | `depth=8.00mm, shaft_Ø=3.800mm, bore_Ø=4.350mm, rad_clr=0.275mm, min_TFT_clr=4.20mm` | `depth 8-10mm, shaft Ø3.5-4.0mm, rad_clr 0.25-0.30mm, TFT clr >=3.0mm` |
| PASS | `audit1_led_baffles_closed_and_flat_diffuser` | `diag=5/5, offdiag=20/20, walls=20/20, diff_t=[0.800..0.800]mm` | `diag=5/5 OPEN, offdiag=20/20 BLOCKED, walls=20/20 SEALED, diffuser=0.80mm flat (9/9)` |
| PASS | `audit2_m8_saddle_and_offset_boss` | `wall=3.38mm, saddle_flat=True, door_gap=1.00mm, ob_chamfer=2.10mm, ob_M3CB=3.40mm, ob_BT1=3.00mm` | `wall>=3.0mm, saddle flat@-30.20 & gap>=1.0mm, offset_boss chamfer>=2.0 / M3_CB>=3.0` |
| PASS | `audit3_battery_door_4x_m3_and_bz1` | `door_M3=4/4, RS_ins=4/4, Z_max=-22.40, X_max=112.95, BZ1=True` | `4/4 door M3 open, 4/4 RS inserts open, no tabs/ribs, 3/3 BZ1 slots open` |
| PASS | `audit4_gnss_radome_3x3` | `pts=9/9, min=1.300mm, max=1.300mm` | `9/9 pts ceil Z=19.14, wall=1.30mm (1.2-1.4mm, no ribs)` |
| PASS | `audit4_gnss_90deg_sma_and_coax` | `base->U1=10.5mm, coax->U1=8.6mm, SMA_ext=16.0mm, min_R=10.50mm, cer_north_TFT=10.96mm` | `patch>=10mm & coax>=8mm from U1 ko, 90deg SMA <=16mm past Y=68, R>=10mm, north of TFT/cell` |
| PASS | `j1_relief_and_j3_scoop` | `J1_open=True, J1_depth=2.16mm; J3_open=True, scoop_hi_X=133.0, scoop_lo_X=133.0` | `J1 relief open 2-3mm deep; J3 slot open & scoop X<=133.5` |
| PASS | `thermal_bridge_rt1_br1220` | `U2_arm=3.95, U6_arm=4.10, foot=-4.95, ped=(-1.60,-1.60), RT1=(97.0,40.3), BR_open=True, BR_Z=-6.80` | `U2_arm=3.95, U6_arm=4.10, foot=-4.95, ped=-1.60, RT1_open>16, BR1220=-6.80` |
| PASS | `antenna_metal_free:analytical` | `min=2.88mm (M3_3_TL_foot)` | `all metal hardware > 0 mm clear of U1 keepout` |
| PASS | `antenna_metal_free:ray_probe` | `front=[18.64, 18.64, 18.64], rear=[-5.0, -5.0, -5.0]` | `front ceil Z=18.64, rear floor Z=-5.00` |
| PASS | `wall_thickness_primary` | `struct=1.80mm, radome=1.300mm, deboss_rem=1.400mm` | `structural=1.80, radome=1.30, deboss_rem=1.40 (±0.05)` |
| PASS | `param:front_shell:J6_HEIGHT=5.5` | `delta=-3.0000 (18.84 -> 15.84)` | `delta=-3.00 ±0.05` |
| PASS | `param:led_diffuser:J6_HEIGHT=5.5` | `delta=-3.0000 (20.44 -> 17.44)` | `delta=-3.00 ±0.05` |
| PASS | `param:button_caps:J6_HEIGHT=5.5` | `delta=-3.0000 (18.29 -> 15.29)` | `delta=-3.00 ±0.05` |
| PASS | `param:pcb_3d:J6_HEIGHT=5.5` | `delta=-3.0000 (40.54 -> 37.54)` | `delta=-3.00 ±0.05` |
| PASS | `param:gnss_antenna:J6_HEIGHT=5.5` | `delta=-3.0000 (19.09 -> 16.09)` | `delta=-3.00 ±0.05` |
| PASS | `param:rear_shell:CELL_BAY_DEPTH=25.0` | `delta=+2.6000 (34.24 -> 36.84)` | `delta=+2.60 ±0.05` |
| PASS | `param:m8_saddle:CELL_BAY_DEPTH=25.0` | `delta=-2.6000 (-30.20 -> -32.80)` | `delta=-2.60 ±0.05` |
| PASS | `param:battery_door:CELL_BAY_DEPTH=25.0` | `delta=-2.6000 (-24.20 -> -26.80)` | `delta=-2.60 ±0.05` |
| PASS | `param:front_shell:WALL_T=2.2` | `delta=+0.8000 (142.00 -> 142.80)` | `delta=+0.80 ±0.05` |
| PASS | `param:rear_shell:WALL_T=2.2` | `delta=+0.8000 (142.00 -> 142.80)` | `delta=+0.80 ±0.05` |
| PASS | `param:THERMAL_PAD_T=2.0` | `ped=(-1.9999999999999998,-1.9999999999999998), arms=(4.3500000000000005,4.5)` | `ped=-2.00, arms=(4.35,4.50)` |
| PASS | `param:front_shell:PATCH_WALL=1.4` | `radome_ceil_Z=19.040000000000003` | `radome ceil Z=19.04 ±0.02` |
| PASS | `artifacts_complete` | `missing=0` | `all .sc/.step/.stl/.png & J6=5.5 exports present` |

# RaceBox Phase 5.4 | Canvas approved

The owner approved the [canvas](../hardware/output/pcb1-phase5.4-canvas-20261231/canvas.png) and publication of the [final review bundle](../hardware/output/pcb1-phase5.4-canvas-20261231/). See also the [Bottom render](../hardware/output/pcb1-phase5.4-canvas-20261231/bottom.png) and [interface contract](../hardware/interface-contract.json). This export includes the receiving-side copper repairs missing from the earlier local review.

**Fabrication hold.** No JLCPCB order is authorized. The [Phase 5.3 review](PHASE53_REVIEW.md) documents the outstanding bench tests. No parts changed and no teardrops were added.

Project 4208571c8bd9425db59c62cdd44b830c, PCB e28c279a3001edce. Baseline `787f487`. The editor project still uses its Phase 5.2 WIP title.

All counts and dimensions below are measured from editor data, exported artwork and the catalog on 2026-12-31 UTC. Dimensions are mm unless marked. Coordinates use the lower left origin viewed from Top. The owner specified the locked interfaces and π pad. No bench measurements, impedance simulation or current rating are implied.

## Before and after

| Measurement | Phase 5.3 | Phase 5.4 |
|---|---:|---:|
| Projected SD_D0 Bottom copper over BTN_BOOT G2, mm² | 2.358 | 0 |
| SD_D0 outer trace centerline outside adjacent via-connected ground | 10.134 | 0.010 |
| SPI3_MISO outer trace centerline outside adjacent via-connected ground | 22.367 | 12.636 |
| Longest individual SPI3_MISO segment gap | 6.058 | 2.752 |
| SPI3, LCD and SD via count | 43 | 45 |
| Median distance to nearest GND via | 10.813 | 0.752 |
| Maximum distance to nearest GND via | 18.499 | 2.477 |
| Maximum SPI3_CLK / LCD_CLK_MCU / SD_CLK distance | 14.835 / 13.967 / 10.813 | 1.441 / 0.691 / 1.321 |
| U2.22 to C17.1 planar route length | 3.786 | 3.491 |
| C17.2 to nearest GND via | 4.164 | 0.930 |
| C25.2 to J3.4 pad centers | 6.079 | 2.158 |
| C25.1 to nearest GND via | 3.878 | 2.612 |
| D4.1 to nearest GND via | 4.530 | 0.895 |
| Total vias / GND vias | 289 / 71 | 331 / 109 |
| Ground pours / local supply fills | 4 / 0 | 4 / 30 |

The SD_D0 fanout now reaches Top at (29.10, 44.953). G1 separates the long run from BTN_BOOT. SPI3_MISO crosses the power trunks on Top between (47.99, 42.501) and (53.51, 42.501), adding two transitions with nearby returns. Changed routes use straight and diagonal segments. C17 moved to (40.64, 11.05) and its direct REGN feed stays on Top, eliminating two layer changes on the capacitor path. Other REGN branches remain. C25 moved to (116.38, 32.56) beside J3 and shares C16's ground connection. D4 gained a direct ground via at (96.30, 59.40).

The return screen unions Gerber copper regions touching GND vias on the adjacent reference layer. It excludes each signal via radius plus 0.26 mm. It measures outer trace centerlines only. The SD_D0 residual is at X35.63–35.64, Y45.48. SPI3_MISO still crosses gaps including X36.86–39.61 at Y37.76 and the U1 approach. These are geometric review locations. A via alone does not establish a low-inductance return. All new grounds join the common G1 region. Two have small local G2 regions at (35.05, 37.22) and (27.65, 46.10), measuring 0.429 and 0.262 mm² respectively. Both also contact outer copper. The distance statistics include shared grounds and exclude component ground pins.

## Local power copper

Solid net-assigned polygons supplement the retained ground pours. Counts by rail are VBUS 4, BAT_FUSED 1, RPP_MID 1, VBAT_PROT 4, VSYS 2, 3V3_SYS 10, 5V_LCD 3 and 3V3_RF 3. The frame review also specified two BAT_RAW flares at the existing F1 bank on Top and Bottom. No G1 power fill. The new G2 copper stays at bank landings. The J3 supply and 3V3_RF branch at (89, 39.2) each gained a paired transfer. The two BAT_FUSED vias remain a sense branch.

The first artwork check identified four pre-existing vias with no receiving trace beyond their annulus. Added G2 copper at VBUS (43.85, 4.4), 3V3_SYS (64.9 and 66.5, 5.4) and 5V_LCD (51.5, 64.95). Final artwork shows both sides connected. All 30 fills were checked against continuous exported copper. In [banks.csv](PHASE54_banks.csv), connected width is the largest circular probe diameter that can move between the stated endpoints within local Gerber copper. Calculated by inward buffering within the fill envelope expanded by 1.7 mm. This includes endpoint restrictions and treats drill centers as copper, so it describes planar artwork only. The smallest measured local value is 0.402 at J3. The narrower existing IC escapes and the C16 branch are outside that measurement. No inference of via sharing, plating thickness, temperature rise or ampacity.

## Verification

- The Phase 5.3 baseline and Phase 5.4 default `make check` both exited 0. The latter verified all 14 SHA-256 entries in the [manifest](../hardware/output/pcb1-phase5.4-canvas-20261231/manifest.json).
- Copper rebuilt, GUI Ctrl+S, switched away and reopened project, read back PCB. Native ERC and DRC 0 errors / 0 warnings before and after. The make listener probe is separate from the native checks. Local journal in `hardware/phase54/journal.jsonl`.
- All 143 components retained, 135 Top SMT, 21 fixed placements unchanged. Only C17 and C25 changed coordinates. BOM unchanged. Both netlists match all 467 assigned pins across 93 nets. No flying-probe splits or missing pads.
- Board outline and NPTH geometry retained. No copper in the contract antenna box on any of four layers. No changes to USB or GNSS RF traces, switching traces, or existing ground pours. R41 18 Ω, R42/R43 300 Ω.
- USB Bottom vs non-ground G2 crossings 0 on both conductors. Ground-connected uncovered area 0 mm² after signal-via exclusions. USB_90R length delta 0.0000254 mm. Via-to-via overlaps 0. Non-EP SMT bounding-box overlaps 0. The 16 intended exposed-pad overlaps remain at U2.25 and U6.15.
- Catalog snapshot has 58 matched MPNs and 0 zero-stock rows. U8 TPS61023DRLR, C919459, showed 276 stock and 0 canPresaleNumber, previously 498 and 242. The additional five-board availability assertion in the local `hardware/phase54/verify.py` failed for U8. Stock does not establish orderability. No purchase attempt. Existing bench holds remain in force.

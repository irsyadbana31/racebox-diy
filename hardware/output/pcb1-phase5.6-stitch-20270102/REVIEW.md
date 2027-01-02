# RaceBox PCB1 · GND stitching · 2 January 2027

**532 GND through vias added** to the [audited Phase 5.6 board](../pcb1-phase5.6-audit-20270102/REVIEW.md) at `cf80cc2`. Measured totals after closing and reopening the documents are **917 vias, 663 GND**. All 385 original vias remain.

[Top grid](top-grid.png) · [Bottom grid](bottom-grid.png) · [Top](top.png) · [Bottom](bottom.png) · [Reopened canvas](canvas.png)

Turquoise rings in the grid views identify the new vias only. The bottom view looks at the board from below. The highlights are generated separately from the fabrication ZIP.

## Placement

The owner specified a rectangular GND grid with 2.54 mm pitch in both directions, 0.60 mm copper diameter, 0.30 mm drill and 0.20 mm minimum clearance. The chosen origin (1.23, 0.98) mm centers 52 columns × 27 rows in the 132 × 68 mm envelope. No point was moved off grid. Only the connecting GND pours are exempt from the spacing check. The native edge rule is approximately 0.30 mm.

[Grid inventory](grid.csv) records all 1,404 points. Where several exclusions apply, the first one in this table gets the count. The conflicts column preserves all reasons. Distances in mm are measured from the annulus edge. A board-edge value of −1 marks a center outside the routed board.

| First exclusion | Skipped |
|---|---:|
| Board edge, corners or routed notch | 37 |
| U1 antenna region | 32 |
| GNSS CPWG and launch | 19 |
| USB pair corridor | 10 |
| F1 footprint | 6 |
| Mechanical holes, slots and other regions | 41 |
| Pad | 226 |
| Power fill | 27 |
| Track | 454 |
| Existing via | 5 |
| Missing GND coverage on one layer | 15 |
| **Total** | **872** |

The planner uses all 26 native regions, both contract keepouts, the GNSS launch and a 1 mm buffer around RF conductors, the USB pair including its tuning area, and the F1 footprint envelope. It checks footprint holes from Excellon as well as native regions. The [initial DRC](trial-drc.json) identified a 0.14338 mm gap to the BT1 locating hole. The candidate at (67.27, 51.78) mm was removed before saving and is included in the mechanical count. The 15 uncovered points lack GND on Top (5) or IN2 (10).

Measured minimum separations were 0.20422 mm to tracks, 0.20596 mm to fills, 0.23996 mm to pads, 0.24912 mm to original vias, 0.21240 mm to mechanical exclusions and 0.46799 mm to the routed edge.

## Verification after GUI save and cold reopen

| Check | Measured result |
|---|---|
| [Write journal](journal.jsonl), [saved](saved.png), [closed](closed.png), [reopened](canvas.png) | Ctrl+S, all document tabs closed, no active document, PCB1 reloaded. EasyEDA retained the project in its sidebar. |
| [DRC](drc.json) and [ERC detail](erc-detail.json) | DRC 0 errors, 0 warnings. ERC 0 errors, 1 approved F1 ATTRMATCHCODE warning. |
| [Netlists](verify.log) and [ratlines](ratlines.json) | 489/489 pins, 93 nets with matching probe partition, 0 ratlines |
| [GND rebuild](refill.json) and [reopened links](pour-links.json) | 4/4 solid pours present on Top, IN1, IN2 and Bottom |
| [Fabrication dimensions and contact](contacts.log) | 532 plated 0.30000 mm drills and 532 circular 0.60000 mm flashes per layer. Every annulus contacts the GND pour on each layer. Minimum projected overlap 0.200019 mm². |
| [Physical connectivity](connectivity.log) | 499 netted pads and 917 vias on 93 nets. No shorts, split nets or unassigned copper. All 31 static power fills re-exported intact and connected to their designated nets. |
| [Protected geometry](protected.log) | 157 components, 1,955 tracks, pads, original vias, regions, fills, pour definitions, masks, silk and GKO unchanged. No new via-in-pad. [USB geometry and skew](usb.log) unchanged. |
| [Antenna copper](antenna-after.csv) | GTL, G1, G2, GBL each clear 15.50254 mm on −X and 15.07254 mm on +X in the antenna Y projection. Both keepouts and antenna have 0 mm² copper. The contract applies 15 mm laterally. The closest copper toward the module base remains 0.76527 mm. |
| [Routed outline](outline.log) | 132 × 68 mm nominal, same R1.35 notch and 0 mm² FR-4 under antenna |
| [Assembly](pack.log) and [live sidecar](sidecar-live.json) | 146 SMT placements, 57 unique parts, zero live diagnostics. Price and stock CSVs retain their previous dated snapshots. |

## Reproduction

Run from this directory in a scratch copy next to the audited bundle. The geometry scripts use Python with Gerbonara, Shapely 2 and Matplotlib. The render script uses gerbv and FFmpeg.

```sh
python grid.py
python protect.py
python contacts.py
python connectivity.py
python verify.py
python outline.py
python antenna.py antenna-after.csv
python measure.py
python silk.py
bash render.sh
```

[Contact areas](contacts.csv) intersect the annulus outside the drilled hole with only the Gerber Copper section, excluding all via flashes. This avoids counting a via as its own connection. The native API rounds via diameters to 0.1 mil on readback. The fabrication flashes and Excellon tools supply the measured sizes. The bend inventories carry forward unchanged because every track matched the audited board.

Run `make check` at the repository root to verify the current contract and SHA-256 manifest. Owner visual sign-off, U2/U6 POFV confirmation, F1 stencil review and bench qualification remain open. No order was placed.

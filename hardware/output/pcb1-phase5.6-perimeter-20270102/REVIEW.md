# RaceBox PCB1 · Perimeter thermal vias · 2 January 2027

**13 plated GND vias outside the exposed lands, 0.50 mm copper diameter and 0.25 mm drill.** The live pre-edit primitives and normalized artwork matched the [via-free HASL export](../pcb1-phase5.6-hasl-20270102/REVIEW.md) at repository HEAD 8ccccae. All 901 existing vias, including the 532 grid sites, remain unchanged. The reopened board has 914 vias, 660 on GND.

[Top](top.png) · [Bottom](bottom.png) · [U2 land](U2-EP.png) · [U2 copper](U2-copper.png) · [U6 land](U6-EP.png) · [U6 copper](U6-copper.png) · [Reopened canvas](canvas.png)

Turquoise rings in the copper zooms identify only the new barrels. The review overlay is separate from the fabrication ZIP.

## Placement and spreading copper

| Land | New vias | EP edge to copper edge | EP edge to drill center |
|---|---:|---:|---:|
| U2.25 BQ25601 | 5 | 1.63216–2.59183 mm | 1.88216–2.84183 mm |
| U6.15 TPS63020 | 8 | 0.47999–1.23996 mm | 0.72999–1.48996 mm |

[Coordinates and clearances](perimeter.csv) use the actual GTL lands, including the comb-shaped U6 polygon. Each via has a short continuous Top connection to its own EP and [positive annular overlap with all four GND pours](perimeter-contacts.csv) after excluding the drill and the via flash. Smallest overlap is 0.106383 mm² on IN2.

- U2 has three vias northwest between L1 and C43 and two east near the pin 9 return. C43 and VSYS constrain the north exit. QON_PWR_BTN and 3V3_SYS on IN2 force the east bank outward, with I2C_SCL on its far side. CHG_SW, CHG_REGN and C30 block the west. VBUS, the I²C escape and C32/R44 obstruct the south. More distant free areas lacked a short Top connection.
- U6 has two banks of four west of the IN2 VSYS trace. The west side of L2 and the BB_L1/BB_L2 switching lands block the east. C39, C6 and VSYS constrain the north. C7, BB_FB and 3V3_SYS constrain the south. The center gap preserves the U6 designator. Placement prioritizes short Top return paths over filling remote plane space.

Three added Top GND polygons widen the exits. All 1,955 existing tracks and 31 power fills are unchanged. Measurements compare the same perpendicular GTL sections [before](ep-before.log) and [after](ep.log). These are local widths at the EP exits, not uniform widths along every path.

| Exit | Section | Before | After |
|---|---|---:|---:|
| U2 north to pins 17/18 | Y 12.02 mm | 0.254 mm | 0.880 mm |
| U2 east to pin 9 | X 48.02 mm | 0.254 mm | 0.380 mm |
| U6 west | X 64.15 mm | 0.25401 mm | 1.440 mm |
| U6 east | X 68.85 mm | 0.25401 mm | 1.440 mm |

## Assembly and verification

The selected courtyard excludes the component body and pad envelope expanded by 0.25 mm. Body geometry comes from EasyEDA footprint layer 48. This margin is a design choice. Minimum measured annulus clearances are 0.05028 mm beyond that courtyard, 0.32314 mm from a pad, 0.21900 mm from a mask opening, 0.16696 mm from foreign routes or fills and 0.15863 mm from another via. Both masks, paste, silk and outline are unchanged. The new holes stay clear of lettering. The earlier removed EP coordinates in removed.csv remain excluded. One U6 site was adjusted and recreated to preserve grid spacing and exact diameter after API rounding.

| Check | Reopened result |
|---|---|
| [Write journal](journal.jsonl), [saved](saved.png), [closed](closed.png) | GUI Ctrl+S, all document tabs closed, null current document verified, project reopened from retained sidebar, PCB and schematic reloaded |
| [DRC](drc.json), [ERC](erc-detail.json), [ratlines](ratlines.json) | 0/0, 0/1 approved F1 ATTRMATCHCODE only, zero ratlines |
| [Parity and USB](verify.log) | 489 matching pins on 93 nets, no probe split, zero SMT via overlaps |
| [Connectivity](connectivity.log) | 499 netted pads and 914 vias, no shorts, splits or unassigned copper, all 34 static fills re-exported intact and connected |
| [Refill](refill.json), [links](pour-links.json) | 4/4 ground pours rebuilt and present, all 2,128 grid contacts retained |
| [Preservation](protected.log) | Original geometry and rules intact, exact Excellon delta, unchanged 157 components and 26 regions |
| [Antenna](antenna-after.csv), [outline](outline.log) | All four layers clear 15.50254 mm on −X and 15.07254 mm on +X in the antenna Y projection. Zero copper or FR-4 under antenna. Unchanged 132 × 68 mm nominal carrier and R1.35 notch. |
| [Assembly](pack.log), [live sidecar](sidecar-live.json) | 146 Top placements, 57 unique parts and zero diagnostics. Price and stock CSVs preserve the prior snapshot. |

## Qualification hold

The owner targets Economic PCBA + HASL without POFV. Confirm the full stackup, finish, parts and stencil with the vendor. [JLCPCB fabrication capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) and [assembly capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) are general process references.

Heat still crosses lateral copper before reaching the planes. [TI BQ25601 section 12.1 item 7](https://www.ti.com/lit/ds/symlink/bq25601.pdf#page=52) calls for vias directly under the charger. Perimeter vias are a compromise. Thermal equivalence has not been demonstrated.

Target electrically insulating silicone thermal pads to the rear wall. The [enclosure blueprint](../../../docs/PHASE56_ENCLOSURE_BLUEPRINT.md) requires mechanical validation. The current CAD places silicone above the board and rear landings below it with no continuous bridge to the rear wall. Give no thermal credit for this path until fit, compression, insulation and heat transfer are verified. Retain ICHG 1.0 A default, 1.5 A maximum only in a cool room, 2.0 A prohibited. Bench-check both devices, thermal regulation, cutoff and ground drop under simultaneous loads in the enclosure. Owner visual review, U8 allocation and F1 stencil review remain open. No order was placed.

## Reproduction

Run in a scratch copy next to the prior HASL export with Python, Gerbonara, Shapely 2, Matplotlib, gerbv and FFmpeg. The grid and bend inventories are preserved from the unchanged layout. Run make check at the repository root for contract and SHA-256 verification.

```sh
python protect.py
python space.py
python contacts.py
python thermal_contacts.py
python ep.py ../pcb1-phase5.6-hasl-20270102
python ep.py
python connectivity.py
python verify.py
python outline.py
python antenna.py antenna-after.csv
python measure.py
python silk.py
bash render.sh
```

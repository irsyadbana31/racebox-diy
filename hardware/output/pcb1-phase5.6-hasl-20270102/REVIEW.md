# RaceBox PCB1 · Economic PCBA + HASL target · 2 January 2027

The owner directed removal of all thermal vias inside U2.25 and U6.15. The live pre-edit board and fabrication artwork matched [2990626](../pcb1-phase5.6-stitch-20270102/REVIEW.md). The [pre-deletion inventory](removed.csv) lists every center in board mm, net and native ID. The [journal](journal.jsonl) records the inventory before deletion and the save and reopen sequence.

[Top](top.png) · [Bottom](bottom.png) · [Reopened canvas](canvas.png) · [U2 land](U2-EP.png) · [U2 copper](U2-copper.png) · [U6 land](U6-EP.png) · [U6 copper](U6-copper.png)

## Measured ground paths

| Land | Removed | Remaining inside | Closest via copper gap | Top GND connections |
|---|---:|---:|---:|---|
| U2.25 BQ25601 | 13 | 0 | 0.35878 mm | Two existing 0.254 mm tracks through pins 18 and 9 reach GND_TOP. Pin 17 joins the pin 18 branch. The EP itself has no direct pour overlap. |
| U6.15 TPS63020 | 3 | 0 | 0.44159 mm | Existing 0.254 mm west and east connections reach GND_TOP. Pin 2 is tied to the EP. Direct pour overlap measures 0.72643 mm². |

[Top copper measurements](ep.log) use the rectangular U2 pad and the actual comb-shaped U6 polygon. Each of four separate exit windows retains a connected path from the interior to pour copper outside the pad after shrinking copper boundaries inward by 0.12 mm. This checks 0.24 mm path continuity on Top alone. The local paths also reach a larger connected Top area with 0.125 mm erosion. The window areas describe local geometry only. They are unsuitable for inferring temperature or current capacity.

The nearest remaining same-Top-region GND via centers by straight-line distance from each land edge are (39.94, 11.98) mm for U2 and (62.19, 11.14) mm for U6. No extra copper or routing was necessary for electrical continuity. [Physical connectivity](connectivity.log) confirms both EPs share the global ground net.

## Thermal and assembly hold

Heat now spreads first through Top copper only. Other planes couple through remote GND connections. Removing the direct vertical paths reduces heat spreading and can raise junction temperatures. [TI BQ25601 layout guidance, section 12](https://www.ti.com/lit/ds/symlink/bq25601.pdf#page=52) calls for thermal vias under the IC. This owner-directed change departs from that guidance. [TI TPS63020 thermal guidance](https://www.ti.com/lit/ds/symlink/tps63020.pdf#page=24) also relies on the soldered pad and PCB heat spreading.

Retain the prior simulation limits for ICHG. **1.0 A default, 1.5 A maximum only in a cool room, 2.0 A prohibited.** Prior predictions do not qualify this layout. Measure ground drop, temperature rise, thermal regulation and charge cutoff under representative charging and simultaneous converter loads in the enclosure before release.

The owner selected Economic PCBA and HASL. POFV is no longer required. [JLCPCB capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) list HASL for green four-layer 1.6 mm Economic boards. [C461221](https://jlcpcb.com/partdetail/Nexperia-PESD5V0R1BSFYL/C461221) is listed for Economic assembly. Verify the complete stackup, BOM, finish variant, stencil and placement with the fabricator before any order. The historic ENIG string in the TP2 footprint name is a library identifier. All components and footprints were preserved. Owner visual sign-off, U8 pilot allocation, F1 stencil review and bench qualification remain open. No order was placed.

## Cold-reopened evidence

| Check | Measured result |
|---|---|
| [Saved](saved.png) and [closed](closed.png) | GUI Ctrl+S, all document tabs closed, null active document verified, project reopened from the retained sidebar, PCB and schematic pages reloaded |
| [DRC](drc.json) and [ERC](erc-detail.json) | 0/0 and 0/1 respectively, F1 ATTRMATCHCODE only |
| [Netlists](verify.log) and [ratlines](ratlines.json) | 489/489 pins, 93 nets, matching probe partition, zero ratlines and zero SMT via overlaps |
| [Gerber connectivity](connectivity.log) | 499 netted pads and 901 vias, 0 shorts, splits or unassigned regions |
| [Rebuild](refill.json) and [links](pour-links.json) | 4/4 GND pours present. All 31 static fills regenerated in the export and verified intact on their nets. |
| [Protected geometry](protected.log) | 917 to 901 vias, 647 GND remaining. Exact drill delta matches 16 removed centers. All retained vias, 157 components, 1,955 tracks, regions, fills, outline, mask and paste unchanged. |
| [Grid](contacts.csv) | All 532 grid vias retained, 2,128 positive annular contacts across four layers |
| [Antenna](antenna-after.csv) and [outline](outline.log) | In the antenna Y projection each layer measures 15.50254 mm on −X and 15.07254 mm on +X. Zero copper and FR-4 under antenna. Unchanged 132 × 68 mm nominal carrier and R1.35 notch. |
| [Assembly](pack.log) and [live sidecar](sidecar-live.json) | 146 fitted Top placements, 57 unique parts, zero diagnostics. Price and stock CSVs retain the earlier snapshot. |

To reproduce the geometry checks in a scratch copy next to the stitching export, use Python with Gerbonara, Shapely 2 and Matplotlib. The renders use gerbv and FFmpeg. Grid locations, exclusions and track inventories carry over from the unchanged routing and grid. The grid planner uses the original audited base.

```sh
python identify.py
python protect.py
python ep.py
python contacts.py
python connectivity.py
python verify.py
python outline.py
python antenna.py antenna-after.csv
python measure.py
python silk.py
bash render.sh
```

Run `make check` at the repository root for contract and SHA-256 verification.

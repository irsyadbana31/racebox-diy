# RaceBox Phase 5.5 pre-freeze review • 2027-01-01 UTC

**Hold for owner review.** The zero-ATTRMATCHCODE gate remains open on the protected F1 device. No rules were suppressed. No commit, push or order was made.

The repository fast-forwarded from `4e550ae` to `aedf4e6`. The EasyEDA project is still named “RaceBox DIY Phase 5.2 WIP” with Phase 5.5 sheet labels. Its project UUID is `4208571c8bd9425db59c62cdd44b830c` and PCB1 is `e28c279a3001edce`. Pre-edit PCB readback matched the previous tuned archive for all components and tracks.

## Measured verification

| Gate | Result | Evidence |
|---|---|---|
| Baseline and candidate make check | Both exited 0. Candidate outline 132.000 × 68.000 mm, 157 centroids in bounds | Makefile and manifest.json |
| Save and cold reopen | GUI Ctrl+S on P1 and PCB1, project Close All, no active project, GUI reopen and re-read | saved.png, closed.png, prefreeze-journal.jsonl |
| Native schematic ERC | 0 errors, 1 prior ATTRMATCHCODE on F1, 0 on R24, 0 new warnings | erc.json, erc-detail.json, P1-ERC.png |
| PCB DRC and connectivity | 0 errors, 0 warnings, 0 ratlines, all 4 GND pours linked, Bottom rebuilt | drc.json, ratlines.json, pour-links.json |
| Pin parity | 489/489 connected pins across 93 nets matched. No probe splits or missing pins | schematic.asc, pcb.asc, verify.log |
| R24 | 22 kΩ 0402 ±1%, UNI-ROYAL 0402WGF2202TCE C25768 Basic. Both devices, shared attributes, original footprint, pins and placement verified. No copper delta in 6 × 6 mm window centered on R24 on any layer | R24-schematic.json, Component.json, cpl.csv, prefreeze.log |
| USB_90R | Assigned to both nets after reopen. 10 Top and 14 Bottom strokes changed from 0.178 to 0.160 mm. Six 0.150 mm J1 escapes retained | rules.json, netrules.json, pair.json, Line.json |
| Geometry | Gerber pitch 0.38001 mm, gap 0.22001 mm on long parallel sections. Fanouts and tuning bend preserve their original spacing. All 1,846 track centerlines unchanged | prefreeze.log |
| Total routed centerline length | DP 53.635614 mm, DM 53.635589 mm, delta 0.0000254 mm. Sums include connector branches and exclude barrels | verify.log |
| Reference | 0 G2 signal crossings, 0 mm² of missing GND beneath Bottom traces outside each launch via clearance. G1 and G2 copper unchanged. Four-layer antenna keepout clear | verify.log, prefreeze.log |
| Via overlap | 0 non-EP SMT overlaps. 16 intentional EP overlaps confined to U2.25 and U6.15 | verify.log |
| Protected features | Only R24 component data and USB widths changed in component/track snapshots. 386 vias and 30 fills identical. GNSS RF traces 0.145 mm. F1, U6 EP vias, VBUS routing, MCU/TFT connections preserved | prefreeze.py, verify.py |
| SMT and inventory | 146 Top placements, 58 MPNs, 21 Basic and 37 Extended. 0 OOS and 0 short against the five-board requirement | bom_jlc_smt_only.csv, smt-cpl.csv, prices.csv, stock.csv |
| Owner visual review | Pending | [Top](top.png), [Bottom](bottom.png), [PCB canvas](canvas.png), [schematic](schematic.pdf) |

The bridge reported unknown dirty state, so closure used the normal GUI after both tab save indicators cleared. No discard was used. The GUI device replacement retained R24’s footprint and unique ID. The initial placement preview had a stale device name, corrected in EasyEDA before final export. The seven-page PDF is assembled from native 4× PNG sheets because the bridge PDF misrendered the resistance. The included PDF was checked visually for R24.

## Pilot estimate and constraints

JLCPCB part-detail responses from 13:57–13:58 UTC are recorded with links and timestamps in stock.csv. [C25768](https://jlcpcb.com/partdetail/C25768) showed 1,457,270 overseas stock and 1,234,149 available, against 20 required including the catalog minimum. The EasyEDA library search displayed zero JLCPCB inventory for this part. The direct SMT catalog is the source used here. U8 C919459 showed 1,765 in stock and 348 available against 6 required. No allocation was reserved.

Estimated SMT parts only at observed initial unit prices are USD 28.3608 per board, USD 141.8040 for five, or USD 149.5213 using the larger of each placement minimum and five boards plus catalog loss. Excludes manual parts, PCB, POFV, setup, assembly, freight and taxes. Only bom_jlc_smt_only.csv and smt-cpl.csv represent the fitted SMT population. Full cpl.csv includes manual and optical references. RT1 and the recommended BT1 cell are listed in manual-bom.csv.

Owner firmware requirements are recorded in interface-contract.json. Set ICHG to 1.0 A by default, allow at most 1.5 A only in a cool room, prohibit 2.0 A charging and require cutoff at RT1 TS-WARM. Enable ESP32-S3 Octal PSRAM ECC for the 85 °C target. Use ILI9488 SPI2 at 10 MHz for bring-up and at most 20 MHz. Firmware implementation and bench verification remain separate. Impedance figures of 90.1 Ω and 88.5 Ω are owner estimates. No new impedance solve or physical test was performed.

## Outstanding review

- F1 retains the approved custom 1812 footprint. The sole native ERC warning remains. Zero warnings cannot be signed off.
- The independent sidecar reported three layout errors and a feature-count warning. The C8/C50 courtyard check used pad extents as a proxy. Their 5V_LCD pad 1 copper and stencil apertures touch at the corner, with about 0.000002 mm² calculated overlap. Both silkscreen layers extend beyond the board. These findings are present in both the tuned and new Gerbers. Review stencil separation and legend clipping before fabrication. See dfm.log and sidecar.json. The SMT-only sidecar input omitted fiducials, test points and mounting holes. The complete board has FID1–3, TP1–2 and four M3 holes.
- Existing Top and Bottom legends say “CR1220 ONLY”. Resolve that conflict with the owner’s manual BR1220 recommendation before fitting. The CR1220-A1 holder and legends remain unchanged. [Panasonic BR1220 data](https://api.pim.na.industrial.panasonic.com/file_stream/main/fileversion/246914) lists 85 °C maximum and requests consultation above 80 °C.
- Owner visual approval, U2/U6 POFV and F1 stencil confirmation remain open. Retain all bench gates in the contract. The artifact manifest covers all candidate files except itself.

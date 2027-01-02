# RaceBox Phase 5.6 independent audit · 2 January 2027

**Owner review pending.** This export supersedes [3e71089](../pcb1-phase5.6-20270102/). Do not order. POFV, F1 stencil approval, enclosure, RF and bench checks remain open.

[Top](top.png) · [Bottom](bottom.png) · [Cold canvas](canvas.png) · [U1 and LEDs](U1-LED.png) · [U1 underside](U1-bottom.png) · [C16](C16-silk.png) · [LED margin](LED1-margin.png) · [Assembly BOM](bom_jlc_smt_only.csv) · [Assembly CPL](smt-cpl.csv)

## Findings from source records

Measurements below come from the EasyEDA documents and fabrication exports. Package clearance uses the owner’s antenna rectangle and the OPSCO SK6812MINI-012 Rev B/0 mechanical drawing, page 4. Physical placement tolerance is excluded.

| Claim in 3e71089 | Independent verdict and revised result |
|---|---|
| 55 files verified, release target updated | Pass. All 55 lengths and SHA-256 values matched the Git blobs and working files. The bundled contract matched the main contract. Both HEAD and remote main started at 3e71089fe622812ad3dbbefb1e34c76c8f153c36. The initial make check exited 0. The Python checker's standalone default still targeted Phase 5.5. It now follows the contract. |
| Board matched release | Pass. All 11 primitive snapshots matched live reads before editing. All 20 members of a new Gerber ZIP matched after normalizing export timestamps and resolving aperture references. |
| R9/R10 fully mirrored | Partial. BOM and assembly CPL were correct. Schematic and PCB device IDs and raw CPL still specified 0402WGF4701TCE. The [import preview](device-diff.png) shows the exact two replacements. The reopened schematic and PCB now use R46's device UUID, 0402WGF2201TCE and C25879. Native and assembly rows agree without overrides. The grouped BOM has three 2.2 kΩ parts. SMT has 57 distinct parts and 146 Top placements. |
| DRC, ERC and parity | Pass on input and reopened output. DRC 0/0, ERC 0 errors and only [F1 ATTRMATCHCODE](erc-detail.json), 489 matching pins across 93 nets, zero ratlines. The electrical checks alone missed the old Device mismatch. |
| LED placement and clearance | Pass. Measured X 62/69/76/83/90 mm, pitch 7.00 mm, center 76 mm, Y 63.27 mm and 270°. Minimum GTL pad X 60.67497 mm gives 17.17497 mm. Estimated body gap 16.75 mm nominal or 16.70 mm at 3.60 mm maximum width. |
| Antenna, U1 and routed outline | Pass. Each of GTL, G1, G2 and GBL measures 15.50254 mm left and 15.07254 mm right in the antenna Y projection. Both contract keepouts and the antenna have zero copper area. Zero FR-4 under antenna. The lateral rule excludes the module base. The nearest copper in any direction is 0.76527 mm. U1 remains at nominal (34.5, 52.5) mm, Bottom 180°. GKO unchanged at 132 × 68 mm with X 24.5–44.5, Y 62.3–68 notch and R1.35 fillets. |
| C16 silk fixed | Partial. Measured anchor (112.95, 34.45) mm, −90°. Zero pad intersections, but 0.002453 mm² of outline overlap. C25 text also crossed the C16 mask opening. C16 moved 0.19 mm left. C25, TP1 and D14–D19 were refitted. All nine clear GTS, footprint strokes, nearby text and via holes. See [measurements](silk.log). |
| Power polygons | Counts correct. 30 → 31 solid fills. LED_5V_LCD_BUS is a descriptive label for L1 5V_LCD fill 97005e12ab73b491. Its 0.52 mm rectangle overlapped the 0.55 mm track. The revised 0.70 mm polygon has 45° corner cuts. The other 30 fills, including VBUS, 3V3_SYS and VBAT_PROT, are unchanged. Static fills export directly. All four GND pours were rebuilt and reopened. |
| 71 chamfers and 104 retained bends | Count confirmed, exemption claims overstated. Matching the two moved LED-area corners plus 69 fixed locations confirms 71 chamfers. All eight called congested and 60 of 65 called anchored were cleared. The five retained anchors belong to the GNSS launch or bias circuit. Only six of the original 15 stub-class bends had a short leg ending near a pad center. The other nine qualified by length alone. All 11 USB/RF-class bends were USB. The five F1/U6-class corners were near U6. Two remain at EP returns. |
| Locked geometry and parts | USB and GNSS RF track records exactly match. Measured coupled width 0.160 mm, gap 0.22001 mm, summed length skew 0.0000254 mm. J1 escapes measure 0.15001 mm. R41/R42/R43 remain 18/300/300 Ω. F1, U6 EP vias, U5 LSM6DSV32XTR, pads, net rules and the outline are preserved. No teardrops added. |

## Bend audit

Values in each series are Phase 5.5 I²C / 3e71089 / revised. The report counts pairs of same-net, same-layer endpoints grouped on a 0.005 mm grid. A two-leg node is a bend. Nodes with more legs are branches, with each orthogonal pair counted separately. The comparison window is 85–95° inclusive. Segment bearings use multiples of 45° with 0.5° tolerance.

| Layer | Tracks | Off-axis | Two-leg bends | Branch pairs |
|---|---:|---:|---:|---:|
| Top | 1117 / 1163 / 1249 | 36 / 36 / 1 | 115 / 66 / 7 | 97 / 95 / 104 |
| G1 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| G2 | 373 / 381 / 396 | 1 / 1 / 0 | 23 / 14 / 1 | 30 / 28 / 26 |
| Bottom | 285 / 299 / 310 | 2 / 2 / 0 | 37 / 24 / 11 | 42 / 42 / 42 |
| **Total** | **1775 / 1843 / 1955** | **39 / 39 / 1** | **175 / 104 / 19** | **169 / 165 / 172** |

Of the 85 additional bends cleared, 76 match replacement diagonals on both original rays. Nine were rerouted or simplified. Of the 19 protected bends, 18 are exactly perpendicular within 10⁻⁷ degrees. GNSS_BIAS_OUT is 90.01203°. The only off-axis segment at the stated tolerance is GNSS_RF_ANT on Top at −134.45448°. With a strict 10⁻⁷° bearing tolerance, 281 / 297 / 267 segments differ from exact octilinear bearings, including coordinate rounding. A finer 0.0001 mm grid splits two final three-or-more-leg junctions into apparent bends at (72.900,34.580) and (62.458,35.750) mm. The other legs terminate within 0.0001 mm.

| Protected net | Top | G2 | Bottom | Reason |
|---|---:|---:|---:|---|
| USB_DM | 2 | 0 | 2 | J1 escape and coupled path |
| USB_DP | 1 | 0 | 6 | J1 escape and skew geometry |
| GND | 2 | 0 | 3 | J2 launch returns |
| GNSS_BIAS_OUT | 1 | 0 | 0 | C21 bias connection at RF launch |
| GND | 1 | 1 | 0 | U6 EP return vias |

[Input bends](in-bends.csv) · [Reopened bends](after-bends.csv) · [All final segments](after-segments.csv) · [Short pad entries](after-short-entries.csv) · [Phase 5.5 bends](old-bends.csv). Categories in the inventories reproduce the original geometric classifier. Protected locations above take precedence. Counts of sub-0.5 mm horizontal or vertical pad entries are 69 / 74 / 76. These use a same-net pad center within 0.12 mm on either end. None of the 19 final bends depends on this exception. Branch pairs remain visible in the inventories.

## Verification and limits

- [Independent copper connectivity](connectivity.log) mapped 499 netted pads and 385 vias to 93 nets. No shorts, splits or unassigned copper islands after excluding unnetted pad features. Each fill is covered by one connected region of its own net. All 131 ground vias are unchanged. [Nearest-ground distances](nearest-return.csv) are geometric measurements for every other via. The design has no specified maximum distance for this check.
- [Pin and USB checks](verify.log) include the probe mapping. A modeled G2 coverage residual of about 6.5 × 10⁻¹⁰ mm² on DM lies below the 10⁻⁸ mm² geometry tolerance. [Mask and paste XOR](protected.log) measured zero area change. [C8/C50 web](usb.log) remains 0.15238 mm.
- [Live sidecar](sidecar-live.json) passed with zero fitted BOM stock or value mismatch diagnostics. Its initial 14 bounding-box flags came from rotating already oriented pad extents a second time. The corrected input uses absolute pad bounds and includes measured fiducials, holes and test points. These bounds cannot certify mechanical body clearance. Prices and stock CSVs preserve the prior dated snapshot.
- [Journal](journal.jsonl) includes intermediate trials. After EasyEDA split traces during editing, remaining edits were reconciled by reading live geometry. Both saved documents were closed through the GUI, null document focus was verified, and PCB1 and the schematic were reopened for export.
- [SHA-256 manifest](manifest.json) covers all other files. Run make check at repository root. Additional audits use Python with gerbonara and Shapely. Run angles.py with arguments . after in this folder to regenerate the final inventories.

# RaceBox Phase 5.6 — Freeze Package (2027-01-02)

**Fabrication on hold** pending owner visual sign-off, POFV confirmation on `U2`/`U6`, F1 stencil review, and bench qualification. **No JLCPCB order has been placed.**

[Top](top.png) · [Bottom](bottom.png) · [Canvas](canvas.png) · [U1 & LED row](U1-LED.png) · [LED1 margin](LED1-margin.png) · [C8/C50](C8-C50.png) · [C16 silk](C16-silk.png) · [DRC](drc.json) · [ERC](erc.json)

## Gate Summary (Measured Cold-Reopened)

| Check | Measured Result |
|---|---|
| Native PCB DRC | `0` errors / `0` warnings (`passed: true`) |
| Native Schematic ERC | `0` errors / `1` warning (`ATTRMATCHCODE` on approved custom F1 footprint) |
| Netlist Parity (`schematic.asc` / `pcb.asc` / flying-probe) | `489/489` pins / `93` nets (`0` differences) |
| Independent Gerber Connectivity (`connectivity.py`) | `499` pads + `385` vias mapped to `93` nets (`0` shorts, `0` splits) |
| Ratlines | `0` |
| Copper Pours | `4/4` present (`GND_TOP`, `GND_IN1`, `GND_IN2`, `GND_BOT`) |
| LED1–LED5 Placement | `X = 62.0 / 69.0 / 76.0 / 83.0 / 90.0 mm`, `Y = 63.27 mm`, pitch `7.00 mm`, `270°` |
| LED1 Pad Clearance (GTL Gerber) | `17.17497 mm` (`>= 15.0 mm`) |
| LED1 Body Clearance (Nominal / Max Width) | `16.75 mm` / `16.70 mm` (`>= 15.0 mm`) |
| Antenna Copper Clearance (GTL / G1 / G2 / GBL) | Feed −X `15.502540 mm`, Open +X `15.072540 mm` (`>= 15.0 mm`) |
| Copper / FR-4 under U1 Antenna | `0.000000 mm²` copper (all 4 layers) / `0.0 mm²` FR-4 (cutout `X 24.5–44.5, Y 62.3–68.0, R1.35`) |
| C16 Silkscreen Label | Nudged `(115.968, 33.777)` -> `(112.95, 34.45) mm` rot `-90°`; `0` pad overlaps on C16 label in GTO |
| Power Polygons (`Fill`) / GND Pours | `30` -> `31` fills (`LED_5V_LCD_BUS` added on L1 `5V_LCD`); `4/4` GND pours; `0.0 mm²` in antenna keepout/cutout |
| 45° Routing Audit (deg-2 `90°` bends) | `175` -> `104` (`71` chamfered; remaining: `11` protected USB/RF, `5` F1/U6, `65` pad/via-anchored, `15` pad stubs `<0.5 mm`, `8` congested) |
| R9/R10 Metadata Sync | `2.2 kΩ`, `0402WGF2201TCE`, `C25879` merged with `R46` (qty `3`); `57` unique SMT parts / `146` SMT placements |

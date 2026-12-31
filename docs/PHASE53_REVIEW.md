# RaceBox DIY • first-spin review • 2026-12-30

**Fabrication hold.** The owner approved publishing Phase 5.3 to GitHub. Bench qualification remains open. No fabrication order is authorized. Phase 5.3 identifies the new [review bundle](../hardware/output/archive/pcb1-phase5.3-review-20261230/). The EasyEDA project retains its Phase 5.2 WIP name. The older archive and stencil are superseded for this PCB.

Unless noted, counts, coordinates, identifiers and checks are measured from the editor, exports, catalog or cited specification tables. Circuit scenarios, currents and costs are estimates. No hardware measurements were made.

## Persistence and copper

Project 4208571c8bd9425db59c62cdd44b830c, PCB e28c279a3001edce, 132 × 68 mm, four ground pours. Baseline make check exit 0 and native ERC/DRC 0/0. Journal (local `hardware/phase53/journal.jsonl`) records schematic edits, import, copper edits, GUI Ctrl+S and cold project switch away and back. The initial 2.8 mm strap exceeded the 100 mil rule. Reduced to 2.5 mm and removed a residual ground stub. Rebuilt pours and checked again. After reopening, native ERC and DRC each returned zero errors and warnings. Final make check exit 0 with 14 hashes. Its listener probe is separate from the editor checks. EasyEDA issued a PADS naming warning on export. Both exports match all 467 assigned pins in the live PCB, with 93 distinct nets and no flying-probe splits or missing pads.

- [Top](../hardware/output/archive/pcb1-phase5.3-review-20261230/canvas.png) · [Bottom](../hardware/output/archive/pcb1-phase5.3-review-20261230/bottom.png) · Battery sheet (local `hardware/phase53/battery-sheet.png`) · GNSS sheet (local `hardware/phase53/gnss-sheet.png`)
- Gerber checks (local `hardware/phase53/measurements.txt`) show zero non-EP SMT via overlaps by via OD against pad boxes. Only U2.25 and U6.15 overlap. Both Bottom USB conductors have zero non-GND Inner2 crossings and zero uncovered area outside their signal-via exclusions. CAD length difference 0.0000254 mm. This measures geometry only.
- Removed U9, Q1, Q6, Q7, R3, R8, C18 and the now unused R49/R50. J5.2, Q5.2 and R28.2 connect directly to GND. Bottom J5.2 has a 2.5 mm strap and six GND vias outside the pad, 0.305 mm drill and 0.610 mm OD, at X 107.4/108.4 and Y 22.2/23.2/24.2 mm. Gerber polygons confirm common copper on Bottom and each inner layer. Estimated equal current sharing at the owner's 3.5 A target gives 0.58 A per via. Verify plating, temperature rise, contact drop and fault clearing before assigning a current rating.

## Reverse insertion

Reopened pin names (local `hardware/phase53/battery-sheet.json`) and netlists confirm common drains on Q2/Q3. Define F as BAT_FUSED and P as VBAT_PROT. All estimated voltages below use board GND. Q5 source and R28.2 are zero. R25 spans F to Q5 gate and R28 spans gate to ground. Thus Q5 VGS ≈ F × 100k/(10k + 100k). D2 cathode is Q5 drain. D2 anode is the shared PMOS gate G. R24 pulls G to P through 100 kΩ.

| Estimated state | F / P (V) | Q5 gate (V) | D2 K / A (V) | Q2 / Q3 VGS (V) |
|---|---|---|---|---|
| Normal, light load | 3.600 / 3.600 | +3.273 | ≈0 / 0.200 | −3.400 / −3.400 |
| Reversed, no USB, discharged rail | −4.200 / 0 | −3.818 | floating / ≈0 | +4.200 / ≈0 |
| Reversed, USB, assumed BAT regulation | −4.200 / 4.208 | −3.818 | floating / ≈4.208 | +8.408 / ≈0 |

Normal assumes 0.20 V across [D2](../hardware/datasheets/pdf/C22629_BAT54WS_L9.pdf) at about 34 µA. Q5 pulls low and Q3's body diode can start the rail. At 4.2 V normal the corresponding gate drive is about −4.0 V on each PMOS. In reverse Q5 is off. Its drain has no defined DC bias without leakage or stored charge. D2 can charge it toward G. The divider still draws about 38 µA from a reversed cell. The USB example assumes steady regulation. BAT may cycle with the cell disconnected.

The ideal cases stay within the [AO3401A](https://www.aosmd.com/res/datasheets/AO3401A.pdf) and [AO3400A](https://www.aosmd.com/res/datasheets/AO3400A.pdf) ±12 V gate ratings. **Q3 must block charger current** because the Q2 body diode conducts from the common drains toward negative F. Every 1 µA sunk from G drops it 0.1 V below P. At 5 µA, Q3 VGS reaches −0.5 V, the low magnitude end of its threshold range. This is sensitivity analysis, not a prediction of Q5 leakage under reverse bias. A fast P rise or residual gate charge also defeats the steady-state assumption. Scope both VGS values, D2 ends, F, P and bidirectional current over temperature, insertion, retained charge, USB hot plug and removal with a current-limited simulator. Do not reverse a live Li-ion cell.

[PTC specification](../hardware/datasheets/pdf/C20815_SMD1812P350TF.pdf) gives 3.5 A hold, 6 A trip, 6 V maximum and 35 A maximum fault current. Do not rely on F1 to interrupt the combined charger and reversed-cell potential if isolation fails. Confirm protected cell fault limits and fit in the [holder](../hardware/datasheets/pdf/C20606791_BH-21700-B1BJ001.pdf). Use only a protected cell. Verify RT1 cell coupling and JEITA limits before charging. MAX17048 monitoring and [BQ25601 ship mode](https://www.ti.com/lit/ds/symlink/bq25601.pdf) depend on firmware and leave battery-side loads connected. Verify undervoltage shutdown, sleep drain and recovery independently.

## Backup and antenna

[PANJIT Rev.05](https://www.panjit.com.tw/upload/datasheet/BAS116WS.pdf) pages 1–2 and live pin names (local `hardware/phase53/gnss-sheet.json`) confirm C391389 BAS116WS_R1_00001 SOD-323, banded 1 K to BCKP_BLOCK/D3.2 and 2 A to BCKP_LIMIT/R46.1. Reverse current at 75 V is 2 nA typical and 5 nA maximum at 25 °C, 80 nA maximum at 150 °C. Exported pads are 1.00 × 0.75 mm at 2.345 mm pitch, K at X 65.6725 and A at 63.3275 mm, Y 45 mm. Keep BT1 empty pending cold backup voltage and reverse leakage tests.

U11.5 remains tied to IN. The dedicated trace wraps around the device and a resistor would require a new ground route near the bias network. [TI SLVS841G](https://www.ti.com/lit/ds/symlink/tps2553.pdf) lists 50/75/100 mA versus 110/130/150 mA with 210 kΩ. The owner's 40 mA maximum leaves 10 mA minimum steady margin. Scope QU1712B startup and load release.

## Assembly estimate

[Catalog snapshot](../hardware/output/archive/pcb1-phase5.3-review-20261230/stock.csv) measured 17:59:31–18:00:10 UTC. All 57 SMT rows plus manual RT1 matched their MPNs and showed positive stock. [D9](https://jlcpcb.com/partdetail/C391389) showed 2,561. No allocation guaranteed. 143 total components, 135 Top SMT placements. Estimated USD 27.9687 per board at five-board pricing or USD 147.65 total including listed loss and placement minimums. Excludes manual items, fabrication, assembly, shipping and taxes.

The recorded `make check` used the local Phase 5.3 Makefile and hardware/check_contract.py updates. This artifact-only commit retains the Phase 4.3 default target and older BOM rules, so a clean checkout fails that check. With the local review workspace available, in hardware/phase53 run python3 verify.py with gerbonara and Shapely installed. Run bash refresh-stock.sh NEW_DIRECTORY for a separate dated price and stock snapshot.

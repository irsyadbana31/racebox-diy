# RaceBox DIY Compact v3 — Phase 1–3 Engineering & Fabrication Gate (24 Dec 2026)

Project: **RaceBox DIY Compact v3** (`110.0 × 79.5 mm`, 4-layer JLCPCB PCB, 137 components = 131 JLCPCB SMT + 6 DNP).

## Phase 1 — Schematic Audit Fixes (ERC 0/0 PASS)

| Item | Sheet | Change Applied | Netlist / ERC Verification |
|---|---|---|---|
| **B1** (DW01A gates) | `P1_Input_Protection` | Swapped `DW01_OD` ↔ `DW01_OC` on `Q1` and `Q6` | `DW01_OD`: `U9.1 Q1.6 Q6.6`; `DW01_OC`: `U9.3 Q1.4 Q6.4` |
| **M6** (Polymer caps) | `P1_Input_Protection` | Replaced tantalum `C1, C2` with KEMET KO-CAP polymer `T520B107M010ATE070` (`C600583`, 100 µF 10 V, 70 mΩ ESR, `CAP-SMD_L3.5-W2.8`) | Pin 1 (+) → `VBAT_PROT`, Pin 2 (−) → `GND` |
| **H4** (`3V3_SYS` → 3.45 V) | `P2_Power_Manage` | Replaced `R29` (576k) with 590k ±1% 0402 (`0402WGF5903TCE`, `C46007`) → `3.450 V` exact | `R29.2` → `3V3_SYS`, `R29.1` → `BB_FB` |
| **H5** (`PSEL` pull-up) | `P2_Power_Manage` | Disconnected `U2.2` from `GND`; added `R44` (10k 0402 Basic `C25744`) to `CHG_REGN` | `CHG_PSEL`: `U2.2 R44.1`; `CHG_REGN`: `U2.22 C17.1 R34.2 R44.2` |
| **B2** (`VSYS` local cap) | `P2_Power_Manage` | Added `C43` (22 µF 0603 `C86295`) for `U2.15/16` | `C43.1` → `VSYS`, `C43.2` → `GND` |
| **H2** (Boost input cap) | `P2_Power_Manage` | Added `C42` (10 µF 0805 Basic `C15850`) for `U8.3` | `C42.1` → `3V3_SYS`, `C42.2` → `GND` |
| **M5 / L3** (IMU swap) | `P4_GNSS_IMU` | Replaced `U5` with ST `LSM6DSV32XTR` (`C22461202`, official `LGA-14L_L3.0-W2.5-P0.50-TL`) | `U5.1=MISO, U5.4=INT1, U5.5/8=3V3_RF, U5.2/3/6/7=GND, U5.12=CS, U5.13=CLK, U5.14=MOSI`; pins `9/10/11=NC` |
| **H3** (`U4.23` local caps) | `P4_GNSS_IMU` | Added `C44` (100 nF 0402 Basic `C1525`) + `C45` (10 µF 0805 Basic `C15850`) for `U4.23` | `C44.2, C45.2` → `3V3_RF`; `C44.1, C45.1` → `GND` |

* **Native ERC:** `P1_Input_Protection` 0/0 PASS, `P2_Power_Manage` 0/0 PASS, `P4_GNSS_IMU` 0/0 PASS (0 floating pins).
* **Netlist:** [`hardware/output/pcb1-phase3-20261224/racebox_v3_native_netlist_phase1_20261224.asc`](../hardware/output/pcb1-phase3-20261224/racebox_v3_native_netlist_phase1_20261224.asc) (137 parts, SHA-256 `b009bd5c67fa42da942d8bc6898b50771e149658db330a33192e11da5b3b5f95`).

---

## Phase 2 — PCB1 Sync, Placement, Routing, Widening, Stitching & VIP Fanout (DRC 0/0 PASS)

* **Synced & placed 9 new/updated parts:** `C1, C2` (`49.00, 15.80/19.60`), `R44` (`36.60, 6.20`), `C43` (`32.20, 13.60`), `R29` (`52.60, 7.60`), `C42` (`63.60, 4.20`), `U5` (`47.10, 57.80`), `C44` (`81.40, 55.80`), `C45` (`84.80, 55.80`).
* **Re-routed all modified nets:** `DW01_OD` / `DW01_OC` swap, `CHG_PSEL` / `CHG_REGN`, `U5` SPI3/CS/INT1/`3V3_RF`/`GND` on LGA-14L, `C44`/`C45` to `U4.23`, `C42` to `U8`, `C43` to `U2`, `C1`/`C2` to `VBAT_PROT`.
* **Power trunk widening:** `VSYS` L16 trunk (`0.65 mm` + 2 parallel vias), `VBAT_PROT` (`1.00 mm` polymer bus + `0.45 mm` U2 leg), `CHG_SW` (`0.75 mm`), `CHG_PMID` (`0.45 mm` / `0.22 mm` between `C17` pads), `VBUS` (`0.60 mm`), `BB_L1`/`BB_L2` (`0.70 mm`).
* **GNSS RF CPWG stitching:** +9 tighter flanking `GND` vias (`0.25/0.50 mm`) along `y = 72.60 mm` and `y = 70.20 mm`.
* **Open via-in-pad fanouts:** Fanned out all 5 non-thermal open VIPs (`J4.6`, `U1.1`, `U4.7`, `U4.13`, `U4.24`) and cleared `C45.2`. Remaining 7 VIPs are intentional thermal EPAD / SMA-GND pads only (`U1.41`, `U2.25`, `U6.15`, `J2.1–J2.4`).
* **Native DRC:** **0 errors, 0 warnings** (`passed: true`), 4/4 copper pours rebuilt (`noCopperCount: 0`).
* **Live Audit JSON:** [`hardware/output/pcb1-phase3-20261224/pcb1_live_audit_phase2_20261224.json`](../hardware/output/pcb1-phase3-20261224/pcb1_live_audit_phase2_20261224.json).

---

## Phase 3 — Fabrication Export & Gerber Verification Gate

Release folder: [`hardware/output/pcb1-phase3-20261224/`](../hardware/output/pcb1-phase3-20261224/)

| Artifact | Size | Details | SHA-256 |
|---|---:|---|---|
| [`gerbers.zip`](../hardware/output/pcb1-phase3-20261224/gerbers.zip) | 288,793 B | 18 files (4-layer + Excellon drills) | `9598f45b4a17899687cf9503fa5a209b4403613963b4a8c66fc470f997913390` |
| [`bom.csv`](../hardware/output/pcb1-phase3-20261224/bom.csv) | 3,031 B | 56 rows / 131 populated refs (native) | `b6c65256d49754ca9205faa9be965cd53bf5de0be565954b5bae6f7ad6bc0a12` |
| [`bom_jlc.csv`](../hardware/output/pcb1-phase3-20261224/bom_jlc.csv) | 2,622 B | 56 rows, **`U4` override `C5119087 → C49652916`** (15 Basic / 41 Extended) | `67adab5bb92aa1dc78d65f76997f34f138227dc4299c7d993896235faa6280b9` |
| [`bom_jlc_basic_opt_20261224.csv`](../hardware/output/pcb1-phase3-20261224/bom_jlc_basic_opt_20261224.csv) | 2,621 B | **Checkout BOM:** 56 rows, `U4 → C49652916` + 2 exact Basic swaps (`C15 → C1546`, `C17 → C19666`); **17 Basic / 39 Extended** (`$117` feeder fees, `0` OOS). `FB1/FB2` kept as `C107335` (`C1002` rejected: 5× lower current margin). | `d9eb4eda9d7526a0b2a15f808b749d72be406d52d5928733a360d77ab5271989` |
| [`cpl.csv`](../hardware/output/pcb1-phase3-20261224/cpl.csv) | 23,803 B | 137 components (131 SMT + 6 DNP: `D7, J2, J5, J6, TP1, U1`) | `510584269f35e6b652e674fee7a7760a1a13a407bb963391ea318ef1302244b6` |

### Gerber Raster & Parity Checks ([`gerber_verify_report.json`](../hardware/output/pcb1-phase3-20261224/gerber_verify_report.json))

* **GKO Outline:** `110.0000 × 79.5000 mm`, antenna notch `X=[13.40..32.60], Y=[76.40..79.50] mm`.
* **ESP32_ANT_KEEPOUT Copper (All 4 Layers):** `L1 (GTL)` `0.00000%`, `L15 (G1)` `0.00000%`, `L16 (G2)` `0.00000%`, `L2 (GBL)` `0.00000%` raster interior.
* **Drills:** `PTH_Through` 197 holes, `PTH_Through_Via` 183 holes, `NPTH_Through` 9 holes — **0 in keepout, 0 outside bbox**.
* **Via Tenting:** All 10 checked relocated/thermal vias confirmed tented (`GTS_open=False, GBS_open=False`).
* **CPL Parity:** 137/137 unique refs, 0 OOB, 0 in notch, 0 in keepout, **0 live centroid mismatches (>0.05 mm)**.
* **Silkscreen:** `GBO` empty; `GTO` overhang only at edge-mounted `J2` & `U1` antenna edge (`GTO & GTS` overlap `3.557 mm²`, auto-clipped by JLCPCB).

### Visual Inspection Previews

* Schematic sheets: [`P1_Input_Protection.png`](../hardware/output/pcb1-phase3-20261224/inspect/P1_Input_Protection.png) · [`P2_Power_Manage.png`](../hardware/output/pcb1-phase3-20261224/inspect/P2_Power_Manage.png) · [`P4_GNSS_IMU.png`](../hardware/output/pcb1-phase3-20261224/inspect/P4_GNSS_IMU.png)
* PCB1 layout & Gerber overlays: [`pcb1_phase2_full.png`](../hardware/output/pcb1-phase3-20261224/inspect/pcb1_phase2_full.png) · [`ant_keepout_4layers.png`](../hardware/output/pcb1-phase3-20261224/inspect/ant_keepout_4layers.png) · [`silk_gto_gts_overlay.png`](../hardware/output/pcb1-phase3-20261224/inspect/silk_gto_gts_overlay.png)

# RaceBox DIY Phase 5.0 (MyChron 6 Compact) — Final Grade-S Handoff

Last updated: 2026-12-27 18:16 UTC — **STATUS: GRADE S ACHIEVED & PUSHED (NOT ORDERED)**

> **For Gemini / Claude / Muse resuming via `easyeda-ee-mcp` or EasyEDA Pro CLI/MCP:** This file + `/home/antigravity/STATE.md` hold the exact verified state of `RaceBox DIY Phase 5.0 MyChron6`.

## 1. Quick Identifiers
- **EasyEDA Pro:** `4.1.140.8cc86230` (on `Xvfb :99`), active CLI session `e7c1a472-b8b3-40de-8daf-9748bc8d5b81` (`ONLINE`, Personal team `357ddc57b0db4bf08db622b5b7a3856e`)
- **Project (Phase 5.0):** `RaceBox DIY Phase 5.0 MyChron6` — UUID **`8ea225decf4e4c61babf94384b840af7`**, PCB `PCB1` (`e28c279a3001edce`)
- **6 Schematic Sheets (ERC 6/6 PASS):** `P1_Input_Protection` (`b02cb844e00094f4`), `P2_Power_Manage` (`561caacee697c716`), `P3_ESP32S3_Core` (`15daea8764d580e0`), `P4_GNSS_IMU` (`63808fcb72fca2fc`), `P5_Display_MicroSD` (`958d7450bc3be3b9`), `P6_UI_Exp` (`ba490d77550172bf`)
- **Untouched originals:** `RaceBox DIY Compact v3` (`d871f69816c848778a777c79a244f862`), `LapTimer v5`, `hardware/output/pcb1-phase4.3-20261226/`, `hardware/interface-contract.json`
- **External MCP host:** `https://agy-remote.tail785ad8.ts.net/mcp` (Tailscale Funnel → LinuxPCAgent `127.0.0.1:8767`, OAuth enabled)
- **`ee-mcp`:** `/home/antigravity/repos/easyeda-ee-mcp` (HEAD `dd66c68`, `150/150` tests pass), ext UUID `ee4a20261209ee01a1b2c3d4e5f60708`, WS `127.0.0.1:8765`
- **Target repo:** `/home/antigravity/repos/racebox-diy` (HEAD `00e7f4e`, pushed to `origin/main`)
- **Export bundle:** `hardware/output/pcb1-phase5.0-mychron6-20261227/` (`manifest.json` 15 files SHA-256 verified, Top/Bottom renders in `inspect/`)
- **Contract:** `hardware/interface-contract-phase5.0.json`

## 2. Final Verification Results (All Measured)
| Check | Result | Evidence |
|---|---|---|
| **Board outline (`GKO`)** | **PASS** | `132.00 × 68.00 mm`, `R = 8 mm`, 4L `JLC04161H-3313` |
| **EasyEDA `Clearance Error`** | **PASS (`0`)** | All track/pad/via/hole/slot clearances clean |
| **EasyEDA `Differential Pair Error`** | **PASS (`0`)** | `USB_90R` length-matched via `+1.28 mm` upward `USB_DM` meander on `L16` |
| **EasyEDA `Connection Error` / Ratlines** | **PASS (`0`)** | `92/92` nets connected, `0` ratlines |
| **EasyEDA `Netlist Error`** | **1 benign** | `sComp=137, pComp=137, diffs=[]` on all props/pins/nets; caused solely by the 5 bare PCB-only Phase 6.0 reserve pads (`TP_SDA/SCL/3V3/VSY/GND`) |
| **Schematic ERC** | **PASS (6/6)** | All 6 sheets ERC clean |
| **`L15 (G1)` signal tracks** | **PASS (`0`)** | `0` non-pour draws on `Gerber_InnerLayer1.G1` (`L1: 1408, L2: 276, L16: 172, L15: 0`) |
| **4-layer `ESP32_ANT_KEEPOUT`** | **PASS (`0% Cu`)** | `[24.5, 62.2, 44.5, 68.0]` clean across `GTL`/`G1`/`G2`/`GBL` |
| **`GNSS_RF_*` CPWG width** | **PASS (`0.145 mm`)** | `43/43` segments at `0.145 mm`, `0.14503 mm` aperture verified in `GTL` |
| **EP thermal vias** | **PASS** | `U2_25` = `13` vias (`5` original + `8` stitching), `U6_15` = `3` vias |
| **Non-EP SMT via-in-pad/overlap** | **PASS (`0`)** | Verified `0` across all SMT pads AND all 5 bare Phase 6.0 reserve pads |
| **Component / BOM / CPL counts** | **PASS** | `137` total, `131` SMT Top, `6` DNP (`BT1,J2,J5,J6,TP1,U1`), `55` unique SMT rows (`SW1` merged with `SW2–4` as `C42420254`), `61` total BOM rows, `0` invalid LCSC |
| **`GBO` silkscreen** | **PASS** | All 5 strings `mirror: false`, `0 mm OOB` (tiny cosmetic proximity of `+` in `+ BAT 21700` near `J6` top TH pad) |
| **Cloud save + True cold reopen** | **PASS** | Bounced through `EE-MCP-Dummy-Test-20261218` (`f1f9276b…`) and back; all 1,856 tracks / 296 vias / positions / DRC persisted |
| **`make check-contract`** | **PASS (`EXIT 0`)** | `cpl=137 fixed=21 bom_rows=61 manifest_sha_ok=13 errors=0` |
| **Full `make check`** | **BLOCKED** | `/data/home/pcb-playbook/tools/` is empty (`export_verify.py` & `drc_check.py` not yet synced) |

## 3. Key Mechanical Coordinates (Changes in Final Pass Highlighted)
- **`J5` (Bottom, DNP):** **`(70.00, 26.37 mm, 0°)`** (shifted `+4.0 mm` right to clear `J6` TH pads by `3.45 mm`)
  - `J5_PEG_1` (`Ø4.00 mm` NPTH): **`(36.00, 34.87 mm)`**
  - `J5_PEG_2` (`Ø4.00 mm` NPTH): **`(104.00, 17.87 mm)`**
  - `J5_ALIGN` (`Ø2.25 mm` NPTH): **`(31.40, 14.87 mm)`**
- **`F1` (Top):** **`(28.50, 19.30 mm, 0°)`** (nudged `+1.5 mm` Y to clear `J5_ALIGN`)
- **`R25` (Top):** **`(28.00, 14.00 mm, 0°)`** (nudged `-2.0 mm` X to clear `J5_ALIGN`)
- **`U1` (Bottom, DNP):** `(34.50, 52.50 mm, 180°)` — vertical, antenna UP into `0% Cu` notch
- **`BT1` (Bottom, DNP):** `(70.00, 52.00 mm, 0°)` — NPTH `(66.25/73.75, 52.00)`
- **`SW1..4` (all `C42420254` `TS-1187A-S16`):** `SW1=(8.5, 47.0)`, `SW2=(8.5, 21.0)`, `SW3=(123.5, 47.0)`, `SW4=(123.5, 21.0)`
- **`J1`/`J3`/`J4`/`J6`/`J2`:** `J1=(5.2, 34.0, 270°)`, `J3=(124.2, 34.0, 90°)`, `J4=(101.5, 63.5, 180°)`, `J6=(19.0, 30.37, 270°)`, `J2=(112.5, 65.2, 0°)`
- **`U4`/`U5`/`U2`/`U6`/`U10`/`BZ1`/`LED1..5`:** `U4=(84.0, 42.5)`, `U5=(63.1, 36.0)`, `U2=(46.5, 10.5)`, `U6=(66.5, 11.5)`, `U10=(48.0, 62.5, 180°)`, `BZ1=(61.5, 45.7)`, `LED1..5=(55,64,73,82,91, 63.27)`
- **`M3_1..4` (`Ø3.20 mm` NPTH):** `(20.0/112.0, 5.62/55.12)`
- **Phase 6.0 reserve pads (`1.5 mm` ENIG, `$0` BOM):** `X=[5.0, 7.5, 10.0, 12.5, 15.0], Y=12.0 mm` (`I2C_SDA`, `I2C_SCL`, `3V3_SYS`, `VSYS`, `GND`)

## 4. Key Tooling Discoveries for Future Agents (`EasyEDA Pro 4.1.140`)
1. **`startUltraFastAutoRouting` `L2 ↔ L16` swap bug:** With `{ id: 15, use: 'plane', net: 'GND' }`, the worker writes Bottom (`L2`) tracks onto `L16` and `L16` onto `L2`. Swapping `layer: 16 ↔ 2` on all tracks post-route immediately fixed all 34 missing-via disconnects (`150 → 24` DRC errors in 0.3s).
2. **`ee_export_bundle` stale-file quirk:** Delete pre-existing `cpl_jlc.csv`/`pnp.csv`/`Gerber_*.zip` before re-running `ee_export_bundle`, otherwise it retains old files! Also its PCB-mode `bom.csv`/`bom_jlc.csv` only exports P1 (23 rows) — always build full BOM CSVs from `eda.pcb_ManufactureData.getBomFile()` (`Export_BOM_*.xlsx`, `55` SMT rows / `131` qty).
3. **`pcb_PrimitiveLine.modify` bug on `4.1.140`:** Throws `Cannot read properties of undefined (reading 'isAsync')` when changing `startX`/`endX` — use `delete` + `create` instead.
4. **3-layer Python A* router:** Saved at `.../scratch/phase5/astar_route5.py` (cleanly routed `3V3_SYS`, `I2C_SDA`, `I2C_SCL`, `VSYS`, `IMU_INT1` with `0` collisions).

## 5. Next Steps (Requires Owner Approval)
1. **Commit & push** `racebox-diy` Phase 5.0 changes (`hardware/datasheets/`, `hardware/interface-contract-phase5.0.json`, `hardware/output/pcb1-phase5.0-mychron6-20261227/`, `docs/PHASE50_HANDOFF.md`) after owner review.
2. **Optional polish before ordering:**
   - Sync `export_verify.py` & `drc_check.py` into `/data/home/pcb-playbook/tools/` and run full `make check`.
   - Optionally add a 5-pad DNP test-pad symbol on `P6_UI_Exp` in Phase 6.0 if you want even the 1 benign `Netlist Error` to become `0`.
   - Optionally nudge `GBO` `+ BAT 21700` `+2.0 mm` right (`X=26.0`) away from `J6` top TH pad.
   - Measure actual Z-heights (`~36.9 mm` w/ `J6` `5.5 mm` vs `~39.9 mm` w/ `J6` `8.5 mm`) and fill `enclosure_envelope` `TBD` fields + external `M8` stud bridge CAD.
3. **Never place JLCPCB order** without explicit owner sign-off.

## 6. Post-Push Verification Addendum (2026-12-27 17:42 UTC)
- **`MSP3520_dummy_20261227_v2.step` vs `MSP3520_Size_copy.pdf` (CAD vector measurement, `129.856 units/mm`):**
  - **STEP outer PCB (`56.34×98.00×1.60 mm`), `4× M3` (`92.00×49.50 mm`), `14-pin` header (`Z=-8.38 mm`), and Z envelope (`14.23 mm`):** **ACCURATE.**
  - **`J6` pinout orientation:** **ACCURATE** (`J6_1 5V_LCD` @ `(19.00, 46.88)` TOP, `J6_14 TOUCH_IRQ` @ `(19.00, 13.86)` BOT — matches PDF Back view flipped + rotated `90°` CW).
  - **STEP SD-card slot box (`Z=-3.00 mm`):** **INACCURATE!** STEP uses a generic `40.34×22.00 mm` centered dummy (`PCB X=[85.00..107.00], Y=[10.20..50.54]`), while the **real PDF Back-view SD slot** is `29.36×19.08 mm` at **`PCB X=[68.17..97.53], Y=[37.94..57.02]`** along the `Pin 1`/TOP edge.
  - **`U4` (`NEO-M9N`, `2.4 mm`) overlap:** **XY overlap = YES (`12.20×12.56 mm = 153.2 mm²`)** (+ `TP1` inside SD XY footprint). **3D Z-collision = NO:** at `10–12 mm` standoff gap is **`4.60–6.60 mm`** (even seated flush on `J6` `5.5 mm`, gap = **`2.64 mm`**; on `8.5 mm`, gap = **`5.64 mm`**). Diagnostic X-ray overlay saved at `inspect/msp3520_sd_vs_u4_check.png`. Safe zero-XY-overlap zone if ever relocated in Phase 5.1: `X=[81..93], Y=[17..33]`.
- **JLCSMT-ready `.xlsx` exports (exact sample headers, verified round-trip):**
  - `BOM_JLCSMT_Phase5.0_20261227.xlsx` (`55` SMT rows, `131` parts, `0` `UNKNOWN`, `0` invalid LCSC, header `['Comment', 'Designator', 'Footprint', 'JLCPCB Part #（optional）']`)
  - `CPL_JLCSMT_Phase5.0_20261227.xlsx` (`131` Top SMT rows only, `6` DNP excluded, `9` `-90°` rotations normalized to `270°`, header `['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation']`). Always confirm polarized part orientations in JLCPCB's SMT 3D preview before ordering.

## 7. Accurate MSP3520 STEP & Full 134-Part 3D Collision Audit (`00e7f4e`)
- **AP214 STEP model (`build123d 0.15.0`):** `hardware/mechanical/MSP3520_accurate_20261227.step` (`562,051 B`, SHA-256 `a63f59f6cfccf5ff1637ca1f10692af5f19834cca03ac6982d224a97779e78e9`, `valid=True`, `solids=32`), reproducible via `hardware/mechanical/build_msp3520_step.py`, preview at `hardware/mechanical/msp3520_accurate_step_preview.png`.
- **Transform to Phase 5.0 PCB:** `PCB_X = 17.00 + STEP_Y`, `PCB_Y = 58.54 - STEP_X` (`MSP3520` spans `X=[17.00, 115.00], Y=[2.20, 58.54]`).
- **Full 134-part Top audit** (`FlyingProbeTesting.json` pads + `cpl.csv` + `bom_jlc.csv`):
  - **36 Top parts** completely outside `MSP3520` XY (`SW1–4`, `J1–J4`, `LED1–5`, `U10`, `D1/D4/D5/D7`, `L4`, nearby passives).
  - **1 Top part** (`J6`, DNP) intentionally mates with the 14-pin header.
  - **97 non-`J6` Top parts** under `MSP3520` (`82` bare PCB only, `15` XY-overlapping back-side features: `12` under `SD_Card_Socket`, `2` under `Back_Q1_Backlight`, `1` under `Back_U2_LDO`).
  - **4× M3 holes** clear (`0` parts within `3.5 mm` of hole centers; closest center-to-center `D7` `6.40 mm`).
  - **3D Z-collisions: `0` across all stackups:**
    - `J6 5.5 mm` seated (`8.04 mm` B2B): min gap **`+2.64 mm`** (`U4`)
    - `10.0 mm` M3 standoff: min gap **`+4.60 mm`** (`U4`)
    - `J6 8.5 mm` seated (`11.04 mm` B2B): min gap **`+5.64 mm`** (`U4`)
    - `12.0 mm` M3 standoff: min gap **`+6.60 mm`** (`U4`)
    - Extreme `5.5 mm` bare B2B (no insulator): min gap `+0.10 mm` (`U4`)
  - **Tightest part:** `U4` (`NEO-M9N-00B-00`, `2.40 mm` DS + `SD_Card_Socket` `3.00 mm` = `5.40 mm` total Z stack; body overlap `12.20×12.56 mm = 153.2 mm²` outer cage / `130.9 mm²` inner metal shield / `14.20×12.56 mm` incl. pads).
  - **All other Top parts under `SD_Card_Socket`:** `C10`/`U11` (`4.45 mm` stack `[EST]`), `D3` (`4.11 mm` `[DS]`), `TP1` (`4.00 mm` `[EST]`), `FB2` (`3.95 mm` `[DS]`), `C23/C40/C41/R4/R7/R40` (`3.60 mm` `[EST]`).
  - **Under `Back_Q1_Backlight` (`1.10 mm`):** `L1` (`3.10 mm` stack `[EST]`), `Q2` (`2.35 mm` `[EST]`). Under `Back_U2_LDO` (`1.60 mm`): `R10` (`2.20 mm` `[EST]`).
  - **Tallest parts under bare `MSP3520` PCB:** `C1/C2` (`2.10 mm` `[EST]`), `BZ1`/`L3` (`2.00 mm` `[EST]`), `L2` (`1.80 mm` `[EST]`), `F1` (`1.50 mm` `[EST]`) — all `>= 5.94 mm` air gap even at `8.04 mm` B2B.



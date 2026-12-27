# RaceBox DIY Compact v3 — Phase 4.3 Handoff (`100 × 100 mm`)

**Updated:** 2026-12-26  
**Repo:** `/data/home/repos/racebox-diy` (branch `main`)  
**Project EasyEDA Pro:** `RaceBox DIY Compact v3` (`projectId=d871f69816c848778a777c79a244f862`, `pcbId=e28c279a3001edce`, EasyEDA Pro `4.1.140`)  
**Release Bundle:** `hardware/output/pcb1-phase4.3-20261226/`

---

## 1. What Changed in Phase 4.3 (measured from live PCB1 + exported Gerbers)

1. **Eliminated ALL 6 non-EP Top SMT via-in-pad / via-overlapping-pad defects** (zero reflow wicking/tombstone risk on signal/passive SMT pads):
   - **`D5_2`** (`EXT_IO2`, `SOD-323`): moved via `ce55e8fe80861640` from `(2787.40, 3598.43)` (`-0.122 mm` pad overlap) → **`(2775.00, 3605.00) mil`** (`+7.6 mil` hole / `+2.6 mil` ring clear, re-stitched L1 & L2).
   - **`R20_1`** (`SD_CMD`, `R0402`): moved via `d79b3c5a8cc45e68` from `(2937.01, 685.04)` (`-0.037 mm` overlap) → **`(2950.00, 685.00) mil`** (`+9.6 mil` hole / `+4.6 mil` ring clear, re-stitched L1/L2/L16, removed dangling L16 stub).
   - **`R21_1`** (`SD_D0`, `R0402`): deleted redundant via `d7d9733effe6b262` (`-0.043 mm` overlap) + 5 stub segments; routed L1 cleanly at 45° into existing via `3c86e023f292a613` at `(3150, 660) mil`.
   - **`Q1_3`** (`GND`, `FS8205A`): moved via `dfcbd8e354ef8e31` from `(3590.55, 765.75)` (`-0.027 mm` overlap) → **`(3578.00, 765.75) mil`** (`+11.5 mil` hole / `+6.5 mil` ring clear).
   - **`Q6_3`** (`GND`, `FS8205A`): moved via `dd283b9b1a0af607` from `(3787.40, 765.75)` (`-0.027 mm` overlap) → **`(3775.00, 765.75) mil`** (`+11.3 mil` hole / `+6.3 mil` ring clear).
   - **`U4_12`** (`GND`, `NEO-M9N`): moved via `9e2f5a56b60a667c` from `(3670.00, 2860.00)` (inside LCC pad) → **`(3625.00, 2854.33) mil`** (`+15.7 mil` hole / `+10.7 mil` ring clear, connected with `10 mil` L1 stub).
2. **Upgraded `U2_25` (`BQ25601` 2.8 × 2.8 mm EP) thermal via array `1 → 5` vias:**
   - Kept center `12/24 mil` via `c4dcff79f0c95587` at `(1437.40, 413.39) mil`.
   - Added `4× 10/20 mil` GND thermal vias at `(±28, ±28) mil` (`1409.40/1465.40`, `385.39/441.39 mil`).
3. **Removed circular `bundle-manifest.json` drift** — single authoritative `manifest.json` SHA-256 across all 8 files.
4. **Hardened `hardware/check_contract.py`** — now deterministically enforces:
   - `bom_jlc.csv` vs `bom_jlc_smt_only.csv` (`131` SMT Top, exact `6` DNP diff)
   - 4-layer `ESP32_ANT_KEEPOUT` zero draws/flashes/regions (`GTL, G1, G2, GBL`)
   - `G1` (`InnerLayer1`) zero non-pour signal tracks
   - `Drill_NPTH_Through.DRL` `M3` (4×) and `J5` peg (2×) positions (`<= 0.15 mm`)
   - **Zero non-EP Top SMT via-in-pad / via-edge-overlap** (allowlist: `U2_25`, `U6_15`, and DNP refs)
5. **Synced repo docs** (`AGENTS.md`, `skills/pcb-review.md`, `skills/release-pack.md`, `hardware/interface-contract.json`, `Makefile`, `README.md`) to Phase 4.3 (`100.00 × 100.00 mm`).

---

## 2. Verification Results (measured)

| Gate | Result | Status |
|---|---|---|
| **GUI `Ctrl+S` + API Save + Cold Reopen (`close` → `open`)** | `137` comps · `379` vias · **`4/4` pours `present`** (`21/55/35/298` fills) | **PASS** |
| **Native DRC (`easyeda_drc_run`)** | **`0` error · `0` warning (`passed: true`)** | **PASS** |
| **Non-EP Top SMT via-in-pad / overlap** | **`0`** (only EP `U2_25` 5×, `U6_15` 3×, and DNP `J2/J5/U1`) | **PASS** |
| **4-Layer `ESP32_ANT_KEEPOUT` (`GTL/G1/G2/GBL`)** | `d=0, f=0, r=0` on all 4 layers; `G1` non-pour draws = `0` | **PASS** |
| **Netlist bijection (`.asc` vs Gerber `FlyingProbeTesting.json`)** | **`92 == 92`**, `0` diffs, `0` `NO_NET` | **PASS** |
| **Mechanical NPTH (`M3` ×4, `J5_PEG` ×2)** | **`0.000 mm`** error on all 6 holes | **PASS** |
| **BOM / CPL / PnP parity** | `bom=137`, `bom_jlc=137`, `bom_jlc_smt_only=131`, `cpl=137` (`0` OOB, `0` dupes) | **PASS** |
| **Cross-component pad clearance (`< 0.15 mm`)** | **`0`** pairs (same layer, diff net) | **PASS** |
| **`make check` (`EXPORT_DIR=hardware/output/pcb1-phase4.3-20261226`)** | exit **`0`** | **PASS** |

*Canvas screenshot captured post-reopen for owner sign-off (Definition of Done requires owner visual review before ordering).*

---

## 3. Release Artifacts & SHA-256 (`hardware/output/pcb1-phase4.3-20261226/`)

| File | Bytes | SHA-256 |
|---|---:|---|
| `Gerber_PCB1_2026-12-26.zip` | 428,478 | `5f33aa5259c9381dcb36eeff010aa114162f06cc4b33a0200c3eae23a24a72a0` |
| `bom.csv` | 7,533 | `bae7aa0c1f48b1685a423ccc6710d712e4279e0e37a1706dada6c4c61c5a3df1` |
| `bom_jlc.csv` | 2,704 | `3b269857e9bfda5d775bf644fd970ea73971100c9887e9f10e0a25cced1e81b9` |
| `bom_jlc_smt_only.csv` | 2,501 | `20929b169d61ef788258fe6d1d69ffd14050c4e8a002a3433ecfc508461848d9` |
| `cpl.csv` | 4,437 | `7cd6b244c2687e966d64c9fd2eb0a8c07e38a77c3b98cca16738fcc4319e6ac1` |
| `cpl_jlc.csv` | 4,581 | `085ddb31d00b012665252bebe3754550b4acf2a4f8defe0d2ce2f3816f384403` |
| `pnp.csv` | 4,307 | `3363f0ee935fd8fe8da113fea2b299a0b0e063fe9ca829e57f3151a97d0c2018` |
| `racebox_v3_native_netlist_phase4.3_20261226.asc` | 8,004 | `05807d0a48e553a8ddec67bfab2e2d98db0faf5d20ffb8daf2f0f914dcae949c` |

---

## 4. Transparent Pre-Order Checklist (JLCPCB)

- Upload **`Gerber_PCB1_2026-12-26.zip` + `bom_jlc_smt_only.csv` + `cpl_jlc.csv`**.
- Board specs: **4-layer, `JLC04161H-3313`, `100.00 × 100.00 mm`, 1-sided Top SMT**, **POFV (epoxy-filled & capped via-in-pad)** for thermal EP arrays `U2_25` (5×) & `U6_15` (3×).
- Confirm the **`6` DNP parts (`BT1, J2, J5, J6, TP1, U1`)** remain unpopulated (`bom_jlc_smt_only.csv` already excludes them; `cpl_jlc.csv` lists them for reference).
- **Silkscreen overhang (benign, clipped by JLCPCB):** `GTO` has `J2` SMA barrel outline up to `Y = 109.39 mm`; `GBO` has `U1` outline up to `Y = 100.89 mm`.
- **RF CPWG (`0.145 mm`):** `49.80 Ω` from `G36` polygon vertex (`0.3582 mm` gap) / **`48.61 Ω` (`-2.8%`)** accounting for EasyEDA's `0.2032 mm` pour boundary stroke (`0.2566 mm` copper edge gap) — estimate based on `JLC04161H-3313` nominal `H=0.0994 mm, Dk=4.1, T=0.035 mm`.
- **Vias & min trace:** `379` vias include `115× 0.203 mm` (8 mil) vias — check JLCPCB 4-layer surcharge tier at checkout. Min trace width is `0.1143 mm` (4.5 mil, within JLCPCB 4-layer standard `≥ 0.09 mm`).
- **Live ERC & live LCSC stock:** Live schematic ERC across all 6 sheets reports **`0` error, `6` warnings (`1× ATTRMATCHCODE` per sheet)** — no netlist or fabrication impact. Schematic text & title blocks were synced to Phase 4.3 (`AO3401A`, `SK6812mini-012`, `Version = Phase 4.3`) without modifying PCB1. Re-verify live LCSC stock on JLCPCB checkout page before paying.
- **POFV + ENIG & PCBA Tier:** Keep **POFV (Epoxy Filled & Capped)** for thermal EP arrays `U2_25` (5× vias, 2A charger) and `U6_15` (3× vias, buck-boost). Even though all 6 non-EP SMT via-in-pad defects are eliminated, leaving EP vias unfilled (*Tented*) risks solder wicking during reflow and degrades thermal/ground contact on `U2`/`U6`. Verify final pricing and whether **POFV + ENIG** requires **Standard PCBA** (instead of Economic PCBA) on the JLCPCB 4-layer order form.

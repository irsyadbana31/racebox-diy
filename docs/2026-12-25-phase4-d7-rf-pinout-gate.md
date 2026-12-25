# RaceBox DIY Compact v3 — Phase 4 Pre-Order Audit & Release Gate (25 Dec 2026)

Project: **RaceBox DIY Compact v3** (`110.0 × 79.5 mm`, 4-layer JLCPCB `JLC04161H-3313`, 137 components = **132 JLCPCB SMT + 5 DNP**).

---

## 1. LDO `U7` (`TPS7A2033`) Headroom Audit (`3V3_SYS` 3.45 V → `3V3_RF`)

* **Decision:** Kept `3V3_SYS` at **3.45 V** (`R29 = 590 kΩ ±1%` `C46007`, `R26 = 100 kΩ ±1%` `C25741`) — **NOT raised to 3.65 V**.
* **Reason:** Netlist verified `3V3_SYS` directly powers **`U1.2` (ESP32-S3-WROOM-1-N16R8, $V_{\max} = 3.60\text{ V}$)** alongside `U8.2/3`, `FB1 → U7`, `J3.4`, `J4.1`, `BZ1`, and pull-ups.
* **Worst-Case Output Calculation (`U6` TPS63020DSJR, $V_{\text{FB,nom}} = 0.500\text{ V}$):**
  * Nominal: **3.450 V** (margin 150 mV below 3.60 V)
  * Resistors ±1% only: **3.392 V – 3.510 V**
  * Resistors ±1% + $V_{\text{FB}}$ ±1% (PWM): **3.358 V – 3.545 V**
  * Resistors ±1% + $V_{\text{FB}}$ ±2% (extreme): **3.324 V – 3.580 V** (still ≤ 3.60 V)

---

## 2. GNSS Antenna ESD Protection (`D7`) — Populated

* **Change:** Replaced DNP `PESD5V0U1BL,315` (`C85389`, ~2.9 pF, `SOD-882`) with populated **Nexperia `PESD5V0R1BSFYL` (`C461221`)**:
  * Specs: Bidirectional silicon TVS, $V_{\text{RWM}} = 5\text{ V}$ (safe for 5 V GNSS bias-tee), **$C_j = 0.10\text{ pF}$**, $V_{\text{CL}} = 9.2\text{ V}$ @ 15 A TLP ($I_{pp} = 4.5\text{ A}$, 8/20 µs).
  * Footprint: `SOD-962_L0.6-W0.3-BI` (`DSN0603-2`), placed at `(103.60, 69.40) mm`, rotation `270°`, `addIntoBom: true`.
  * Nets verified: `D7.1 = GNSS_RF_ANT`, `D7.2 = GND`.
  * Schematic `P4_GNSS_IMU` native ERC: **0 errors, 0 warnings** (`passed: true`, 0 floating pins).

---

## 3. RF 50 Ω CPWG Impedance Tuning (`JLC04161H-3313`)

* **Stackup:** `JLC04161H-3313` ($H = 0.0994\text{ mm}$, $D_k = 4.1$, 1 oz / $T = 0.035\text{ mm}$).
* **Before (Phase 3 Gerber):** `W = 0.1854 mm` (`7.30 mil`), `gap ≈ 0.256 mm` → $Z_0 \approx 43.0\text{ }\Omega$.
* **After (Phase 4 Gerber, measured from rebuilt `Gerber_TopLayer.GTL`):**
  * All 10 segments of `GNSS_RF_IN`, `GNSS_RF_AC`, `GNSS_RF_ANT` set to **`5.71 mil` (`0.14503 mm`)**.
  * Measured L1 `GND_TOP` pour edges around `y = 71.399 mm`: `y_lo = 70.9687 mm`, `y_hi = 71.8301 mm` → **`gap_avg = 0.3581 mm`**.
  * Calculated CPWG impedance (Wadell finite-thickness model): **$Z_0 = 49.79\text{ }\Omega$** ($\varepsilon_{\text{eff}} = 3.236$, −0.4% from 50.0 Ω).

---

## 4. Pinout & Polarity Verification (Netlist + PCB1 Pads vs Datasheets)

| Ref | Part / Package | Verified Mapping | Status |
|---|---|---|---|
| `U8` | `TPS61023DRLR` (`C919459`, `SOT-563`) | `1=BST_FB, 2=3V3_SYS(EN), 3=3V3_SYS(VIN), 4=GND, 5=BST_SW, 6=5V_LCD` | **PASS** (CCW Pin 1–6 verified; confirm JLC CPL Pin 1 rotation at checkout) |
| `Q1, Q6` | `FS8205A` (`C908265`, `SOT-23-6`) | `1=B_NEG, 2/5=FS_MID, 3=GND, 4=DW01_OC, 6=DW01_OD` | **PASS** |
| `U3` | `MAX17048G+T10` (`C2682616`, `TDFN-8`) | `1/4/6/9=GND, 2/3=VBAT_PROT, 5=NC, 7=I2C_SCL, 8=I2C_SDA` | **PASS** |
| `U7` | `TPS7A2033PDBVR` (`C2862740`, `SOT-23-5`) | `1/3=3V3_RF_IN, 2=GND, 4=NC, 5=3V3_RF` | **PASS** |
| `U1` | `ESP32-S3-WROOM-1-N16R8` (`C2913202`) | `1/40/41=GND, 2=3V3_SYS, 3=CHIP_EN, 13=USB_DM, 14=USB_DP, 27=BTN_BOOT` | **PASS** |
| `Q2, Q3` | `DMP2035U-7` (`C110499`, `SOT-23-3`) | `1=RPP_GATE(G), 2=BAT_FUSED/VBAT_PROT(S), 3=RPP_MID(D)` | **PASS** |
| `Q4, Q5` | `AO3400A` (`C20917`, `SOT-23-3`) | `1=Gate, 2=GND/B_NEG(S), 3=Drain` | **PASS** |
| `D1` | `USBLC6-2SC6` (`C7519`, `SOT-23-6`) | `1/6=USB_DP, 2=GND, 3/4=USB_DM, 5=VBUS` | **PASS** |
| `D3` | `BAT54CLT1G` (`C14308`, `SOT-23-3`) | `1=GNSS_BCKP_3V3(A1), 2=GNSS_BCKP_CELL(A2), 3=V_BCKP(K)` | **PASS** |
| `D4, D5` | `PESD3V3S1BA` (`C7472904`, `SOD-323`) | Bidirectional (`1=GND, 2=EXT_IO1/2`) | **PASS** |
| `D2, D6, D8` | `BAT54WS` (`C22629`) / `1N4148WS` (`C2128`) | Pin 1 = K, Pin 2 = A (`D2`: K=`Q5_DRAIN`, A=`RPP_GATE`; `D6`: K=`3V3_SYS`, A=`BUZZER_DRV`; `D8`: K=`QON_PWR_BTN`, A=`PWR_BTN_SENSE`) | **PASS** |

---

## 5. Fabrication Export & Verification Gate

Release folder: [`hardware/output/pcb1-phase4-20261225/`](../hardware/output/pcb1-phase4-20261225/)

* **Native PCB1 DRC:** **0 errors, 0 warnings** (`passed: true`), 4/4 copper pours present (`GND_TOP` rebuilt, 316 fill records), saved via GUI `Ctrl+S`. *(Note: cold reopen still recommended as final sanity check before placing paid order.)*
* **Gerber Verification ([`gerber_verify_report.json`](../hardware/output/pcb1-phase4-20261225/gerber_verify_report.json)):**
  * GKO Outline: `110.0000 × 79.5000 mm`, notch intact.
  * `ESP32_ANT_KEEPOUT` Copper (All 4 Layers): `0.00000%` raster interior (`GTL`, `G1`, `G2`, `GBL`).
  * Drills: `PTH_Through` 197, `PTH_Through_Via` 183, `NPTH_Through` 9 — `0` in keepout, `0` OOB.
  * Via Tenting: 10/10 checked vias tented (`GTS_open=False, GBS_open=False`).
  * CPL Parity: 137/137 unique refs, 0 OOB, 0 in notch, 0 live centroid mismatches (>0.05 mm).

| Artifact | Size | Details | SHA-256 |
|---|---:|---|---|
| [`gerbers.zip`](../hardware/output/pcb1-phase4-20261225/gerbers.zip) | 288,756 B | 18 files (4-layer + Excellon drills), RF `0.145 mm` (49.79 Ω CPWG) | `2c2a03d2b553907a2a853caa2fd956801edf6f2012d41f817e5cbb2081079ddb` |
| [`bom.csv`](../hardware/output/pcb1-phase4-20261225/bom.csv) | 3,087 B | 57 rows / 132 populated refs (native, `D7 = C461221` included) | `b20aaa10dd26df6902fddf6aca92df63771932cb91774b2a506f83058c8e883c` |
| [`bom_jlc.csv`](../hardware/output/pcb1-phase4-20261225/bom_jlc.csv) | 2,670 B | 57 rows, `U4 → C49652916`, `D7 = C461221` | `0f0270f7acb91aea368027f99860892f6a8be07ab017606f6fb0e5a9291c5659` |
| [`bom_jlc_basic_opt_20261225.csv`](../hardware/output/pcb1-phase4-20261225/bom_jlc_basic_opt_20261225.csv) | 2,669 B | **Checkout BOM:** 57 rows / 132 SMT refs (`U4 → C49652916`, `C15 → C1546`, `C17 → C19666`, `D7 = C461221`) | `97aee5d11ae246913df869c4f6cb999d342c8a62b9d549911c30d099452272e5` |
| [`cpl.csv`](../hardware/output/pcb1-phase4-20261225/cpl.csv) | 23,791 B | 137 components (132 SMT + 5 DNP: `J2, J5, J6, TP1, U1`) | `73b25f34ea605a5d765f1120c634ee8e0b7f44d3ce96d5ba6b2f04b16f49db75` |
| [`racebox_v3_native_netlist_phase4_20261225.asc`](../hardware/output/pcb1-phase4-20261225/racebox_v3_native_netlist_phase4_20261225.asc) | 7,916 B | Native PADS netlist (137 parts, `D7` updated to `SOD-962_L0.6-W0.3-BI`) | `a679962e21a7f0feb4cdbf98ec4905d5f50924b2d0c8ee0d76df6a1328b2a9af` |
| [`racebox_v3_schematic_phase4_20261225.pdf`](../hardware/output/pcb1-phase4-20261225/racebox_v3_schematic_phase4_20261225.pdf) | 355,890 B | Native EasyEDA Pro 6-sheet schematic PDF (Phase 4, `D7 = C461221`) | `7e3b35bb594fef1f4181df3e9a5b6ee981f080fcccd58af93583f9e1986aef42` |

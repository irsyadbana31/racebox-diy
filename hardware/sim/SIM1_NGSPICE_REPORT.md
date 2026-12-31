# RaceBox Phase 5.5 — Simulation #1 (ngspice 44.2)

- **Baseline:** `b95bad1` (`hardware/output/pcb1-phase5.5-tuned-20261231/schematic.asc`)
- **Simulator:** `ngspice 44.2` (KLU/Sparse, native `VDMOS` + Shockley thermal diode models)
- **Provenance:** All circuit voltages, currents, powers, and margins below are **simulation** results using datasheet-calibrated models in `hardware/sim/models/racebox_models.lib`. Physical bench qualification remains mandatory.

## Model Sources & Calibration (`hardware/sim/models/racebox_models.lib`)
- **`AO3401A_TYP` / `AO3401A_LOWVTH`**: Calibrated to `hardware/datasheets/pdf/C15127_AO3401A.pdf` (AOSMD Rev 3.1, Dec 2023). Simulated `R_DS(on)` = `41.5 / 47.0 / 59.1 mΩ` at `V_GS = -10 / -4.5 / -2.5 V` (datasheet typ: `41 / 47 / 60 mΩ`); `V_GS(th)` = `-0.90 V` typ / `-0.50 V` min (`LOWVTH`); `C_gs = 590 pF`, `C_gd = 35–220 pF`, `R_g = 7.8 Ω`; SOA at `V_DS = 8.4 V` digitized from Fig. 10 (`T_A = 25 °C` & linearly derated `0.76×` to `55 °C`).
- **`AO3400A_TYP`**: Calibrated to `hardware/datasheets/pdf/C20917_AO3400A.pdf` (AOSMD Rev 3, Dec 2011). `R_DS(on)` = `19.4 mΩ @ 4.5 V` (typ `19 mΩ`); `I_DSS` leakage injected explicitly at `1 µA` (`25 °C` max), `5 µA` (`55 °C` max), and `10 µA` (stress).
- **`BAT54_TYP` / `BAT54_WC`**: Calibrated to `C14308_BAT54CLT1G.pdf` & `C22629_BAT54WS_L9.pdf` (`V_F = 0.194 V @ 100 µA`, `E_g = 0.69`, `X_ti = 2.0`).
- **`BAS116WS_TYP` / `BAS116WS_WC`**: Calibrated to PANJIT `BAS116WS` Rev.05 (`C391389`; `V_F = 0.620 V @ 45 µA`, `0.725 V @ 1 mA`, `I_R <= 5 nA @ 75 V 25 °C`, `E_g = 1.11`, `X_ti = 3.0`).
- **`PESD5V0R1BSFYL_MIN` / `_TYP`**: Calibrated to `C461221_PESD5V0R1BSFYL.pdf` Table 6 (`V_RWM = 5 V`, `V_BR = 6 V min / 10 V typ`, `R_dyn = 0.45 Ω`, `C_d = 0.1 pF`).
- **`TPS2553_MOD`**: Behavioral switch calibrated to `C55266_TPS2553DBVR.pdf` (TI SLVS841E, `ILIM` tied to `IN`: `I_OS = 50 / 75 / 100 mA`, `r_DS(on) = 85 / 135 mΩ`, `t_r = 0.8 ms`, `t_IOS = 2 µs`).
- **`MPZ1608S601`** (`C107335`, `0.15 Ω` DCR, `600 Ω @ 100 MHz`) and **`LQG15HS27N`** (`C12669`, `27 nH`, `0.46 Ω` DCR, `1.7 GHz` SRF).

## Artifacts Saved (Uncommitted)
- Netlists: `hardware/sim/netlists/sim1a_*.cir`, `sim1b_cr1220.cir`, `sim1c_*.cir`
- Raw results: `hardware/sim/results/sim1a_*.txt`, `sim1b_summary.csv`, `sim1c_*.txt`
- Plots: `hardware/sim/plots/sim1a_rpp_waveforms.png`, `sim1b_cr1220_vbckp.png`, `sim1c_ant_bias_waveforms.png`

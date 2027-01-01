# Simulation 3 · Phase 5.5 PCB thermal map

**Keep 2.0 A fast charging disabled.** Retain the 1.5 A firmware ceiling and derate below it as the cell warms. Inhibit charge in a 50 °C enclosure. At 40 °C sealed, even standby charging at 1.5 A heats the board under the holder to an estimated 57.3 °C mean. The full racing load also fails the sealed thermal screen independently of charging.

**Scope and provenance.** This is a fixed-power, steady-state engineering screen of the [tuned export](../output/pcb1-phase5.5-tuned-20261231/) at Git revision `10f0073`. All powers, currents, temperatures, margins and conclusions from the model are **estimates**. Geometry, file checks, run times and residuals are **measured** from files or solver runs. Requested stress points, material properties, h ranges and the 45 °C cell and 60 °C coin-cell limits are **from owner**. Other ratings are transcribed from the cited datasheets. No hardware temperatures were measured. Owner render review and bench qualification remain open.

## Decision by operating point

Temperatures in °C. A combines charging and full load, B is racing without USB, C is standby charging at 1.5 A, D is hypothetical standby charging at 2.0 A. The additional C bench reference isolates the effect of increasing charge current. Use the lower cooling endpoint per face, h = 10 W/m²K at 25 °C on the bench and 5 W/m²K at 40 or 50 °C sealed, with 15.2 µm inner foil.

| Case · air | Peak PCB | U2 T_J | BT1 | J5 mean | Screen | Main finding |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| C · 25 °C | 55.6 | 64.1 | 31.8 | 34.1 | **PASS** | Bench reference only. J5 peak reaches 44.8 °C. |
| A · 25 °C | 84.5 | 96.2 | 58.0 | 54.1 | **FAIL** | USB exceeds 2 A. Even input-limited, J5 mean exceeds 45 °C. |
| A · 50 °C | 139.8 | 151.6 | 112.2 | 107.8 | **FAIL** | Input, U2 regulation, F1, U5 and both battery regions. |
| B · 50 °C | 109.8 | 96.8 | 100.4 | 92.7 | **FAIL** | F1 outside chart. BT1 and U5 exceed limits. |
| C · 40 °C | 79.9 | 88.4 | 54.8 | 57.3 | **FAIL** | J5 mean above 45 °C. Limited F1 headroom. |
| C · 50 °C | 89.9 | 98.4 | 64.8 | 67.3 | **FAIL** | Hot ambient, BT1 and marginal F1 hold. |
| D · 25 °C | 67.9 | 79.1 | 34.6 | 37.9 | **MARGIN** | J5 positive land reaches 45.5 °C. Limited F1 headroom. |
| D · 50 °C | 106.3 | 117.4 | 70.9 | 74.5 | **FAIL** | Hot ambient, U2 regulation, BT1 and F1. |

**How to read the screen.** FAIL flags an input budget violation, a crossed operating or protection threshold, a J5 mean above the limit while charging, an over-limit BT1 or U5 region, or operation outside the F1 chart. MARGIN flags a local charge-contact exceedance or less than 10% estimated F1 hold headroom when the other screens clear. PASS means these screens clear at the stated inputs. The 10% flag is an engineering choice. J5 and BT1 are PCB temperatures used to flag heat exposure. Only direct cell measurements can establish safe battery operation. The [interface contract](../interface-contract.json) blocks D at every temperature regardless of its thermal score.

[Charging map](plots/sim3_thermal_map_charging_50C.png) · [Racing map](plots/sim3_thermal_map_racing_50C.png) · Both PNGs use the same temperature scale and show both faces in top-view coordinates.

### What changes the decision

- **Active charge.** A demands 2.347 A from 5 V USB. The contract limits IINDPM to 2.0 A subject to source capability. The A map deliberately holds the requested loads constant. A real charger should reduce current well before the plotted 151.6 °C U2 junction estimate, which even exceeds its 150 °C absolute maximum. Solving for 2.0 A input at a 3.7 V cell leaves about 1.135 A charge. At that operating point the PCB peak / U2 junction / J5 mean fall to 76.7 / 87.0 / 51.7 °C on the bench and 129.5 / 139.8 / 103.1 °C sealed at 50 °C before thermal regulation. Input limiting alone leaves substantial heating.
- **Racing.** At 50 °C the top peak moves from U2 to LED1 at (52.75, 63.75) mm, while the bottom peaks at 107.5 °C on U1. Reducing U1 to 100 mA and each pixel to one 12 mA channel plus 0.6 mA logic, with the same LCD, GNSS and converter efficiencies, gives 0.813 A discharge and 1.555 W on the PCB. The peak drops to 74.7 °C but BT1 still reaches 69.2 °C. At h = 5, just 0.886 W raises the **two-face average** by 10 °C. A cooler thermal path or lower operating ambient merits testing alongside duty limits.
- **Standby.** At 40 °C sealed, reducing charge to 0.96 A gives U2 junction 70.2 °C and J5 mean / peak 50.8 / 57.6 °C. With zero charge and the same standby loads those J5 estimates are 43.0 / 43.6 °C. A fixed 0.96 A fallback cannot guarantee the cell limit. At 25 °C **sealed** D reaches 81.3 °C PCB, 92.4 °C U2 junction, 49.5 °C J5 mean and 67.2 °C F1, with only 1.72 A estimated hold. D fails in this enclosure even at room ambient.

## Neighbors and coupling

Temperatures in °C. U5 spans 3 × 2.5 mm on top. Δ is interpolated maximum minus minimum across the body. Gx and Gy are signed edge-to-edge slopes through its center. BT1 uses a 12.5 mm bottom disk. J5 uses an estimated 82.5 × 25 mm bottom holder envelope with separate positive and negative land peaks. The contacts extend beyond the holder rectangle.

| Case · air | U5 peak | Δ across U5 | Gx / Gy (°C/mm) | BT1 peak | J5 mean / peak | J5 + / − peaks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A · 25 °C | 55.8 | 0.96 | -0.26 / -0.03 | 58.0 | 54.1 / 69.3 | 59.7 / 45.3 |
| A · 50 °C | 110.1 | 1.19 | -0.33 / -0.03 | 112.2 | 107.8 / 124.6 | 115.2 / 96.6 |
| B · 50 °C | 95.6 | 0.83 | -0.13 / +0.15 | 100.4 | 92.7 / 99.4 | 94.8 / 87.6 |
| C · 40 °C | 57.0 | 1.01 | -0.15 / -0.19 | 54.8 | 57.3 / 69.0 | 62.9 / 52.2 |
| C · 50 °C | 67.0 | 1.01 | -0.15 / -0.19 | 64.8 | 67.3 / 79.0 | 72.9 / 62.2 |
| D · 25 °C | 37.5 | 1.28 | -0.19 / -0.23 | 34.6 | 37.9 / 53.5 | 45.5 / 31.7 |
| D · 50 °C | 74.3 | 1.54 | -0.24 / -0.27 | 70.9 | 74.5 / 91.7 | 83.8 / 66.6 |

**U5.** Racing heats the IMU region beyond the [LSM6DSV32X](../datasheets/pdf/C22461202_LSM6DSV32XTR.pdf) +85 °C operating rating even at h = 6 (88.3 °C). Its 0.83 °C spatial difference at h = 5 is smaller than the absolute overtemperature problem. The datasheet's typical ±0.006 °/s/°C zero-rate change describes uniform temperature change. It cannot convert spatial gradients into guaranteed bias. Log IMU temperature and stationary zero-rate data during display, radio and LED steps and after soak. Calibrate only within the qualified range.

**Battery regions.** In A the hottest bottom point is directly opposite U2 at (46.75, 10.75) mm. Its proximity to the holder edge and the warm J5 positive end matter even when the average looks acceptable. At C40 a cell following just 29% of the mean holder rise would reach 45 °C before self-heating, from (45 − 40)/(57.25 − 40). Sim 1's illustrative 20 mΩ cell would add 45 mW at 1.5 A or 80 mW at 2 A inside the cell. These figures omit entropic heat, contact geometry and enclosure conduction. A 50 °C steady ambient already exceeds the owner charge cutoff without PCB heat. The 45 °C cutoff applies to charging only. Verify the selected cell's separate discharge limits in B. BT1 exceeds its 60 °C screen in every 50 °C case.

### F1 nuisance-trip assessment

The [BHFUSE BSMD1812 datasheet, rev. 2025, derating and application notes](https://datasheet.lcsc.com/datasheet/pdf/5d64a96d2854b34a986411c86a560ca3.pdf) gives the 300 row below. Linear interpolation puts 2.0 A at about 60.3 °C and 1.5 A at 75.9 °C. The table describes surrounding air and one-hour hold after one reflow. It does not certify continuous service. An exceeded hold rating means loss of assurance. Trip time remains unknown.

| Ambient °C | 25 | 40 | 50 | 60 | 70 | 85 |
|---|---:|---:|---:|---:|---:|---:|
| Hold A | 3.00 | 2.55 | 2.28 | 2.01 | 1.61 | 1.33 |

Use the hottest board point under F1 body or lands as a local proxy. Background removes F1's own heat by linear superposition, since the rating already includes self-heating. Loaded includes it as a more conservative comparison. Neither measures local air. Surplus subtracts the actual **battery branch** current, independent of total USB current. Outside means above 85 °C with no extrapolation.

| Case · air | Background °C | Hold A | Loaded °C | Hold A | Loaded surplus A |
| --- | ---: | ---: | ---: | ---: | ---: |
| A · 25 °C | 64.1 | 1.84 | 65.6 | 1.79 | 0.29 |
| A · 50 °C | 119.2 | outside | 121.0 | outside | unknown |
| B · 50 °C | 95.3 | outside | 97.1 | outside | unknown |
| C · 40 °C | 66.0 | 1.77 | 67.8 | 1.70 | 0.20 |
| C · 50 °C | 76.0 | 1.50 | 77.8 | 1.46 | -0.04 |
| D · 25 °C | 51.2 | 2.25 | 53.7 | 2.18 | 0.18 |
| D · 50 °C | 88.9 | outside | 92.2 | outside | unknown |

**Nuisance-free operation is unconfirmed.** A25 and C40 clear the short-duration chart at the modeled resistance. C50 is at the 1.5 A boundary even before including F1 self-heating. D25 has only about 0.18 A loaded headroom. As a sensitivity, using 85 mΩ per Q (−2.5 V gate data) and F1's 50 mΩ post-trip R1max raises D25 loaded F1 to 63.5 °C, giving 1.87 A hold versus 2 A required. Background alone is 58.5 °C, or 2.05 A. Test the actual soldered population at intended dwell, after cycling and at the hottest allowed ambient.

## Component temperatures

Each pair is **local PCB peak / estimated junction or internal proxy**, °C, using the same low-h cases as the summary. Idle parts can be hot through board coupling.

| Case · air | U2 | U6 | U7 | U8 | U11 |
| --- | ---: | ---: | ---: | ---: | ---: |
| A · 25 °C | 84.5 / 96.2 | 64.5 / 69.5 | 54.5 / 55.0 | 60.6 / 67.1 | 48.9 / 48.9 |
| A · 50 °C | 139.8 / 151.6 | 118.8 / 123.8 | 108.4 / 108.9 | 113.9 / 120.4 | 100.8 / 100.8 |
| B · 50 °C | 96.0 / 96.8 | 103.7 / 110.6 | 94.5 / 95.0 | 100.6 / 107.1 | 91.7 / 91.7 |
| C · 40 °C | 79.9 / 88.4 | 61.2 / 62.0 | 56.5 / 56.8 | 57.0 / 57.3 | 52.4 / 52.5 |
| C · 50 °C | 89.9 / 98.4 | 71.2 / 72.0 | 66.5 / 66.8 | 67.0 / 67.3 | 62.4 / 62.5 |
| D · 25 °C | 67.9 / 79.1 | 42.6 / 43.3 | 36.8 / 37.1 | 37.2 / 37.6 | 31.9 / 31.9 |
| D · 50 °C | 106.3 / 117.4 | 79.9 / 80.6 | 73.4 / 73.6 | 73.7 / 74.0 | 66.9 / 66.9 |

| Case · air | L1 | L2 | Q2 | Q3 | U4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| A · 25 °C | 76.4 / 111.9 | 60.2 / 65.6 | 69.8 / 79.0 | 71.3 / 80.5 | 49.4 / 55.3 |
| A · 50 °C | 131.9 / 167.4 | 114.1 / 119.5 | 125.3 / 134.5 | 126.9 / 136.0 | 101.4 / 107.3 |
| B · 50 °C | 96.6 / 96.6 | 99.8 / 108.6 | 98.5 / 107.7 | 99.0 / 108.2 | 92.0 / 98.0 |
| C · 40 °C | 73.3 / 86.5 | 58.9 / 59.0 | 70.6 / 79.8 | 72.4 / 81.5 | 53.4 / 57.0 |
| C · 50 °C | 83.3 / 96.5 | 68.9 / 69.0 | 80.6 / 89.8 | 82.4 / 91.5 | 63.4 / 67.0 |
| D · 25 °C | 60.3 / 83.0 | 39.6 / 39.7 | 58.0 / 74.3 | 60.6 / 76.9 | 33.0 / 36.5 |
| D · 50 °C | 98.8 / 121.5 | 76.5 / 76.6 | 96.4 / 112.8 | 99.2 / 115.6 | 68.1 / 71.7 |

The requested approximation is T_J = T_board + P × RθJB. Use peak grid temperature on the injection lands. All heat enters the board. A package test fixture differs from this assembly, as described in [TI's thermal metrics guide](https://www.ti.com/lit/an/spra953d/spra953d.pdf). The following distinctions affect interpretation.

| Device | K/W used | Basis and interpretation |
|---|---:|---|
| [U2 BQ25601](../datasheets/pdf/C468236_BQ25601RTWR.pdf) | 11.9 | RθJB. Default regulation 110 °C, selectable 90 °C. |
| [U6 TPS63020 DSJ](../datasheets/pdf/C15483_TPS63020DSJR.pdf) | 17.0 | θJB. Recommended junction maximum 125 °C. |
| [U7 TPS7A20 DBV](../datasheets/pdf/C2862740_TPS7A2033PDBVR.pdf) | 54.4 | RθJB. Recommended junction maximum 125 °C. |
| [U8 TPS61023 DRL](../datasheets/pdf/C919459_TPS61023DRLR.pdf) | 31.0 | RθJB. Recommended junction maximum 125 °C. |
| [Q2, Q3 AO3401A](../datasheets/pdf/C15127_AO3401A.pdf) | 80 | Maximum steady RθJL used as a lead-to-land approximation. T_J absolute maximum 150 °C. |
| [U11 TPS2553 DBV](../datasheets/pdf/C55266_TPS2553DBVR.pdf) | 55 | Estimated package proxy using DBV θJC magnitude. No θJB given. Even 350 K/W changes the rise to only 0.076 °C at the modeled switch loss. |
| [U4 NEO-M9N](../datasheets/pdf/C49652916_NEO-M9N-00B-00.pdf) | 30 | Assumed module internal rise, no published module θJB. A 10–60 K/W range gives 2–12 °C rise active. Compare local surroundings to +85 °C operation. |
| [L1 SMNR4020](../datasheets/pdf/C135262_SMNR4020-2.2UH.pdf), [L2 CKCS4018](../datasheets/pdf/C354573_CKCS4018-1.5uH_N.pdf) | 100 | Illustrative winding-to-land estimate only. No semiconductor junction or specified θJB. Both have +125 °C ratings including rise. |

Winding temperatures are particularly uncertain. Varying the winding proxy from 50 to 200 K/W gives A25 L1 about 94–147 °C. L1's 3.4 A rating and L2's 1.8 A RMS / 3.35 A saturation reference do not establish thermal clearance. B L2 runs near 1.50 A RMS. A50 leaves U6 only about 1.2 °C below its recommended maximum. The [ESP32-S3 N16R8](../datasheets/pdf/C2913202_ESP32-S3-WROOM-1-N16R8.pdf) has a 65 °C standard ambient ceiling with a documented ECC-dependent alternative. The [pixels](../datasheets/pdf/C2886570_SK6812mini-012.pdf) have an 85 °C operating ceiling. Verify local air and case temperatures independently of board readings.

## Dissipation budget

Estimated mW injected into the PCB. Extra decimal places allow the heat balance to be checked. The area-weighted sources use the actual lands associated with each CPL designator. J3 represents local microSD card heating. VBUS, BAT, SYS and 3V3 approximate distributed trace losses.

| Source | CPL mm · side | A | B | C | D |
| --- | ---: | ---: | ---: | ---: | ---: |
| U2 | 46.5, 10.5 T | 991.004 | 67.500 | 713.441 | 937.264 |
| L1 | 40.9, 15 T | 355.176 | 0.000 | 131.853 | 227.024 |
| U6 | 66.5, 11.5 T | 297.251 | 405.805 | 44.298 | 44.298 |
| L2 | 71.45, 11.5 T | 53.801 | 88.148 | 0.702 | 0.702 |
| U7 | 69.5, 34 T | 9.000 | 9.000 | 5.400 | 5.400 |
| U8 | 78.5, 10 T | 207.907 | 207.907 | 9.997 | 9.997 |
| L3 | 78.5, 14 T | 23.368 | 23.368 | 0.003 | 0.003 |
| Q2 | 34.5, 18 T | 114.750 | 114.750 | 114.750 | 204.000 |
| Q3 | 34.5, 13.5 T | 114.750 | 114.750 | 114.750 | 204.000 |
| F1 | 28.5, 19.3 T | 56.250 | 56.250 | 56.250 | 100.000 |
| U1 | 34.5, 52.5 B | 1224.750 | 1224.750 | 17.250 | 17.250 |
| U4 | 105.5, 42.5 T | 198.000 | 198.000 | 118.800 | 118.800 |
| U11 | 102.5, 54.4 T | 0.216 | 0.216 | 0.216 | 0.216 |
| U5 | 63.1, 36 T | 3.450 | 3.450 | 0.000 | 0.000 |
| J3 | 124.2, 34 T | 138.000 | 138.000 | 0.000 | 0.000 |
| LED1 | 55, 63.27 T | 218.295 | 218.295 | 2.970 | 2.970 |
| LED2 | 64, 63.27 T | 218.295 | 218.295 | 2.970 | 2.970 |
| LED3 | 73, 63.27 T | 218.295 | 218.295 | 2.970 | 2.970 |
| LED4 | 82, 63.27 T | 218.295 | 218.295 | 2.970 | 2.970 |
| LED5 | 91, 63.27 T | 218.295 | 218.295 | 2.970 | 2.970 |
| VBUS | distributed | 111.114 | 0.000 | 40.804 | 73.850 |
| BAT | distributed | 40.421 | 40.421 | 40.421 | 71.860 |
| SYS | distributed | 13.866 | 25.279 | 0.087 | 0.084 |
| 3V3 | distributed | 13.147 | 13.147 | 0.002 | 0.002 |
| **Total** | mW | 5057.696 | 3822.216 | 1423.875 | 2029.601 |

### Electrical assumptions

- **Active A/B.** The 3.45 V rail feeds U1 at its 355 mA Wi-Fi TX stress value, time-shared with BLE. The model avoids summing simultaneous radio peaks. U4 draws an estimated 60 mA at 3.3 V for 25 Hz, between the datasheet's 36 mA tracking example and 100 mA acquisition peak. U7 dissipates 0.15 V × GNSS current. U5 and J3 draw an estimated 1 and 40 mA respectively. Antenna feed uses 40 mA direct from 3V3_SYS through FB2 and U11. The [Sim 1 switch model](SIM1_NGSPICE_REPORT.md) supplies the 135 mΩ upper on-resistance. Antenna power beyond U11 leaves the PCB.
- **LCD and LEDs.** J6 exports 200 mA at 4.95 V, or 0.99 W. The five full-white SK6812mini-012 devices share 5V_LCD. Each draws 3 × 14.5 mA channel maximum plus 0.6 mA logic typical. Thus U8 supplies 420.5 mA at 90% estimated efficiency including L3. Counting all light and RF output as local heat conservatively stresses the board. The LCD itself may further warm the sealed enclosure.
- **Standby C/D.** Screen and Wi-Fi off, U1 at an estimated 5 mA, U5 and card idle, U4 tracking at 36 mA and antenna still at 40 mA. Supply enables remain asserted per the export. Each dark LED draws 0.6 mA. Assume 10 mW U8 stage loss and 45 mW U6 stage loss with the rails live. Small controller, logic, gauge, feedback, bead and leakage losses are otherwise neglected.
- **Battery path.** [Sim 1 normal insertion](netlists/sim1a_normal.cir) gives about 76–77 mV per AO3401A at 1.5 A after settling in the local run. Use 51 mΩ each and Sim 1's 25 mΩ F1. Use 30 mΩ BATFET and 17.965 mΩ BAT_RAW + BAT_FUSED + VBAT_PROT. The latter and the VBUS, VSYS and 3V3 branch resistances come from the [Phase 5.5](../../docs/2026-12-31-phase55-spec.md) 60 °C estimates. All I²R terms stay fixed within each run. Omitted returns, contacts, gate variation and further hot resistance growth can increase losses.
- **Power conversion.** Use 5 V USB at J1, 3.7 V charging cell terminal, 3.3 V discharging terminal. Estimate VSYS at cell voltage ± I × 174.965 mΩ, positive while charging. U6 delivers 4.037 W active. Assume 92% for A including L2. B uses the remaining power at 1.5 A after battery and VSYS path loss, implying 89.1% efficiency including L2. These are engineering estimates below the TPS63020's advertised peak. L2 uses 39 mΩ (30 mΩ +30%), larger of input and output current, and estimated 0.35 A peak-to-peak triangular ripple. U8's L3 uses 52 mΩ at average input current.
- **Charging branch.** Estimate 89% buck efficiency to VSYS including L1, before the separately counted BATFET. This is a stress allowance relative to the BQ25601 headline 92% charge efficiency at 2 A. L1 carries charge plus VSYS load, averaging 2.611 / 1.588 / 2.086 A in A / C / D. Add 0.40 A peak-to-peak triangular ripple in quadrature as ΔI²/12. At 25 °C the 40 mΩ ±30% DCR yields 52 mΩ. Inductor copper losses are subtracted from each converter's total loss before assigning IC heat. Core and switching losses are lumped into residual IC heat. B has only BATFET loss in U2 and zero L1 current. Estimated USB currents A / C / D are 2.347 / 1.422 / 1.913 A. Higher cell voltage can further constrain input headroom.

## Numerical model and sensitivity

Baseline and final `make check` both exited 0. No live DRC was performed. The [contract](../interface-contract.json) and measured Gerber outline agree on 132 × 68 mm with 8 mm corners. The [CPL](../output/pcb1-phase5.5-tuned-20261231/cpl.csv) has 157 placements including hand-fitted parts. [Gerber ZIP](../output/pcb1-phase5.5-tuned-20261231/Gerber_PCB1.zip) and [ground holes](dot_sim2/gerber_geometry/fullground_vias.json) fix the geometry.

- Rebuilt GTL / G1 / G2 / GBL copper polygons with [Sim 2 geometry](dot_sim2/geometry.py) respecting dark and clear polarity. Sampled at 0.05 mm, then averaged 10 × 10 samples per 0.5 mm cell. Measured full polygon areas are 7247.05 / 8247.44 / 7243.29 / 7761.11 mm². Raster mismatch is below 0.06% per layer. Mean fractions inside the masked board are 81.48 / 92.76 / 81.48 / 87.30%. Rounded edges and NPTH drill centers are masked by cell inclusion.
- Four coupled 264 × 136 sheets retain 141,732 temperatures. Each face has 8,858.25 mm² active area. Use nominal 1.6 mm JLC04161H-3313 with the [Sim 2 dielectric spans](SIM2_HANDOFF.md) 0.0994 / 1.265 / 0.0994 mm, 35 µm outer foil and both inner thicknesses below. Finished mask and plating build-up are excluded from these spans. Copper and FR-4 conductivities are 385 and 0.30 W/mK.
- Each square's lateral conductance is kCu × copper thickness × local fraction plus kFR4 × half the adjacent dielectric spans. Neighbor links use the harmonic mean. Vertical links use kFR4 × cell area / span plus kCu × π × drill diameter × 20 µm assumed barrel plating / span for each grounded hole. The 125 holes comprise 123 vias and 2 plated through holes. U2 has 13 and U6 has 3 in their thermal pad areas. Other barrels, hole-volume subtraction, solder and package spreading are omitted. Subcell averaging may bridge narrow isolation gaps and underpredict peaks.
- Heat enters the correct face in proportion to overlap with rotated probe-pad bounding rectangles from FlyingProbeTesting.json. U2 and U6 use their exposed pads only. Copper losses use simplified strips for BAT, SYS and 3V3 and endpoint lands for VBUS. Edges are insulated. Apply the same effective convection plus radiation coefficient to both faces with fixed surrounding temperature, no separate radiation term, mounting sink, battery sink or enclosure air solve. Actual occlusion, sun, airflow, contact paths and ambient rise can change results substantially.
- Solve Σ Gᵢⱼ(Tᵢ − Tⱼ) + hAᵢ(Tᵢ − Tair) = Pᵢ with SciPy sparse LU, using zero exposed area inside. The measured extraction and eight matrix solves took **47.1 s** total with one BLAS thread. Maximum absolute heat imbalance was below 3 × 10⁻¹¹ W. A50's 5.058 W divided by the combined 0.08858 W/K gives 57.1 °C mean rise, consistent with the solution. Energy balance checks arithmetic only. Spatial convergence and actual h remain unverified.

Paired estimates in °C follow the same order as h in W/m²K. Higher h consistently lowers peaks. Foil thickness changes the peak by at most about 1.3 °C in this sweep.

| Case · air | h | PCB · 15.2 µm | PCB · 17.5 µm | BT1 · 15.2 µm | J5 mean · 15.2 µm |
| --- | ---: | ---: | ---: | ---: | ---: |
| A · 25 °C | 10 / 12 | 84.5 / 79.1 | 83.4 / 78.1 | 58.0 / 53.0 | 54.1 / 49.3 |
| A · 50 °C | 5 / 6 | 139.8 / 129.9 | 138.7 / 128.7 | 112.2 / 102.5 | 107.8 / 98.2 |
| B · 50 °C | 5 / 6 | 109.8 / 102.3 | 109.2 / 101.7 | 100.4 / 93.0 | 92.7 / 85.5 |
| C · 40 °C | 5 / 6 | 79.9 / 76.9 | 79.0 / 76.0 | 54.8 / 52.1 | 57.3 / 54.6 |
| C · 50 °C | 5 / 6 | 89.9 / 86.9 | 89.0 / 86.0 | 64.8 / 62.1 | 67.3 / 64.6 |
| D · 25 °C | 10 / 12 | 67.9 / 65.4 | 66.8 / 64.3 | 34.6 / 32.8 | 37.9 / 36.0 |
| D · 50 °C | 5 / 6 | 106.3 / 102.0 | 105.1 / 100.8 | 70.9 / 67.1 | 74.5 / 70.7 |

## Firmware and verification priorities

1. **Use cell temperature as the charge gate.** Respect the selected cell's permitted window and the owner's 45 °C ceiling, with sensor tolerance, response lag and restart hysteresis included. Reduce current before the cutoff. Inhibit on warm, hot, cold, invalid or detached sensing and on uncertain startup state. A 50 °C sealed soak rules out charging. Use a current-limited simulator for initial tests.
2. **Verify the TS path.** The [TI BQ25601 datasheet](https://www.ti.com/lit/ds/symlink/bq25601.pdf) §9.3.7.5 allows charging in the warm band. With the contract's 103AT-2 B = 3435 K, 5.23 kΩ pull-up and 30.1 kΩ parallel resistor, a simple beta model places the nominal T3 warm flag at 44.6 °C and hot suspend near 59.9 °C. T3 threshold tolerance alone spans roughly 43.1–45.8 °C. A warm flag by itself cannot enforce a hard 45 °C limit. Verify actual thresholds, sensor contact and fail-safe cutoff with a calibrated independent cell probe before relying on firmware.
3. **Enforce current limits after reset.** Program and read back IINDPM per available source up to 2.0 A, ICHG at most 1.5 A, and check charger faults, watchdog behavior and thermal regulation. REG02 steps are 60 mA. The 2.0 A D stress point sits between 1.98 and 2.04 A, with 2.04 A the documented default. Check power-up and host-loss behavior. Evaluate the 90 °C TREG option as secondary protection. Charger junction regulation alone cannot protect the cell.
4. **Instrument both faces.** Qualify the sealed and bench boundary conditions using measured rail power, calibrated contact probes at F1, U2, L1, U6, L2, U5, BT1 and both J5 lands, plus a cell-surface reference beside RT1. Check thermal transients, full dwell, PTC cycling, inductor ripple and saturation, and radio/LED load steps. Repeat with representative firmware and verify owner renders before release.

<details>
<summary>Reproduce the temperature fields and probes in Python</summary>

Save the following as a Python file and run from the repository root with OPENBLAS_NUM_THREADS=1. Tested with Gerbonara 1.6.3, Shapely 2.1.0, NumPy 2.2.4 and SciPy 1.15.3. Output arrays in maps are rises in °C indexed by case, inner foil and h, ordered top then bottom. E limits USB, F and G reduce charge, H increases path resistance, I isolates F1 at 1 W and J reduces racing power.

```python
import sys, pathlib, time

start = time.time()
sys.path[:0] = ["hardware/sim/dot_sim2"]
import geometry as geo, shapely as sh, numpy as np, zipfile, json
from tempfile import TemporaryDirectory

work = TemporaryDirectory()
geo.G = pathlib.Path(work.name)
x = (np.arange(2640) + 0.5) / 20
y = (np.arange(1360) + 0.5) / 20
layers = []
with zipfile.ZipFile(geo.ZIP) as z:
    for k, name in list(geo.LFILES.items())[:4]:
        g = geo.load_layer(z, name)
        sh.prepare(g)
        p = sh.contains_xy(g, x[None, :], y[:, None])
        print(k, g.area, p.sum() / 400, time.time() - start, flush=True)
        layers.append(p)

# Gerber fractions, source regions and DC balance
import time, csv, json, zipfile, re
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import splu
from scipy.optimize import brentq

root = Path("hardware/output/pcb1-phase5.5-tuned-20261231")
via = json.loads(Path("hardware/sim/dot_sim2/gerber_geometry/fullground_vias.json").read_text())
assert len(via) == 125
pos = {
    r["Designator"]: (float(r["Mid X"][:-2]), float(r["Mid Y"][:-2]), 0 if r["Layer"] == "T" else 3)
    for r in csv.DictReader(open(root / "cpl.csv", encoding="utf-8-sig"))
}
z = zipfile.ZipFile(root / "Gerber_PCB1.zip")
pads = json.loads(z.read("FlyingProbeTesting.json"))["pins"]["rows"]
y, x = np.mgrid[0.25:68:0.5, 0.25:132:0.5]
valid = np.hypot(np.maximum(abs(x - 66) - 58, 0), np.maximum(abs(y - 34) - 26, 0)) <= 8
tools = {}
for line in z.read("Drill_NPTH_Through.DRL").decode().splitlines():
    if line.startswith("T") and "C" in line:
        tools[line.split("C")[0]] = float(line.split("C")[1])
    elif re.fullmatch("T[0-9]+", line):
        diameter = tools[line]
    elif line.startswith("X"):
        a, b = map(float, line[1:].split("Y"))
        valid &= np.hypot(x - a, y - b) > diameter / 2
n = valid.sum()
index = np.full(x.shape, -1, int)
index[valid] = np.arange(n)
cu = np.asarray(layers).reshape(4, 136, 10, 264, 10).mean(axis=(2, 4))
print("nodes", 4 * n, "area", n * 0.25, "fill", cu[:, valid].mean(axis=1))


def rect(a, b, w, h):
    return (
        np.maximum(0, np.minimum(x + 0.25, a + w / 2) - np.maximum(x - 0.25, a - w / 2))
        * np.maximum(0, np.minimum(y + 0.25, b + h / 2) - np.maximum(y - 0.25, b - h / 2))
        * valid
    )


def land(k):
    a, b, l = pos[k.split("_")[0]]
    out = 0
    for r in pads:
        if r[1] == k or r[1].split("_")[0] == k:
            assert r[4] == ("T" if l == 0 else "B")
            w, h = np.array(r[9:11]) * 0.0254
            if int(r[13]) % 180 == 90:
                w, h = h, w
            out = out + rect(r[2] * 0.0254, r[3] * 0.0254, w, h)
    return out


def weight(k):
    if k == "U2":
        return land("U2_25")
    if k == "U6":
        return land("U6_15")
    if k == "VBUS":
        return (
            0.5 * land("J1_A4B9") / land("J1_A4B9").sum() + 0.5 * land("U2_1") / land("U2_1").sum()
        )
    if k == "BAT":
        return rect(40.5, 12, 12, 2)
    if k == "SYS":
        return rect(54, 12, 23, 2)
    if k == "3V3":
        return rect(55, 30, 4, 36)
    return land(k)


def power(case, i, rq=0.051, rf=0.025, reduced=False):
    active = case in "AB"
    race = case == "B"
    m, g, sd, imu, lcd, led = (
        (0.355, 0.060, 0.040, 0.001, 0.20, 0.0441) if active else (0.005, 0.036, 0, 0, 0, 0.0006)
    )
    if reduced:
        m, led = 0.100, 0.0126
    p = dict(U1=3.45 * m, U4=3.3 * g, U7=0.15 * g, U11=0.04**2 * 0.135, U5=3.45 * imu, J3=3.45 * sd)
    p.update({"LED" + str(j): 4.95 * led for j in range(1, 6)})
    p5 = 4.95 * (lcd + 5 * led)
    p8 = p5 / 0.90 if active else p5 + 0.010
    p["L3"] = 0.052 * (p8 / 3.45) ** 2
    p["U8"] = p8 - p5 - p["L3"]
    p["3V3"] = 0.053581 * m * m + 0.013908 * (p8 / 3.45) ** 2 + 0.090281 * sd**2
    out = 3.45 * (m + g + 0.04 + imu + sd) + p8 + p["3V3"]
    batR = 2 * rq + rf + 0.017965 + 0.030
    p.update(Q2=i * i * rq, Q3=i * i * rq, F1=i * i * rf, BAT=i * i * 0.017965)
    sys = 3.3 - i * batR if race else 3.7 + i * batR
    pin = i * (sys - i * 0.011235) if race else out / 0.92 if active else out + 0.045
    isys = i if race else (sys - np.sqrt(sys**2 - 4 * 0.011235 * pin)) / (2 * 0.011235)
    p["SYS"] = 0.011235 * isys**2
    p["L2"] = 0.039 * (max(isys, out / 3.45) ** 2 + 0.35**2 / 12)
    p["U6"] = pin - out - p["L2"]
    il = 0 if race else i + isys
    p["L1"] = 0 if race else 0.052 * (il**2 + 0.40**2 / 12)
    buck = sys * il / 0.89
    p["U2"] = 0.030 * i * i + buck - sys * il - p["L1"]
    usb = (5 - np.sqrt(25 - 4 * 0.02017 * buck)) / (2 * 0.02017)
    p["VBUS"] = 0.02017 * usb**2
    assert min(p.values()) >= 0
    assert (
        abs(
            sum(p.values())
            + 4.95 * lcd
            + 3.45 * 0.04
            - p["U11"]
            + (3.7 * i if not race else -3.3 * i)
            - 5 * usb
        )
        < 1e-8
    )
    return p, np.array([i, usb, sys, il, isys, out, pin, out / pin])


imax = brentq(lambda i: power("A", i)[1][1] - 2, 0, 1.5)
cases = {c: power(c, 2 if c == "D" else 1.5) for c in "ABCD"}
cases.update(E=power("A", imax), F=power("C", 0.96), G=power("C", 0), H=power("D", 2, 0.085, 0.050))


# Solve the reduced racing load using the same conversion efficiency.
def balance(i):
    a = power("B", i, reduced=True)[1]
    return a[-1] - cases["B"][1][-1]


cases["J"] = power("B", brentq(balance, 0.77, 1.5), reduced=True)
powers = {k: v[0] for k, v in cases.items()}
powers["I"] = {"F1": 1}
for k, (p, stats) in cases.items():
    print(k, stats.round(5), round(sum(p.values()), 5))
print({k: [round(p[k] * 1000, 3) for p in list(powers.values())[:4]] for k in powers["A"]})
B = np.zeros((4 * n, len(powers)))
for k in powers["A"]:
    l = pos.get(k, (0, 0, 0))[2]
    w = weight(k)[valid]
    B[l * n : (l + 1) * n] += np.outer(w / w.sum(), [p.get(k, 0) for p in powers.values()])
assert np.allclose(B.sum(axis=0), list(map(lambda p: sum(p.values()), powers.values())))


def matrix(t):
    edges = []
    dz = np.array([0.0994, 1.265, 0.0994])
    fr = np.array([dz[0], dz[:2].sum(), dz[1:].sum(), dz[-1]]) * 0.5
    for l, th in enumerate([35, t, t, 35]):
        s = 385 * th * 1e-6 * cu[l] + 0.30 * fr[l] * 1e-3
        for axis in (0, 1):
            a = np.arange(s.shape[axis] - 1)
            j, k = index.take(a, axis), index.take(a + 1, axis)
            ok = (j >= 0) & (k >= 0)
            u, v = s.take(a, axis)[ok], s.take(a + 1, axis)[ok]
            edges.append((l * n + j[ok], l * n + k[ok], 2 * u * v / (u + v)))
        if l == 3:
            break
        g = np.full(n, 0.30 * 0.5**2 * 1e-3 / dz[l])
        for r in via:
            j = index[int(r["y_mm"] * 2), int(r["x_mm"] * 2)]
            assert j >= 0
            g[j] += 385 * np.pi * r["drill_mm"] * 0.020 * 1e-3 / dz[l]
        edges.append((l * n + np.arange(n), (l + 1) * n + np.arange(n), g))
    a, b, g = map(np.concatenate, zip(*edges))
    return coo_matrix(
        (np.r_[g, g, -g, -g], (np.r_[a, b, a, b], np.r_[a, b, b, a])), shape=(4 * n, 4 * n)
    ).tocsc()


sink = np.repeat([1.0, 0, 0, 1.0], n) * 0.25e-6
results = {}
for foil in [15.2, 17.5]:
    M = matrix(foil)
    for h in [5, 6, 10, 12]:
        A = M + diags(h * sink, format="csc")
        T = splu(A, permc_spec="MMD_AT_PLUS_A").solve(B)
        err = abs(h * sink @ T - B.sum(axis=0)).max()
        print(
            foil,
            h,
            "energy error W",
            err,
            "max residual",
            abs(A @ T - B).max(),
            "elapsed",
            time.time() - start,
            flush=True,
        )
        assert err < 1e-7
        for c, t in zip(powers, T.T):
            arr = np.full((2, *x.shape), np.nan)
            arr[:, valid] = t.reshape(4, n)[[0, 3]]
            results[f"{c}_{foil}_{h}"] = arr

# Local temperatures and U5 edge gradients
maps = results
R = dict(U2=11.9, U6=17, U7=54.4, U8=31, L1=100, L2=100, Q2=80, Q3=80, U11=55, U4=30)
regions = {k: weight(k) for k in powers["A"]}
regions.update(
    F1=land("F1") + rect(28.5, 19.3, 4.73, 3.41),
    U5=rect(63.1, 36, 3, 2.5),
    BT1=(np.hypot(x - 70, y - 52) <= 6.25) * valid,
    J5=rect(70, 26.37, 82.5, 25),
    JP=land("J5_1"),
    JN=land("J5_2"),
)
rows = [
    ("A", 25, 10),
    ("A", 50, 5),
    ("B", 50, 5),
    ("C", 40, 5),
    ("C", 50, 5),
    ("D", 25, 10),
    ("D", 50, 5),
]


def calc(c, amb, h, t=15.2):
    T = maps[f"{c}_{t}_{h}"] + amb
    s = {}
    for k, w in regions.items():
        side = pos.get(k, (0, 0, 3 if k in ["JP", "JN"] else 0))[2] // 3
        p = T[side][w > 1e-8]
        s[k] = p.max()
        s[k + "avg"] = np.average(p, weights=w[w > 1e-8])
        s[k + "d"] = p.max() - p.min()
        if k in R:
            s[k + "j"] = s[k] + powers[c][k] * R[k]
        if k == "F1":
            s["bg"] = (T[0] - maps[f"I_{t}_{h}"][0] * powers[c]["F1"])[w > 1e-8].max()
            for key in ["bg", "F1"]:
                s[key + "hold"] = np.interp(
                    s[key],
                    [25, 40, 50, 60, 70, 85],
                    [3, 2.55, 2.28, 2.01, 1.61, 1.33],
                    right=np.nan,
                )
    for l in [0, 1]:
        ix = np.unravel_index(np.nanargmax(T[l]), x.shape)
        s["peak" + str(l)] = T[l][ix]
        s["at" + str(l)] = (float(x[ix]), float(y[ix]))
    s["peak"] = np.nanmax(T)
    return s


from scipy.interpolate import RegularGridInterpolator


def gradient(c, a, h):
    f = RegularGridInterpolator((y[:, 0], x[0]), maps[f"{c}_15.2_{h}"][0] + a)
    yy, xx = np.mgrid[34.75:37.25:51j, 61.6:64.6:61j]
    z = f((yy, xx))
    return z.max() - z.min(), (z[25, -1] - z[25, 0]) / 3, (z[-1, 30] - z[0, 30]) / 2.5


for c, a, h in rows:
    s = calc(c, a, h)
    print(
        c,
        a,
        h,
        {key: round(float(v), 3) for key, v in s.items() if not key.startswith("at")},
        "U5 delta, dx, dy",
        gradient(c, a, h),
    )
```

</details>

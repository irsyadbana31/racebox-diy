# Simulation #2 — RaceBox Phase 5.5 RF/USB (Dot VM)

**Status: interim, not a production release.** The updated full-board FDTD solve is underway. Do not interpret analytical or uncompleted full-wave results as production approval. No EasyEDA edits or order. Owner approved the clearly marked interim simulation-only checkpoint commit now; final results follow after full-board solves. The owner's latest instruction is actual grounded vias (no synthetic stitches), actual soldermask artwork, finer path/pad mesh, larger PML margins, and same geometry for both comparison meshes.

## Reproducibility and provenance

- GitHub checkout `de9bbce9c6498d1b904383134ec1d337f1aa1c80` (measured); Gerber ZIP SHA256 `fa926679e1f398e663413d14e66222c4e6715e5aeb776de3c4e818369739c802`. `SIM2_HANDOFF.md` read before modeling. Old Touchstone/numerical results not reused for calculations.
- Source-built, user-space: [openEMS-Project](https://github.com/thliebig/openEMS-Project) `f8375530ec6d85354495374125715657cde32a17`, openEMS `016ae13` (Python 0.37.0.post1.dev1+g016ae1362), CSXCAD `4cddef4` (Python 0.8.0.post1.dev1+g4cddef46e), [gerber2ems](https://github.com/antmicro/gerber2ems) `487f5478ff29cb54a08aacdbd948753000ba0773`, gerbonara 1.6.3, scikit-rf 2.3.0. Native HDF5 1.14.5, GCC 14.2, Boost 1.83. Built headless without sudo. `dot_sim2/rebuild_toolchain.sh`, `evidence/source-refs.txt`, logs and Python requirements are provided. gerber2ems package built/imported, but direct GTL parser fails `IndexError` at aperture macro and GBL fails `IndexError` at empty contour; therefore no fabricated gerber2ems impedance result. Used native openEMS API with independent Gerbonara parsing instead.
- VM measured 9 cores, 9.7 GiB RAM, no swap; one 2 s CPU sample at workload showed 3.4% steal (not a guarantee for whole run). AVX2 CPU engine temporal blocking greatly improved smaller-grid throughput versus older compressed SSE. Full-board model throughput remains limited by cell count, memory bandwidth, and very small timestep.

## Independently extracted Gerber geometry (measurement)

| Feature | Newly measured | Handoff reference |
|---|---|---|
| RF CPWG at y=55 | w=0.145010 mm, gaps 0.256536/0.256544 mm | 0.1450; 0.2566/0.2565 |
| J2 launch at y=62.5 | w=0.145010 mm, gaps 0.687068/0.688438 mm | 0.1450; 0.6867/0.6881 |
| USB at x=35 | w=0.178000 mm each, gap 0.202010, pitch 0.380010 | 0.1780, 0.2020, 0.3800 |
| RF / USB aperture overlap at specified cross-sectional rectangles | 0.0 mm² / 0.0 mm² | fully mask covered |
| J2 port area | 0.160 mm² signal and G2 overlap, G1 overlap 0 | G1 antipad verified |
| U4 port area | 0.120 mm² signal and G1 overlap | direct G1 reference verified |

Gerber arcs approximated to 1 µm maximum chord error. RF/USB route lengths and 0.025 µm CAD matched length delta are user-supplied handoff geometry (not independently remeasured from unavailable Line.json). Component box contacts verified on both intended named copper islands; see `port_lumped_geometry_check.json`.

**Critical correction:** full-board graph connects plated drill centers across actual copper layers and seeds named FPT GND pads. It finds one coherent ground root, 125 deduplicated grounded plated holes (123 stitching vias, 2 PTH), no named net conflict. All 125 contact all four layers. Within requested RF ROI, 12 of the 13 handoff-listed vias are GND. At (115.694,49.072) mm the via belongs to `CHIP_EN`, not GND. **LCD_CS at (25,41.8) mm is root `LCD_CS`, is_gnd=false**; both USB signal nets separately verified. Do not treat position or presence of a via as evidence of GND. `dot_sim2/ground_network_check.json`, `gerber_geometry/fullground_vias.json` are reproducible evidence. Initial crop model was superseded for this reason and for the owner's instruction against synthetic stitching.

## Improved full-board EM model (underway)

`full_model.py`: actual board-wide GND copper and all 125 classified grounded holes; no synthetic vias. RF ports at physical J2 and U4.11, all handoff lumped boxes at actual pad gaps. PCB nominal stack from owner/handoff: outer Cu 35 µm, inner Cu 17.5 µm nominal, prepreg 99.4 µm Dk 4.1, core 1.265 mm Dk 4.6, tanδ 0.020. JLC's published calculator documentation notes 15.2 µm processed 0.5 oz inner copper, different from user's 17.5 µm nominal; both comparison meshes intentionally use the requested nominal 17.5 µm. Frequency-fixed equivalent dielectric conductivity at 1.57542 GHz RF / 1 GHz USB. Component assumptions: D7 0.1 pF; L4 27 nH parallel 0.32462 pF (calculated from 1.7 GHz SRF) and 3 kΩ loss; C21 100 nF ideal, C15 100 pF, R43/R42 300 Ω and R41 18 Ω. Package S-parameter/ESL/SRF data are not provided for C21/C15/resistors; this is a simplification. Ports terminate 50 Ω. Connector body/coax and actual antenna/receiver S1P are absent; separately bracketed below.

Mask implemented from exact GTS/GBS Gerber openings via Boolean coverage, then meshed; step-conformal overlay 30.5 µm above exposed substrate and 15.2 µm above copper, Er 3.8. No uniform mask box. Remaining approximations: finite Cartesian cell sampling of copper and aperture boundaries; PEC (no conductor or roughness loss); actual via coordinates and ground identity, solid PEC equivalent with assumed 25 µm plating and grid quantization. Near RF path fine grid, far-board ground intentionally graded coarsely; far via center can snap up to 1.21 mm (measured medium mesh), so full-board global mode prediction has unresolved spatial uncertainty. Exact via bore/annulus and non-RF copper not all resolved, CHIP_EN conductor omitted not grounded; USB pair and LCD_CS included separately in proposed local USB target; unrelated signal nets removed rather than grounded. Contract rounded R8 outline (NPTH omitted). PML_12 with pre-PML air ~16.5 mm XY, ~9.34 mm Z. No fake grounds. Pad geometry source exact, mesh quantized; port/lumped approximations remain.

| Run | Actual solver mesh cells | dt fs | Preflight | Time-domain solve |
|---|---:|---:|---|---|
| Fullboard RF medium, mask | 11,310,300 | 21.1827 | zero unused primitives, zero signal-GND touch | P1/P2 each capped at 300k steps, −17.50/−22.19 dB; both nonconverged; extended P1 started |
| Fullboard RF fine, same material/geometry | 16,983,792 | 20.4028 | setup-only, zero unused primitives, zero signal-GND touch | pending |
| Fullboard USB medium mask | 6,223,425 | 23.5678 | setup-only, 0 unused; DP, DM and LCD_CS each one connected part / zero GND-touch cells | pending |

An earlier 2.21163M-cell crop P1 stopped after persistent oscillatory energy decay before −40 dB; compact 1.49164M synthetic-stitch P1 reached single −40.88 dB after 112,096 steps (256.15 s), but **retired**: not the owner-requested geometry. Do not compare its RF S-values or use it as release evidence. Earlier coarse CPWG bare-air diagnostic used actual straight trace/crop, no synthetic stitching, converged both ports; it is a standalone line estimate, not the revised full-board RF chain.

### Checkpoint 2027-01-01 01:30 WIB — medium RF P1 completed, failed convergence

The revised full-board medium P1 hit its configured 300,000-step cap (6.35482 ns of simulated time) after 4,169.536 s (69.49 min, 813.781 MC/s average). It ended at −17.50 dB versus the −40 dB requirement, with persistent late oscillation and zero unused primitives. Peak recorded probe voltages were 6.297 mV / 4.699 mV. This is a **nonconverged diagnostic**, not a valid two-port result, and is excluded from the comparison and Touchstone release. The raw port files, waves, solver statistics and explicit `nonconverged.json` are saved in `dot_sim2/runs/fullboard_rf_medium_mask_er3.8/p1/`; complete log in `dot_sim2/evidence/fullboard_rf_medium_mask_er3.8-p1.log`. P2 started 2026-12-31 18:27:58 UTC on the same model. No board edits. The validator's runtime pattern now also accepts the solver's scientific-notation cell count; this does not change the required −40 dB threshold or validate P1.

The limited physical time window and prolonged global energy oscillation are the present bottleneck, not a claim that the nominal circuit is defective. A longer observation window and investigation of the persistent energy are needed before accepting the full-board model. The independent 2D and circuit screening remain estimates.

### Checkpoint 2027-01-01 02:31 WIB — both medium ports failed the 300k cap, extended run started

Medium P2 completed 300,000 steps (6.35482 ns) in 3,665.245 s (~61.1 min, 925.747 MC/s); final energy −22.19 dB versus −40 dB, zero unused primitives. Peak measured probe voltages 3.299 mV and 4.784 mV. Both ports' current wave data are explicitly saved as diagnostics, not validated S-parameters. P2's `nonconverged.json` contains windowed late-energy maxima and provenance. A 6.35 ns record leaves persistent slowly decaying energy, so neither medium-port S-column is accepted. Do not compare the nonconverged result to the old reported return loss as though it were accurate.

The standard queue was paused **only before new solver starts**, after P2 finished normally. A new, tagged medium P1 run with identical geometry and materials, max 1,500,000 steps (31.77 ns), unchanged −40 dB criterion, started 2026-12-31 19:31:03 UTC. Existing raw results were not overwritten. At the observed throughput this cap could take roughly 5–6 hours, potentially less if the criterion is reached earlier. It is not yet a validated run. Exact command and plan are in the handoff.

## Three-way impedance comparison (simulation/estimate, not bench measurement)

| Structure | Fresh openEMS 3D | Fresh 2D electrostatic FDM | Handoff reference (JLC stackup / calibrated 2D) |
|---|---|---|---|
| RF CPWG bare air | 43.64 + j0.50 Ω (cropped straight-line, converged both ports; ABCD-derived) | 53.77 Ω (2.5 µm), 52.31 Ω (5 µm) | 54.74 Ω |
| RF CPWG mask | Improved full-board RF chain is not a uniform line; full solve pending | 50.42 Ω (2.5 µm), 49.04 Ω (5 µm) | 51.32 Ω |
| USB pair bare | Full 4-port pending | 89.12 Ω (2.5 µm), 88.31 Ω (5 µm) | 92.44 Ω |
| USB pair mask | Full 4-port pending | 83.41 Ω (2.5 µm), 82.59 Ω (5 µm) | 86.36 Ω |

CPWG 3D: 276,900 cells, dt 36.2736 fs; P1/P2 each 45,580 steps and −46.40/−46.41 dB, 325.725/328.958 s, zero unused primitives, maximum port voltage <0.001 V, reciprocity complex amplitude difference 1.57e-6. Fresh `.s2p`, CSV and plot in `dot_sim2/results`. 3D Zchar sqrt(B/C) of short line with lumped port loading is not a de-embedded infinite uniform CPWG; differences from 2D may be port discontinuity, finite domain, 3D field geometry and raster/PEC. At 1.57542 GHz 3D port 1 S11 −29.44 dB, S21 −0.0258 dB. The 2D solver uses a 4 mm × 1.2 mm cross-section domain, finite-volume electrostatics, finite Cu thickness, step-conformal mask; 2.5 µm refinement still moves nominal ~0.8–1.4 Ω. The handoff numbers are quoted as user-supplied/calculator-calibrated references, not independently obtained vendor guarantees. 2D does not predict launch resonances/crosstalk, 3D model not a production validation.

## Manufacturing sensitivity — independent 2D and circuit surrogate (not full-wave corners)

78 deterministic 2D scenarios (64 simultaneous broad process corners + nominal + single-factor cases, 10 µm mesh). Refined nominal and both extrema to 5 µm, then 2.5 µm. Exact raw rows and refinement in JSON; no old results used to calculate. Max/min are sampled corners, not statistical yield. Sources/ranges:

| Variable | Range/model | Provenance |
|---|---|---|
| Trace etched width | ±20% of designed width; gaps move with symmetric etch at fixed pitch | [JLCPCB rigid capabilities](https://jlcpcb.com/capabilities/Capabilities?type=1) published track tolerance; correlated gap change assumed |
| Prepreg height | 89.46–109.34 µm | engineering ±10% stress assumption around 99.4; JLC publishes total board thickness ±10% but **not** this layer-specific tolerance |
| Prepreg Dk | 3.9–4.3 | engineering ±0.2 stress; no verified 3313 lot Dk min/max; request supplier |
| Outer Cu | 28–42 µm | engineering ±20% stress, not a guaranteed finished Cu spec |
| Soldermask | Er 3.5–3.8, exposed substrate 25–35 µm, over copper 10–30 µm, ±25 µm XY registration | [JLC mask calculator guide](https://jlcpcb.com/help/article/user-guide-to-the-jlcpcb-impedance-calculator) nominal Er 3.8/15.2 µm over trace; [JLC mask expansion guide](https://jlcpcb.com/blog/pcb-solder-mask-expansion-guide) 10–30 µm and ±0.02–0.025 mm; substrate range assumed |

Refined 2.5 µm adverse corners: RF Z0 **41.46–61.71 Ω**; launch **42.07–62.28 Ω**; USB **67.30–105.58 Ω** versus specified 90 Ω ±15% (76.5–103.5 Ω). Both sides fail USB design window. Nominal USB 83.41 Ω. Refined bounds are selected extrema from coarse corner sweep, not proof all continuous combinations bounded. ±20% single-factor width on nominal process gives RF 43.79–53.73 Ω, USB 71.37–94.37 Ω (10 µm). Height single-factor gives RF 46.83–52.80, USB 76.98–85.92; Dk ~49.05–50.92 RF, USB 80.28–83.25. Width and prepreg are principal risks; mask thickness/dielectric and physical Cu smaller under tested assumptions. A ±25 µm shift in either direction of actual topmask apertures did not expose the sampled straight RF trace (all nine intersections 0 mm²). This does not imply pad/connector mask registration benign everywhere. Exact fabrication guarantees require actual order-specific Dk/height/Cu/etch measurements or vendor written limits; [JLC standard laminate guide](https://jlcpcb.com/help/article/multi-layer-pcb-standard-laminated-structures), [controlled impedance info](https://jlcpcb.com/impedance). Do not equate a generic trace-width tolerance with a guaranteed impedance tolerance or assume precision service is selected.

Candidate USB screening only (no edits): at fixed 0.38001 mm pitch, width 0.155 mm / gap 0.22501 mm gives nominal 90.26 Ω on 5 µm grid; broad ±20% width process corners 72.60–113.79 Ω, even assumed ±10% width still 77.80–105.40 Ω. Geometry alone cannot guarantee this broad stackup envelope; request actual impedance control and then tune from confirmed process. Do not treat this candidate as an approved routing change. CAD length delta 0.025 µm and εeff≈3.05 yields calculated length-only skew 0.000146 ps (ΔL√εeff/c); negligible relative to 480 Mb/s UI~2083 ps. Fabrication-asymmetric dielectric/width/via/connector delay is not bounded by that CAD difference. No claim of USB compliance or an eye diagram.

### RF circuit-level tolerance sensitivity (surrogate)

Fresh FDM Z0/εeff feeds ABCD transmission lines of handoff-reported lengths; lumped RF network, estimated skin/dielectric attenuation, J2 launch and U4 pad shunt capacitance approximation. Not calibrated to nonconverged 3D chain. Components: L4 27 nH ±5%, SRF >=1.7 GHz per repo `C12669_LQG15HS27NJ02D.pdf`; SRF upper 2.5 GHz and Rp 1.5–6 kΩ engineering stress (no lot distribution). C15 100 pF ±5% per repo `C1546_0402CG101J500NT.pdf`, R41/R42/R43 ±1% per `UNI-ROYAL_0402WGF-Series_Shared.pdf`. D7 0.1 pF typical, 0.15 pF max at 1 MHz, [Nexperia datasheet](https://assets.nexperia.com/documents/data-sheet/PESD5V0R1BSF.pdf); 0.07 pF lower stress estimate (not spec), RF maximum/bias dependence unknown. Connector modeled series L 0.2–0.8 nH and shunt C 0.10–0.35 pF engineering estimate; J2 pad has real G1 antipad, G2 overlap; U4 pad approximation C=ε0DkA/h ≈0.584 pF at nominal, ±20% scale stress. No measured connector or antenna S-file. Line losses use PEC-free analytical skin estimate with 1.3 return factor assumed; no roughness validation.

| Screening group | Cases | Worst S11 dB (highest) | Lowest S21 dB |
|---|---:|---:|---:|
| Nominal surrogate | 1 | −25.07 | −3.51 |
| Manufacturing | 78 | −13.52 | −3.94 |
| Component corners | 256 | −23.17 | −3.61 |
| Connector/pad corners | 8 | −19.93 | −3.56 |
| Crossed manufacturing/component/connector | 133,120 | −12.09 | −4.12 |

All four specified GNSS frequencies included; JSON contains frequency-specific extrema, exact worst corner, and full provenance. Nominal model's unusually good return loss is **not reliable compared with full-wave/pad return loss**; do not promote its worst-case to certified 3D. Pi pad ideal alone yields −2.995 dB insertion loss, expected deliberate attenuation; ±1% resistors comparatively small effect. No PCB change authorized.

The 2.5 µm bare CPWG differs from handoff 54.74 Ω by −0.97 Ω (−1.8%); nominal masked RF differs by −0.90 Ω (−1.75%), masked USB by −2.95 Ω (−3.4%). Fresh converged crop 3D bare line differs from fresh 2D by −10.14 Ω (−18.9%) in real characteristic impedance; this is unresolved model/port discretization discrepancy, not a copper-change authorization.

Antenna/receiver mismatch: active QU1712B LNA/cable is not a guaranteed ideal 50 Ω source. [u-blox NEO-M9N datasheet](https://content.u-blox.com/sites/default/files/NEO-M9N-00B_DataSheet_UBX-19014285.pdf) gives nominal 50 Ω input, not complex tolerance; antenna manufacturer S1P unavailable. Illustrative |ΓS| and |ΓL| ≤1/3 (VSWR ≤2, arbitrary phase; real-only range 25–100 Ω, complex allowed). Matched-reference circuit S-parameters themselves do not change with attached loads. Computed load-dependent Γin and transducer power gain, not misleadingly re-labeled S21. On nominal network 1,089 phase grid combinations produced worst |Γin| −13.78 dB, transducer gain −5.32 to −3.47 dB. Joint 60,000 deterministic-seed sampled cases across process/parts/connector and source/load gave observed worst Γin −8.74 dB and min gain −6.31 dB; not guaranteed extrema. Actual QU1712B and NEO-M9N S1P under correct bias and cable/connector geometry are needed for a defensible worst-case.

### Preliminary ranked production-margin priorities

1. **USB controlled-impedance process/geometry:** current nominal is below center and generic etch/height stress violates both bounds. Re-center with vendor's confirmed finished trace/space and layer thickness; require impedance-controlled order, tolerance confirmation and matched coupon/TDR. Candidate 0.155/0.225 is simulation screening only; do not blindly adopt. Even assumed ±10% width plus other broad stresses is insufficient to guarantee high bound. No prototype does not remove need for coupon/first-article electrical acceptance before release of production units.
2. **RF launch and load/antenna environment:** actual SMA transition, G1 antipad, pads and active antenna+receiver mismatch dominate uncertainty compared with passive tolerance. Obtain actual connector/cable and active LNA output/receiver S1P; use full-wave converged result to decide anti-pad and launch optimization, not the surrogate's apparent −25 dB nominal. Preserve RF 50 Ω grounded CPWG, no new matching PCB edit until evidence and owner approval.
3. **RF process width/prepreg:** large cross-section Z0 range (~41–62 Ω) under unconfirmed stress. Use vendor controlled 50 Ω process and same material/coupon; tune with actual stack, avoid changing 0.145 mm trace from a nonconverged 3D result.
4. **L4/package models:** 1.7 GHz minimum SRF near 1.7 GHz frequency, real package Q and parasitics unknown. Get vendor RF S-model and verify bias-T notch/gain. D7 small nominal capacitance and ±1% pi resistors show modest ideal circuit impact under sampled assumptions. C15/C21 real ESL not yet verified. Do not change intentional pad loss unless link budget supports it.
5. **Mask registration and CAD matching:** sampled ±25 µm aperture offset leaves straight RF section covered; 2D mask Er/thickness smaller effect than etch. CAD USB length mismatch negligible; actual asymmetric process/connector stack still requires signal integrity verification. These are robust *within tested assumptions*, not universal qualification.

**Fabrication decision:** HOLD, not release-ready on simulation evidence. A no-prototype plan still needs vendor controlled impedance/coupon, actual component availability, documented thermal checks of the revised U2/U6 lands and stencil and visual sign-off, electrical/thermal/fault qualification and first-article screening as appropriate to production. Prior independently documented bench/U8 holds remain; RF/USB screening cannot waive them. No EasyEDA edits or purchasing.

## Remaining work before final 3D validity statement

Complete both ports on medium and fine identical improved full-board RF model, with −40 dB global energy, zero unused primitives, port amplitudes and reciprocal/passive verification; then full USB four excitations in air/mask, actual 3D tolerance corners and mask coverage sweep, and compare valid S11/S21/S12/S22 and Zin at GNSS points. Crop-only models retired as requested. `dot_sim2/run_full.sh` is a continuation driver; no unvalidated `.npz` or old Touchstone should be treated as a converged result. Duration governed by actual FDTD grid (>11M cells); no false full-wave claim.

### 2027-01-01 03:01 WIB interruption recovery

The first extended P1 attempt stopped at 130,680 steps without a completed solver record. It is archived as interrupted and invalid, not merged with any other run; the same 1.5M-step model was restarted from scratch. No evidence of VM filesystem loss, and no precise interruption reason established.

### 2027-01-01 07:30 WIB extended medium RF P1 result

Native openEMS stopping criterion reached −40.78 dB at 1,321,320 steps on the full-board medium grid (11,310,300 cells, dt 21.1827 fs; simulated 27.99 ns; 15,621.5 s wall solver runtime, 956.662 MC/s). Zero unused primitives; both voltage probes nonzero; single-excitation validator passed. Energy had oscillatory decay; this result meets native termination but does not independently demonstrate sustained decay or mesh convergence. P2 is being run on the same tagged model, so no complete two-port Touchstone or final comparison is claimed. Fine and USB remain pending.

07:46 WIB update: medium extended P2 interrupted after 52,635 steps without final stats. Invalid partial evidence archived; same model retried once, no change to the P1 result or acceptance criteria. No complete RF matrix yet.

### 2027-01-01 08:31 WIB status: valid single RF excitation, full solve blocked

The P2 retry also stopped without final results (194,205 steps, 39m32s, −25.02 dB). The command session disappeared; no host-level exit/signal evidence available. The cause remains unknown, not a proven OOM, quota or VM restart. Partial P2 evidence is archived separately and invalid. No third identical retry was launched.

Independent offline quality checks on the extended P1 archive: 303 exact frequency points, all complex wave arrays finite, four expected probe traces each 729 finite time samples with nonzero peak, minimum incident amplitude 56.9% of maximum across 1–2.5 GHz, reconstruction error 1.24e−16; maximum summed outgoing power fraction 0.5624 (one driven port only). Native −40.78 dB stop passed. **Single-excitation simulation diagnostics; no full matrix, reciprocity or medium/fine comparison yet.**

| Frequency GHz | S11 dB | S21 dB | Zin J2 Ω |
|---:|---:|---:|---:|
| 1.559 | −11.071 | −3.387 | 31.568 + j13.983 |
| 1.57542 | −11.040 | −3.389 | 31.604 + j14.197 |
| 1.610 | −10.991 | −3.397 | 31.706 + j14.621 |
| 1.700 | −10.924 | −3.401 | 32.088 + j15.608 |

At 1.57542 GHz, versus previous coarse 0.362M/0.673M runs: S11 is 2.47/1.23 dB more negative, S21 is 1.06/0.75 dB less attenuated, and Zin real and imaginary components are higher (+8.40/+5.10 Ω real and +8.30/+6.10 Ω imaginary respectively). This is a limited comparison of a valid medium-model column, not confirmation of full mesh convergence or a guaranteed production result. S12/S22 and Zin U4 unavailable; USB 3D incomplete. Manufacturing corner screens and production HOLD remain as above. No board edits.

## 2027-01-01 14:30 WIB: medium RF two-port simulation completed

Both medium excitations used identical 11,310,300-cell physical model (354 × 426 × 75), f0=1.75 GHz, fc=1.50 GHz, PML_12, dt=21.1827 fs. P1 reached −40.78 dB at 1,321,320 steps (27.99 ns, 15,621.5 s). Supervised P2 reached −41.35 dB at 889,350 steps (18.84 ns, 9,993.14 s, 1,006.57 MC/s), exit status 0. Both had zero unused primitives and finite nonzero probes. P2's earlier interrupted attempts remain separate invalid evidence. Neither criterion implies strict monotonic energy decay or final mesh convergence.

| GHz | S11 dB | S21 dB | S12 dB | S22 dB | Zin J2 Ω | Zin U4 Ω |
|---:|---:|---:|---:|---:|---:|---:|
| 1.559 | −11.071 | −3.387 | −3.360 | −14.771 | 31.568+j13.983 | 34.656−j1.884 |
| 1.57542 | −11.040 | −3.389 | −3.364 | −14.853 | 31.604+j14.197 | 34.758−j1.661 |
| 1.610 | −10.991 | −3.397 | −3.371 | −15.079 | 31.706+j14.621 | 35.054−j1.141 |
| 1.700 | −10.924 | −3.401 | −3.382 | −15.782 | 32.088+j15.608 | 36.020+j0.069 |

P2 minimum relative incident amplitude 0.56835, wave reconstruction residual 1.13e−16, 491 samples per raw trace. Paired model/config matched exactly except intentional port excitation, IDs/display colors and elapsed runtime. The 303-point complex matrix has maximum singular value 0.85156 (2.5 GHz), so passive over sampled band; maximum complex reciprocity discrepancy |S21−S12| = 0.02809 at 2.45 GHz, at L1 0.01339 and magnitude difference 0.02469 dB. This is within the provisional 0.03 absolute preliminary screen, **not exact reciprocity**, and no symmetry or passivity enforced; do not mistake the screen for production spec. 50 Ω S2P round trip exact. Offline same-probe multi-cutoff DFT reproduces full records; at 90% time worst full-band complex change P1 0.00303, P2 0.00244 relative to full record. At 95% P1 0.00257, P2 0.00216. They indicate modest late-time sensitivity but are not absolute error bounds and do not waive fine-mask comparison. Prior coarse comparison at L1 as above: S11 −11.04 vs −8.57/−9.81 dB; S21 −3.39 vs −4.45/−4.14 dB. Medium result does not certify production robustness or mesh convergence.

Artifacts: `dot_sim2/results/fullboard_rf_medium_mask_er3.8_long1500000.{s2p,csv,png}`, `..._matrix_qa.json`, and `check_rf_matrix.py`. The fine model will use the owner-requested narrower fc=0.90 GHz, setup-only grid 406×504×83 = 16,983,792 cells, dt 20.4028 fs; cap 1.6M steps ≈32.64 ns. Distinct excitation makes this a mesh-plus-excitation comparison; if material discrepancy, a same-pulse medium control is needed. USB four-port and RF air remain outstanding. Production HOLD remains.

## 2027-01-01 20:40 WIB: fine RF P1 stopped by owner; Sim #2 closed at partial scope

The fine-mask RF P1 run (16,983,792 cells, 406×504×83; dt 20.4028 fs, f0 1.75 GHz, fc 0.90 GHz, cap 1.6M, 8 threads) recorded a minimum sampled energy of −39.96 dB at timestep 1,102,347 (5h00m40s). The owner explicitly requested stop at a minimum sampled −39.95 dB. Ctrl-C returned session exit code 130; last recorded step 1,356,557, runtime 22,023.9 s (6h07m03s), energy −29.69 dB, about 27.68 ns simulated. No native −40 dB termination or final stats/validation; the oscillatory dip does not certify converged results. Raw probes/config/geometry/logs preserved as nonconverged diagnostic evidence only; no fine S-parameter result or completed two-port matrix is claimed.

Reproduce the stopped run setup from repo root with `SIM2_DEV_ROOT=/path/to/sim2-dev bash hardware/sim/dot_sim2/run_rf_band.sh fine 1 1600000 mask` (fresh output path; do not rerun the owner-stopped case without permission). Evidence: `dot_sim2/runs/fullboard_rf_fine_mask_er3.8_long1600000_fc0p90/p1/nonconverged.json`, raw probes and matching evidence logs. Medium two-port matrix remains the completed validated numerical result, with the limitations and production HOLD above. Per owner direction, fine P2, RF air, USB 3D and further RF reruns are deferred; no fine mesh-convergence claim or production release. Next task is Simulation #4; no board changes.

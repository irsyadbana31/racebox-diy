# RaceBox Phase 5.5 — Dot VM simulation #2 handoff / save-state

**This document is being maintained alongside the simulation. As of this checkpoint, full-board RF is running; it is not a completed release.** Owner explicitly approved a separate interim checkpoint push now, followed by the final full-board RF result commit on `origin/main`. Scope `hardware/sim/` only. No PCB / EasyEDA / BOM updates or orders. Fabrication remains held until owner review and appropriate qualification.

## 1. Reproducible source and environment

- RaceBox HEAD `de9bbce9c6498d1b904383134ec1d337f1aa1c80`; original Phase 5.5 Gerber SHA-256 `fa926679e1f398e663413d14e66222c4e6715e5aeb776de3c4e818369739c802`. Source `hardware/output/pcb1-phase5.5-tuned-20261231/Gerber_PCB1.zip`. Read root AGENTS.md and `hardware/sim/SIM2_HANDOFF.md`. Note root agent router's archived Phase 4.3 pointers do not override owner's explicit tuned Phase 5.5 ticket.
- Dot VM observed Debian 13 x86_64, 9 logical CPU cores, 9.7 GiB RAM, no swap, ~60 GiB workspace free initially, no sudo; ephemeral local runtime. One measured 2s FDTD workload sample: CPU steal 3.4%, busy ~85.4%; samples not a continuous guarantee. Prior VPS handoff steal ~80% is prior-run comparison only. User-space compiler GCC 14.2.0, source build release mode with Ninja/CMake, no GUI.
- openEMS-Project `f8375530ec6d85354495374125715657cde32a17`, openEMS `016ae1362eaaaeac8c166a1810144afb3f824927`, CSXCAD `4cddef46e664c54f1f52dcc203c4e61a82565639`, fparser `4b9c845b449b520c4b8c5f23c74cd04820084f81`, gerber2ems `487f5478ff29cb54a08aacdbd948753000ba0773`. Native openEMS 016ae13, CSXCAD 4cddef4, HDF5 1.14.5, TinyXML 2.6.2, Boost 1.83, zlib 1.3.1. Python venv openEMS 0.37.0.post1.dev1+g016ae1362, CSXCAD 0.8.0.post1.dev1+g4cddef46e, Gerbonara 1.6.3, scikit-rf 2.3.0. `dot_sim2/evidence/source-refs.txt`, compiler logs and `python-requirements.txt` record exact inputs. Debian dev packages extracted into writable prefix, no sudo. `rebuild_toolchain.sh` reconstructs source build; source commits pinned, package indexes/current published packages may change. Solver data not borrowed from old handoff.
- Default compressed SSE engine measured ~110–180 MC/s and 50–80 steps/s on the 2.21M-cell first crop. New source CPU AVX2 temporal-blocked engine reached ~650 MC/s/~440 steps/s on ~1.49M crop, and ~700–845 MC/s/~60–75 steps/s on full board 11.31M cells in initial observation. Per-run stats are in logs. CPUs sampled, not a fixed throughput promise.
- gerber2ems source was built and CLI started. Stock parser independently failed against GTL with macro `IndexError` and GBL with empty contour `IndexError`. Do not label direct Gerbonara/openEMS results as native gerber2ems solver output.

## 2. Geometry and corrected ground classification

`geometry.py`: Gerbonara primitives converted to Shapely polygons (1 µm max arc chord error), Boolean fill/polarity, separate copper and soldermask layers. Source Gerber measurement results `gerber_measurements.json`, `port_lumped_geometry_check.json`. `ground_network.py`: whole-board copper connected components across all four layers joined at centers of actual plated holes; GND seed roots from named FlyingProbeTesting pads; non-GND root conflicts rejected. 788 plated drill records across two drill exports include duplicates; 125 unique GND holes, 123 stitching vias + 2 plated through holes. All 125 touch all four ground layers, one graph ground root, no named-net conflict. **The via (115.694,49.072) mm is CHIP_EN, not GND. LCD_CS at (25,41.8) mm is LCD_CS, not GND.** USB DP/DM independently classified not GND. Initial handoff 13 RF vias actually includes one CHIP_EN; new model has 12 actual GND holes within RF ROI and whole-board verified 125. LCD_CS is discretized as separate floating named conductor in USB model; never added to GND. Actual PTH graph is neither guessed via count nor geographic polygon seed.

## 3. Model and assumptions

- The current fidelity path is `full_model.py` only: board-wide actual GND planes, genuine ground vias from drill and FPT graph, no artificial via stitching. RF includes actual selected four top copper nets ANT/AC/IN/BIAS and the exact seven lumped component positions/model in `model.py`. J2 port G1 antipad preserved, G2 reference; U4 G1 reference; 50 Ω ports. USB intended separate 4 excitation ports at requested crop reference planes, actual grounded global copper, DP/DM and nearby LCD_CS distinct. No unrelated net grounded.
- Both RF comparison meshes use identical geometry and material assumptions: 35 µm outer copper, 17.5 µm nominal inner (user specified, JLC calculator notes finished 15.2 µm; discrepancy documented), 99.4 µm prepreg Dk 4.1, 1.265 mm core Dk 4.6, tanδ .020. D7 0.1 pF, L4 27 nH || 0.32462 pF || 3 kΩ (SRF 1.7 GHz assumption), C21 100 nF ideal, C15 100 pF ideal, pi resistors 300/18/300 Ω. Real package S-data and ESL unknown. Top/bottom soldermask from Boolean Gerber openings, step-conformal thickness 30.5 µm on exposed substrate /15.2 µm above copper, Er3.8, not uniform box. PML_12, ~16.5 mm XY and 9.3 mm Z pre-PML air. End criterion 1e-4 (-40 dB total energy), max 300k steps.
- Remaining approximations: finite Cartesian sampling of actual shape; PEC copper (3D conductor/roughness loss absent), actual vias represented by solid PEC equivalent, assumed 25 µm plating and grid quantization, max medium far-field via center displacement 1.21 mm, near RF much finer (all offsets in config). Contract R8 outline, omitted NPTH and unrelated non-GND copper/networks; CHIP_EN omitted (not grounded); floating LCD_CS termination unknown. Soldermask aperture shape and coating thickness discretized; exact real topographic soldermask conformality and registration not measured. Dielectric loss equivalent conductivity calibrated at a single reference f, no dispersive vendor Dk. Ideal lumped components and source/load ports; no full connector/coax/antenna package model. PCB release cannot rely on incomplete solver evidence; independent 2D and ABCD screening separately labeled.

## 4. Mesh execution ledger

| Run | Solver cells | dt fs | Steps | Energy decay dB | Runtime (solver) | Disposition |
|---|---:|---:|---:|---:|---:|---|
| Initial RF crop medium, P1 | 2,211,632 | 43.10 | ~50k | fluctuating −28…−32 | ~14 min before interrupted | nonconverged, superseded; included wrong CHIP_EN via from handoff |
| Initial fine crop setup | 3,705,988 | 40.55 | 0 | — | setup only | superseded |
| Cropped CPWG bare P1 | 276,900 | 36.2736 | 45,580 | −46.40 | 325.725 s | converged, standalone diagnostic, not final fullboard |
| Cropped CPWG bare P2 | 276,900 | 36.2736 | 45,580 | −46.41 | 328.958 s | converged, standalone diagnostic |
| Compact synthetic stitch RF P1 | 1,491,639 | 42.5447 | 112,096 | −40.88 (single threshold crossing after oscillatory plateau) | 256.154 s | superseded: owner rejected artificial ground approximation |
| Fullboard RF first attempt | 10.50M (339×413×75) | 21.14 | setup/start | invalid unused primitive warnings | stopped | rejected |
| Fullboard RF corrected medium mask P1 | 11,310,300 (354×426×75) | 21.182741 | 300,000 | −17.50 | 4169.536 s | nonconverged at cap, zero unused, AVX2; 813.781 MC/s |
| Fullboard RF corrected medium mask P2 | 11,310,300 (354×426×75) | 21.182741 | 300,000 | −22.19 | 3665.245 s | nonconverged at cap, zero unused, AVX2; 925.747 MC/s |
| Fullboard RF extended medium mask P1 | 11,310,300 (354×426×75) | 21.1827 | running | pending | pending | 1.5M cap, same model, started 19:31:03 UTC |
| Fullboard RF fine mask | 16,983,792 (406×504×83) | 20.4028 | 0 | — | 83.17 s setup | setup pass zero unused/touch; solve pending |
| Fullboard USB medium mask | 6,223,425 (491×169×75) | 23.5678 | 0 | — | 29.20 s setup | setup pass zero unused; DP/DM/LCD_CS each one connected part, zero GND touch |

The first crop and synthetic stitch are deliberately not validated as current RF model. A single late dip below criterion after long oscillation is not used as evidence of revised model convergence. See raw logs, `config.json` and `validated.json` (the latter only for completed/gated runs). Both CPWG ports amplitude <0.001 V, reciprocity complex delta 1.57e-6. USB medium mask setup completed; independent port solves remain pending. `SIM2_OPENEMS_REPORT.md` includes nominal/air/2D/JLC comparison and explicit manufacturing corners.

## 5. Exact reproduction commands

From repo checkout on Debian 13, use a **writable** user-space prefix outside the repo (not /usr, no sudo):

```sh
export SIM2_DEV_ROOT=/path/to/writable/sim2-dev
cd /path/to/racebox-diy
bash hardware/sim/dot_sim2/rebuild_toolchain.sh
export PATH="$SIM2_DEV_ROOT/prefix/bin:$SIM2_DEV_ROOT/venv/bin:$PATH"
export LD_LIBRARY_PATH="$SIM2_DEV_ROOT/prefix/lib:$SIM2_DEV_ROOT/debroot/usr/lib/x86_64-linux-gnu"
export OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR="$SIM2_DEV_ROOT/mpl-cache" XDG_CACHE_HOME="$SIM2_DEV_ROOT/cache"
mkdir -p "$XDG_CACHE_HOME"
cd hardware/sim/dot_sim2
python geometry.py
python ground_network.py
python field2d.py
python manufacturing.py
python manufacturing_refine.py
python rf_sensitivity.py
# Actual current full-board solver runs. Save stdout/stderr separately for each; validate before postprocess.
python full_model.py rf --port 1 --threads 8 > evidence/fullboard_rf_medium_mask_er3.8-p1.log 2>&1
python validate_run.py runs/fullboard_rf_medium_mask_er3.8/p1 evidence/fullboard_rf_medium_mask_er3.8-p1.log
python full_model.py rf --port 2 --threads 8 > evidence/fullboard_rf_medium_mask_er3.8-p2.log 2>&1
python validate_run.py runs/fullboard_rf_medium_mask_er3.8/p2 evidence/fullboard_rf_medium_mask_er3.8-p2.log
for p in 1 2; do
  python full_model.py rf --fine --port "$p" --threads 8 > "evidence/fullboard_rf_fine_mask_er3.8-p$p.log" 2>&1
  python validate_run.py "runs/fullboard_rf_fine_mask_er3.8/p$p" "evidence/fullboard_rf_fine_mask_er3.8-p$p.log"
done
for p in 1 2; do python full_model.py rf --air --port "$p" --threads 8 > "evidence/fullboard_rf_medium_air_er3.8-p$p.log" 2>&1; python validate_run.py "runs/fullboard_rf_medium_air_er3.8/p$p" "evidence/fullboard_rf_medium_air_er3.8-p$p.log"; done
for p in 1 2 3 4; do python full_model.py usb --port "$p" --threads 8 > "evidence/fullboard_usb_medium_mask_er3.8-p$p.log" 2>&1; python validate_run.py "runs/fullboard_usb_medium_mask_er3.8/p$p" "evidence/fullboard_usb_medium_mask_er3.8-p$p.log"; done
for p in 1 2 3 4; do python full_model.py usb --air --port "$p" --threads 8 > "evidence/fullboard_usb_medium_air_er3.8-p$p.log" 2>&1; python validate_run.py "runs/fullboard_usb_medium_air_er3.8/p$p" "evidence/fullboard_usb_medium_air_er3.8-p$p.log"; done
python postprocess.py
# Or use the continuation driver, which skips validated outputs and refuses to overwrite an existing unvalidated run.
bash run_full.sh
```

Separate original crop diagnostic rerun (not approved full-board): `OPENEMS_ENGINE=cpu python model.py cpwg --fine --air --port 1 --threads 1`, repeat port 2, validate logs then postprocess. The `--stitch` option is preserved in older experimental `model.py` solely for traceability; **do not use on current full-board ticket**. `run_all.sh` refers to retired crop experiment and is not the current driver. Do not overwrite archived output or mix mesh models. `--setup-only` writes config/geometry and may generate empty probe headers; archive that directory before actual solve. Every run is simulated, not measured hardware.

## 6. Artifact inventory

- `SIM2_OPENEMS_REPORT.md` — current interim/final quantitative report; `SIM2_DOT_HANDOFF.md` this file; `SIM2_DOT_REVIEW_CHECKPOINT.zip` early checkpoint (explicitly interim).
- `dot_sim2/{geometry,ground_network,full_model,model,field2d,manufacturing,rf_sensitivity,validate_run,postprocess}.py`; `rebuild_toolchain.sh`, `run_full.sh`, retired `run_all.sh` for provenance only.
- `gerber_measurements.json`, `ground_network_check.json`, `port_lumped_geometry_check.json`, `gerber_geometry/fullground_vias.json`; generated WKB and original Gerber extraction can be rebuilt, raw duplicates not needed in Git.
- `field2d_new.json`, `field2d_air_2p5um.json`, `manufacturing_corners.json`, `manufacturing_refined_extrema.json`, `manufacturing_extrema_2p5um.json`, `mask_registration.json`, `usb_candidate_sensitivity.json`, `rf_sensitivity.json` independent estimates. `results/` contains only validated complete matrix Touchstone and plots; invalid/incomplete runs deliberately excluded from release results.
- `evidence/` raw toolchain and solver logs, source refs, Python version lock; `runs/*/p*/config.json`, `geometry.xml`, `validated.json`, `waves.npz` where valid, raw probe files as needed. `et`, `ht`, temporary Gerber copies, compiled libraries, Python caches, and GitHub auth are not source artifacts. Never stage secrets or board files.

### 2027-01-01 01:30 WIB save-state

Medium RF P1 reached the cap without meeting global decay. Preserve its explicit `nonconverged.json`, raw probes, `waves.npz`, `openEMS_stats.txt`, `openEMS_run_stats.txt` and final solver log for diagnostic review, **not** use in validated S-parameters. No `validated.json` was written. P2 is active. Validator now parses scientific-notation cell counts reported on larger meshes; pass criteria remain unchanged.

### Planned longer-duration RF solve (02:15 WIB)

P1's measured peak energy in successive 1 ns time windows fell from -11.66 dB (2–3 ns), -12.84 (3–4 ns), -14.11 (4–5 ns), -15.80 (5–6 ns), to -16.48 (partial 6–6.35 ns). This is evidence of persistent, slowly decaying energy, not proof of a particular resonant mode or the exact duration required. The 300k-step 6.35 ns record is too short to claim -40 dB. With the same geometry and material assumptions, 1.5M steps allows 31.77 ns on the medium grid, with a roughly 5.8-hour cap at the measured P1 throughput. No weakening of the convergence criterion. Actual runtime can stop earlier if the solver reaches -40 dB; acceptance still requires mesh and port checks.

The running medium P2 is left untouched. To prioritize an extended RF medium run before launching more short-cap meshes, the current continuation queue has a local opt-in pause marker `$SIM2_DEV_ROOT/pause-standard-queue` that gates **future** untagged solver starts only. It is not a heartbeat. Once P2 completes and the old continuation queue is no longer executing any simulation, start:

```sh
bash hardware/sim/dot_sim2/run_extended.sh medium 1 1500000
```

The tagged output path is `runs/fullboard_rf_medium_mask_er3.8_long1500000/p1/`; it cannot overwrite the 300k diagnostic. Use the same cap/timing assumptions for ports and the fine mesh if the long medium evidence supports it. Remove the local pause marker before restarting the standard RF/USB driver, only when no extended solve is active. This plan is not a completed solve.

### 2027-01-01 02:31 WIB save-state

P2 capped at 300k (−22.19 dB, 3665.245 s); preserved raw diagnostic files and log with explicit nonconverged marker. Standard queue successfully paused after P2 without starting any further simulation. Tagged extended medium P1 started 19:31:03 UTC (02:31 WIB), 1.5M cap, same model, unchanged −40 dB criterion. Do not run another solver concurrently. Recovery from GitHub uses the same run_extended.sh and rebuild script.

### 2027-01-01 03:01 WIB interruption recovery

Extended medium P1 log stopped at 130,680 steps (24m32s, −20.58 dB); its command session was no longer available and no waves.npz/final solver stats were produced. The workspace stayed accessible; the precise reason for interruption is unknown. Raw partial probe traces, progress log and interrupted.json are archived under p1-interrupted-130680. FDTD state cannot be resumed from these probes. Restarted the same tagged P1 from zero after archiving, with the original 1.5M cap and unchanged −40 dB criterion. No other solver launched concurrently.

### 2027-01-01 07:30 WIB save-state

Extended medium RF P1 completed successfully: native openEMS stopping criterion reached −40.78 dB at 1,321,320 steps, 11,310,300 cells (354 × 426 × 75), dt 21.1827 fs, simulated duration 27.99 ns, solver runtime 15,621.5 s (4h20m21.5s), AVX2 multithreaded solver average 956.662 MC/s (84.58 steps/s). Zero unused primitives; nonzero voltage probes (6.297 mV and 4.699 mV peak). Validator accepted and wrote validated.json/waves.npz. Energy oscillated, so this is the native stopping criterion, not proof of sustained decay or mesh convergence. No complete 2-port S-matrix yet. P2 extended medium launched after P1 exited, using the same model/cap: `bash hardware/sim/dot_sim2/run_extended.sh medium 2 1500000`. Fine and USB runs remain outstanding. Store all P1 reproducible inputs, port traces, diagnostics, final log, validation and waves under the tagged directory.

### 2027-01-01 07:46 WIB extended P2 interruption

P2 first attempt stopped at 52,635 timesteps, 10m13s, −3.06 dB; session ID no longer exists, no completed stats/waves. Last log write 00:41:35 UTC, filesystem intact. Actual cause not established; previous P1 completed normally over 4h. Raw partial evidence archived as p2-interrupted-52635, invalid. Retry P2 once using identical model, cap and command. If repeat failure, report blocker rather than repeatedly discarding computation.

### 2027-01-01 08:31 WIB save-state: extended P2 retry interrupted

Retry stopped at 194,205 steps, 39m32s, −25.02 dB at 01:25:46 UTC. Poll returned Unknown process id; no final stats, waves or validated record. The workspace and earlier P1 were intact. Available kernel log access was denied, memory event counters unavailable in command namespace; host signal/exit code not recoverable. Current memory and disk are available but cannot establish the cause at the interruption time. No third identical retry launched. Partial probes and original config/geometry/log are saved as `p2-interrupted-194205`. Do not merge either failed P2 with P1. The persistent interruptions make unattended long runs unreliable on this host; to continue, use a runner with verified durable process lifetime and same geometry, then complete both fine excitations and USB. Resume from GitHub, not from partial probes.

Offline P1 QA added: `python hardware/sim/dot_sim2/check_single_excitation.py hardware/sim/dot_sim2/runs/fullboard_rf_medium_mask_er3.8_long1500000/p1 hardware/sim/dot_sim2/diagnostics/fullboard_rf_medium_mask_er3.8_long1500000-p1`. Reconstructed both normalized waves to 1.24e−16 absolute error, all four raw probe traces finite/nonzero (729 samples), correct 303-point frequency grid and excitation minimum 56.9% of maximum across the band. Maximum outgoing power fraction for this column 0.5624. Saved as single-excitation diagnostics, not a Touchstone two-port matrix. See report for four GNSS frequencies.

### 2027-01-01 11:43 WIB owner-authorized runner qualification and continuation

Owner authorized another attempt after the prior interruption report, starting with runner qualification. Fresh VM uptime ~28 minutes, workspace preserved. Toolchain sources match original openEMS-Project f837553, openEMS 016ae13, CSXCAD 4cddef4; original Gerber SHA-256 matches. Setup-only medium P2 compared to archived retry: all config fields identical after excluding run tag and runtime, and byte-identical geometry XML SHA-256 b58d363ff65971ac83d9c8933b5be8dad18602c4a983e2774f2e6311c005f5d4. AVX2 setup successful, same 11.31M cells and timestep. Setup-only log saved separately. Existing setup warning of touching dielectric boxes at a shared interface retained; model not changed.

Use the following supervised production attempt itself as the initial stability test, avoiding a throwaway 45-minute solve. It must survive longer than the previous 39m32 interruption before calling the short qualification successful; this does not guarantee survival to convergence. The supervisor records real start/exit/signal evidence if available and does not generate heartbeat or bypass host lifecycle limits. Keep the prior P1 unchanged. Run from repo root with original SIM2_DEV_ROOT:

```sh
bash hardware/sim/dot_sim2/run_supervised.sh "$SIM2_DEV_ROOT/logs/extended-rf-medium-p2-supervisor-20270101.log" medium 2 1500000
```

If the process disappears again, archive genuine logs, do not blindly restart, and use a different stable compute runner.

12:30 WIB: short runner qualification passed: active P2 solve 248,655 timesteps, 47m20s, −28.97 dB (previous failed attempt 39m32s, 194,205 steps). Same model and target; continue the currently running solve without restarting. This is progress evidence only, not a new converged result or proof of guaranteed long-run durability.

### 13:25 WIB owner-requested future RF excitation bandwidth

Current medium P2 is unchanged and remains paired with medium P1 at f0=1.75 GHz, fc=1.50 GHz. For future fine and RF air runs use fc=0.90 GHz with a distinct tag and explicit configuration provenance. [openEMS documentation](https://docs.openems.de/en/stable/octave/autogenerated/openEMS/excitations.html) defines fc as the −20 dB half-bandwidth; the proposed nominal span is 0.85–2.65 GHz, still covering the requested 1–2.5 GHz. The pinned openEMS excitation.cpp Gaussian cosine formula gives approximate normalized untruncated amplitude at 97 MHz of −20.17 dB (fc 1.50) versus −64.70 dB (fc 0.90); at 100–250 MHz suppression improves ~36–44 dB. At band edges 1 and 2.5 GHz the 0.90 GHz pulse amplitude is ~−13.57 dB, and at L1 ~−0.74 dB. Actual incident spectrum must still be checked. Ideal 27 nH * 100 pF resonance calculates ~96.86 MHz, but actual board L4/C15 connectivity, bias decoupling/port loading, parasitics and cavity modes mean the slow decay's exact cause remains an unverified hypothesis. Narrower excitation should reduce off-band drive; measured runtime improvement not yet known.

Added opt-in `--rf-fc-ghz` (default 1.50 preserves original) and `run_rf_band.sh <medium|fine> <1|2> <step_cap> <mask|air>`, which sets fc=0.90 GHz and logs a distinct `long<step_cap>_fc0p90` tag. Both future ports must use identical excitation and mesh per condition. Validate actual fine dt and mesh with setup-only after P2 ends; choose time-equivalent cap. Python compile, shell syntax and invalid CLI arguments checked without running another FDTD job concurrently. Note that changing bandwidth and mesh simultaneously is not formally a one-variable convergence test; compare normalized complex matrices over exact common frequency grid and check full-matrix passivity/reciprocity and incident spectral coverage. If materially different, repeat medium at fc=0.90 as same-pulse control before attributing the difference to mesh. USB excitation remains unchanged. No board edit.

### 14:30 WIB medium RF P2 completed and matrix QA

Supervised P2 reached native −41.35 dB at 889,350 steps, 11,310,300 cells, dt 21.1827 fs, 9,993.14 s (2h46m33s), AVX2 average 1006.57 MC/s. Supervisor recorded EXIT status=0. Zero unused primitives and expected finite voltage/current waves. All final inputs/logs/probes/validated.json/waves.npz retained; full P1/P2 config and physical XML match ignoring driven excitation, sequential IDs/display colors/runtime only. `python dot_sim2/check_rf_matrix.py dot_sim2/runs/fullboard_rf_medium_mask_er3.8_long1500000 dot_sim2/results` from hardware/sim (or prepend hardware/sim/ from repo root) reproduces matrix QA and S2P. It independently recomputes raw trace DFT at 70/80/90/95/100% of the physical record, verifies waves and checks complex reciprocity/singular-value passivity. Max singular value 0.85156, max reciprocity residual 0.02809 (provisional 0.03 screen, no imposed symmetry), roundtrip exact. See report for all GNSS points. Fine and USB not yet complete.

Fine mask 0.90 GHz setup-only verified 406×504×83 (16,983,792 cells), dt 20.4028 fs; 1.6M-step cap ≈32.64 ns. Setup-only separate tag `setup_fine_mask_fc0p90` avoids target collision. Actual P1 launched after medium P2 exited: `bash hardware/sim/dot_sim2/run_rf_band.sh fine 1 1600000 mask` (SIM2_DEV_ROOT set), repeat port 2 after acceptance. Exact path `runs/fullboard_rf_fine_mask_er3.8_long1600000_fc0p90/p1`. Same model, distinct mesh and excitation as directed. No board edits.

## 2027-01-01 20:40 WIB: fine RF P1 stopped by owner; Sim #2 closed at partial scope

The fine-mask RF P1 run (16,983,792 cells, 406×504×83; dt 20.4028 fs, f0 1.75 GHz, fc 0.90 GHz, cap 1.6M, 8 threads) recorded a minimum sampled energy of −39.96 dB at timestep 1,102,347 (5h00m40s). The owner explicitly requested stop at a minimum sampled −39.95 dB. Ctrl-C returned session exit code 130; last recorded step 1,356,557, runtime 22,023.9 s (6h07m03s), energy −29.69 dB, about 27.68 ns simulated. No native −40 dB termination or final stats/validation; the oscillatory dip does not certify converged results. Raw probes/config/geometry/logs preserved as nonconverged diagnostic evidence only; no fine S-parameter result or completed two-port matrix is claimed.

Reproduce the stopped run setup from repo root with `SIM2_DEV_ROOT=/path/to/sim2-dev bash hardware/sim/dot_sim2/run_rf_band.sh fine 1 1600000 mask` (fresh output path; do not rerun the owner-stopped case without permission). Evidence: `dot_sim2/runs/fullboard_rf_fine_mask_er3.8_long1600000_fc0p90/p1/nonconverged.json`, raw probes and matching evidence logs. Medium two-port matrix remains the completed validated numerical result, with the limitations and production HOLD above. Per owner direction, fine P2, RF air, USB 3D and further RF reruns are deferred; no fine mesh-convergence claim or production release. Next task is Simulation #4; no board changes.

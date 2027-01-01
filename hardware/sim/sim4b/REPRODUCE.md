# Reproduce Sim4B a8c0e0a
Use an exact checkout containing the pre-freeze export. No EasyEDA, board edits, or credential needed for local tests.
- Debian 13 user-space ngspice 44.2+ds-1, Python 3.12 with numpy, scipy, matplotlib, gerbonara 1.6.3, shapely 2.2.0, scikit-rf 2.3.0, pyfatfs 1.1.0 and setuptools<81 (for fs pkg_resources), Node and C compiler. Export source digest is in baseline_available.json.
- From repository root:
  ```sh
  S=hardware/sim/sim4b
  python3 "$S/audit_baseline.py" hardware/output/pcb1-phase5.5-prefreeze-20270101 --previous hardware/output/pcb1-phase5.5-tuned-20261231
  python3 "$S/charger_faults.py" > "$S/charger_faults_available.json"
  python3 "$S/ts_sweep.py" > "$S/ts_available.json"
  (cd "$S" && ngspice -b charger_watchdog_screen.cir)
  python3 "$S/extract_geometry.py"
  python3 "$S/usb_sections.py"
  python3 "$S/usb_route_paths.py"
  OPENBLAS_NUM_THREADS=1 python3 "$S/usb_fdm.py"
  python3 "$S/usb_eye_screen.py" "$(command -v ngspice)"
  python3 "$S/i2c_margin.py" "$(command -v ngspice)"
  python3 "$S/i2c_recovery_fixture.py"
  python3 "$S/sdmmc_fault_fixture.py"
  python3 "$S/audit_netlist_prefreeze.py"
  python3 "$S/contract_audit.py"
  cc -std=c11 -Wall -Wextra -Werror -I firmware/sim_hil/main firmware/sim_hil/main/policy.c "$S/button_debounce_fixture.c" -o /tmp/rb-buttons && /tmp/rb-buttons
  ```
- openEMS 0.37.0-212-g016ae13, CSXCAD 0.8.0-alpha1-42-g4cddef4, source project pin f8375530ec6d85354495374125715657cde32a17. Build native libraries with previous `hardware/sim/dot_sim2/rebuild_toolchain.sh` (no sudo). Its combined pip install can fail on CSXCAD/CSXCAD.pxd; after setting the same prefix/LD_LIBRARY_PATH/C include/library variables, install CSXCAD Python package first and openEMS Python package second, separately (`pip install --no-build-isolation --no-deps "$S/CSXCAD/python"` then `... "$S/openEMS/python"`, with S being openEMS-Project clone, not the sim folder). Build log hardware-specific versions recorded in each port log. In that venv execute:
  ```sh
  for m in medium fine; do
    for p in 1 2 3 4; do
      python3 hardware/sim/sim4b/usb_openems_section.py --mesh "$m" --port "$p" --steps 600000
    done
  done
  python3 hardware/sim/sim4b/usb_openems_post.py
  ```
  Each port uses --threads 8 by default, energy end criterion 1e-4, source center 2.25 GHz / fc 2 GHz; actual frequency analysis 0.5 to 4 GHz. Full matrix only for extruded representative segment (no full PCB/connector). No generated duplicate Gerbers or huge et/ht arrays committed; source archive reproducibly re-extracted.
- Actual Wokwi CI manual `.github/workflows/sim4b-buttons.yml` runs exact checked prebuilt binaries and fixture checksums. Only authorized repository encrypted secret required, never in repo. Separately running `wokwi-cli --scenario scenarios/buttons.yaml --timeout 45000 .` from firmware/sim_hil requires staged build-wokwi and user-supplied valid authorization. No hardware/production flash. 

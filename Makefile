EXPORT_DIR ?= hardware/output/pcb1-phase5.6-perimeter-20270102
CONTRACT   ?= hardware/interface-contract.json
WIDTH_MM   ?= 132.0
HEIGHT_MM  ?= 68.0
PLAYBOOK_TOOLS ?= /data/home/pcb-playbook/tools

.PHONY: check check-export check-contract check-bridge check-enclosure

check: check-export check-contract check-bridge
	@echo "[OK] All deterministic Phase-Gate checks passed for $(EXPORT_DIR)"

check-export:
	python3 $(PLAYBOOK_TOOLS)/export_verify.py $(EXPORT_DIR) --width-mm $(WIDTH_MM) --height-mm $(HEIGHT_MM)

check-contract:
	python3 hardware/check_contract.py --contract $(CONTRACT) --export-dir $(EXPORT_DIR)

check-bridge:
	python3 $(PLAYBOOK_TOOLS)/drc_check.py --probe-only

check-enclosure:
	python3 hardware/check_contract.py --contract $(CONTRACT) --export-dir $(EXPORT_DIR) --strict-enclosure

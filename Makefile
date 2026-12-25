EXPORT_DIR ?= hardware/output/pcb1-phase4.1-20261225
CONTRACT   ?= hardware/interface-contract.json
PLAYBOOK_TOOLS ?= /data/home/pcb-playbook/tools

.PHONY: check check-export check-contract check-bridge check-enclosure

check: check-export check-contract check-bridge
	@echo "[OK] All deterministic Phase-Gate checks passed for $(EXPORT_DIR)"

check-export:
	python3 $(PLAYBOOK_TOOLS)/export_verify.py $(EXPORT_DIR) --width-mm 110.0 --height-mm 82.0

check-contract:
	python3 hardware/check_contract.py --contract $(CONTRACT) --export-dir $(EXPORT_DIR)

check-bridge:
	python3 $(PLAYBOOK_TOOLS)/drc_check.py --probe-only

check-enclosure:
	python3 hardware/check_contract.py --contract $(CONTRACT) --export-dir $(EXPORT_DIR) --strict-enclosure

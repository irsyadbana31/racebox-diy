"""Audit pinned Sim4 binaries' recorded configs versus newer owner contract, without changing firmware."""
from pathlib import Path
import json,re
P=Path(__file__).resolve().parent;R=P.parents[2];F=R/'firmware/sim_hil';contract=json.loads((R/'hardware/interface-contract.json').read_text())
def find(o,k):
 if isinstance(o,dict):
  if k in o:return o[k]
  for v in o.values():
   z=find(v,k)
   if z is not None:return z
 if isinstance(o,list):
  for v in o:
   z=find(v,k)
   if z is not None:return z
 return None
r={}
for name in ['real','wokwi']:
 s=(F/f'evidence/sdkconfig.{name}.txt').read_text();r[name]=dict(octal='CONFIG_SPIRAM_MODE_OCT=y' in s,ecc='CONFIG_SPIRAM_ECC_ENABLE=y' in s,flash_16MB='CONFIG_ESPTOOLPY_FLASHSIZE_16MB=y' in s)
src=(F/'main/hw_selftest.c').read_text()
out=dict(configs=r,owner_ecc_required=find(contract,'ESP32_S3_Octal_PSRAM_ECC_enabled'),owner_default_ichg_A=find(contract,'ICHG_default_A'),owner_warm_cutoff=find(contract,'RT1_TS_WARM_charge_cutoff_required'),existing_selftest_i2c_Hz=int(re.search(r'\.scl_speed_hz\s*=\s*(\d+)',src).group(1)),owner_ECC_usable_before_other_overhead_MiB=8*15/16,scope='Pinned prior selftest binaries/configs deliberately not production firmware; contract gap, not PCB defect. ECC not built or exercised here; actual high-temperature behavior not covered. Mock BATFET_DIS write only; REG07 BATFET_DLY default 1, TI tSM_DLY 10–15s under specified conditions.')
(P/'contract_audit.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))

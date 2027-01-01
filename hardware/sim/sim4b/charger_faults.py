#!/usr/bin/env python3
"""Register/state fault model + deliberately optimistic charge-current upper bound.
Not an IC macro-model or bench evidence. See BQ25601 local PDF sections 9.3.3,
9.3.5.1, 9.3.7.5, 9.4.4, REG00/01/02/07; board contract.
"""
import json, math, itertools, pathlib
from dataclasses import dataclass, replace
@dataclass(frozen=True)
class State:
    iindpm_mA:int=500
    ichg_code:int=0x22
    chg_config:bool=True
    batfet_dis:bool=False
    hiz:bool=False
    ce_low:bool=True
    watchdog_fault:bool=True
    hardware_warm_cutoff:bool=False
    def expiry(self):
        # Retained IINDPM and BATFET_DIS; other modeled fields reset.
        return replace(self,ichg_code=0x22,chg_config=True,hiz=False,watchdog_fault=True)
    def configure(self,code=0x10,iindpm=2000,charge=True):
        return replace(self,ichg_code=code,iindpm_mA=iindpm,chg_config=charge,watchdog_fault=False)
    def enable(self,temperature):
        return self.ce_low and self.chg_config and not self.hiz and not self.batfet_dis and temperature not in ('cold','hot') and not (temperature=='warm' and self.hardware_warm_cutoff)
def evaluate(s,temp,vin,vbat,sysw,efficiency=1):
    # Physical upper-bound screen by conservation, not a charge loop model.
    register=s.ichg_code*60
    factor=.5 if temp=='cool' else 1 # JEITA default
    current=min(register*factor,max(0,(vin*s.iindpm_mA/1000*efficiency-sysw)/vbat)*1000) if s.enable(temp) else 0
    return dict(register_mA=register,charge_enabled=s.enable(temp),conservation_bound_mA=round(current,3),
                register_ceiling_ok=(register<=1500 or not s.enable(temp)),
                warm_cutoff_ok=(temp!='warm' or not s.enable(temp)))
def main():
    por=State(); cool=por.configure(0x19); default=por.configure(0x10); disabled=replace(cool,chg_config=False)
    scenarios={
      'POR_PSEL_high':por,
      'host_default_960mA':default,
      'host_cool_room_1500mA':cool,
      'MCU_reset_before_any_write':cool,
      'watchdog_after_2000mA_input_limit':cool.expiry(),
      'watchdog_after_disabled_charge':disabled.expiry(),
      'UVP_BATFET_DIS':replace(default,batfet_dis=True),
      'UVP_then_watchdog':replace(default,batfet_dis=True).expiry(),
      'exit_ship_QON_HIZ':replace(default,batfet_dis=False,hiz=True),
      'warm_host_disable':replace(default,chg_config=False),
      'warm_host_disable_then_watchdog':replace(default,chg_config=False).expiry(),
    }
    assert cool.expiry().iindpm_mA==2000 and cool.expiry().ichg_code==0x22
    assert disabled.expiry().chg_config and scenarios['UVP_then_watchdog'].batfet_dis
    assert not scenarios['exit_ship_QON_HIZ'].enable('normal')
    temps=('normal','warm','hot','cool','cold')
    rows=[]
    for (name,s),t,v,b,load,eta in itertools.product(scenarios.items(),temps,[4.75,5.0,5.25],[3.0,3.6,4.1],[0,.5,1.5],[.85,.95,1.0]):
        rows.append(dict(scenario=name,temp=t,vin_V=v,vbat_V=b,sys_W=load,eta_assumed=eta,iindpm_mA=s.iindpm_mA,**evaluate(s,t,v,b,load,eta)))
    summary=[]
    for name,s in scenarios.items():
        r=[x for x in rows if x['scenario']==name]
        summary.append(dict(scenario=name,ichg_register_mA=s.ichg_code*60,iindpm_mA=s.iindpm_mA,worst_conservation_bound_mA=max(x['conservation_bound_mA'] for x in r),reg_ceiling_pass=all(x['register_ceiling_ok'] for x in r),warm_cutoff_pass=all(x['warm_cutoff_ok'] for x in r)))
    result={'assumptions':{'vin_V':'4.75..5.25 illustrative USB range; not measured rail','vbat_V':'3.0/3.6/4.1 illustrative fast charge region','system_W':'0/0.5/1.5 independent stress corners','efficiency':'0.85/0.95/1.0 stress; 1.0 is conservation upper bound; no DPM/thermal regulation calibrated','CE':'hard GND measured in available a8c0e0a export','PSEL':'REGN pullup (register default 500mA); no change assumed','warm':'TS warm allowed by default JEITA, cutoff owner contract','ICHG':'60mA steps: choose 960mA for <=1.0A; 1500mA cool-room limit; default 0x22=2040mA'},'summary':summary,'corners':rows}
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()

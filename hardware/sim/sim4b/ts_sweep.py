#!/usr/bin/env python3
"""BQ25601 TS ratio crossover; owner thermistor beta approximation, not physical sensor verification."""
import math, itertools, json
R25=10000; B=3435; R34=5230; R35=30100
def ntc(t,r=R25,b=B):return r*math.exp(b*(1/(273.15+t)-1/298.15))
def ratio(t,r1=R34,r2=R35,r=R25,b=B):
  n=ntc(t,r,b); down=1/(1/r2+1/n); return down/(r1+down)
def temp_at(q,r1,r2,r,b):
  low,high=-40.,100.
  for _ in range(60):
    mid=(low+high)/2
    if ratio(mid,r1,r2,r,b)>q:low=mid
    else:high=mid
  return (low+high)/2
rows=[]
# TI local BQ25601 datasheet p12: VT3 43.8..45.8% and 45.1..46.2% hysteresis group,
# VT5 33.7..35.1% and 34.5..36.2%; quote both groups rather than select ambiguous direction.
# NTC R/B ±3% illustrative sensitivity; resistor ±1%; obtain actual thermistor datasheet before reliance.
for k,qs in {'warm_threshold_group1':[.438,.447,.458],'warm_threshold_group2':[.451,.457,.462],'hot_threshold_group1':[.337,.342,.351],'hot_threshold_group2':[.345,.353,.362]}.items():
 for q,r1,r2,r,b in itertools.product(qs,[R34*.99,R34*1.01],[R35*.99,R35*1.01],[R25*.97,R25*1.03],[B*.97,B*1.03]):
  rows.append(dict(threshold=k,ratio=q,r34_ohm=r1,r35_ohm=r2,r25_ohm=r,beta_K=b,crossing_C=temp_at(q,r1,r2,r,b)))
print(json.dumps({'model':'voltage divider R34 from REGN, R35 parallel RT1 to GND. Constant beta contract; not calibrated thermistor table. R/B tolerance +/-3% illustrative. Comparator limits from local BQ PDF p12. No thermal attachment or transient validation.','nominal_ratios':{str(t):ratio(t) for t in [0,10,25,45,60,85]},'crossings':{k:[min(x['crossing_C'] for x in rows if x['threshold']==k),max(x['crossing_C'] for x in rows if x['threshold']==k)] for k in sorted(set(x['threshold'] for x in rows))},'cases':rows},indent=2))

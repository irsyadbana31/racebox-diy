"""I2C electrical RC stress plus ngspice representative transient; not measured bus capacitance."""
import json,math,itertools,subprocess,sys,pathlib
P=pathlib.Path(__file__).resolve().parent; E=P.parents[1]/'output/pcb1-phase5.5-prefreeze-20270101'
ng=sys.argv[1] if len(sys.argv)>1 else 'ngspice'; L=json.loads((E/'Line.json').read_text())
length={n:sum(math.hypot(r['EndX']-r['StartX'],r['EndY']-r['StartY'])*.0254 for r in L if r['Net']==n) for n in ('I2C_SDA','I2C_SCL')}
# MAX17048 local datasheet electrical characteristics max 60pF/line. No typical given.
# Others and routing capacitance are engineering stress assumptions, not spec maxima.
r=[]
for n,res,tol,v,maxchip,bq,esp,trc,extra in itertools.product(length,[4700,3300,2200],[.99,1.01],[3.135,3.45,3.63],[10,30,60],[5,10,15],[5,10,15],[.06,.12,.22],[1,3,5]):
 c=maxchip+bq+esp+trc*length[n]+extra
 rise=math.log(0.7/0.3)*res*tol*c/1000
 sink=(v-.4)/(res*tol)*1000
 r.append(dict(net=n,r_nom_ohm=res,r_actual_ohm=res*tol,vdd=v,gauge_pf=maxchip,bq_assumed_pf=bq,esp_assumed_pf=esp,trace_assumed_pf_per_mm=trc,other_assumed_pf=extra,C_total_pf=c,rise_ns=rise,required_sink_mA_at_0p4V=sink,pass_400k=rise<=300 and sink<=3,pass_100k=rise<=1000 and sink<=3))
summary=[]
for n,res in itertools.product(length,[4700,3300,2200]):
 a=[x for x in r if x['net']==n and x['r_nom_ohm']==res]
 summary.append(dict(net=n,r_nom_ohm=res,min_C_pf=min(x['C_total_pf'] for x in a),max_C_pf=max(x['C_total_pf'] for x in a),rise_ns_min=min(x['rise_ns'] for x in a),rise_ns_max=max(x['rise_ns'] for x in a),max_sink_mA=max(x['required_sink_mA_at_0p4V'] for x in a),pass_400k_cases=sum(x['pass_400k'] for x in a),cases=len(a),all_100k=all(x['pass_100k'] for x in a)))
# Cross-check worst RC at each R/net with a switch release transient and measured 30%-70% rise.
sp=P/'i2c_spice';sp.mkdir(exist_ok=True); results=[]
for a in summary:
 n=a['net'];res=a['r_nom_ohm']*1.01;c=a['max_C_pf'];name=n+'_'+str(a['r_nom_ohm'])
 cir=f'''* I2C lumped RC, stressed total C; 100 ohm illustrative sink switch
Vdd vdd 0 3.45
Rp vdd bus {res}
Cbus bus 0 {c}p
Vctl ctl 0 PULSE(1 0 1u 1n 1n 3u 6u)
Ssink bus 0 ctl 0 sw
.model sw SW(Ron=100 Roff=1e12 Vt=0.5 Vh=0)
.tran 1n 4u
.meas tran rise TRIG v(bus) VAL=1.035 RISE=1 TARG v(bus) VAL=2.415 RISE=1
.meas tran low FIND v(bus) AT=0.8u
.control
run
set wr_singlescale
set wr_vecnames
wrdata {name}.dat v(bus)
quit
.endc
.end
'''
 (sp/(name+'.cir')).write_text(cir)
 with (sp/(name+'.log')).open('w') as fp:subprocess.run([ng,'-b',name+'.cir'],cwd=sp,stdout=fp,stderr=subprocess.STDOUT,check=True)
 import re
 log=(sp/(name+'.log')).read_text();m=re.search(r'^rise\s*=\s*([0-9.eE+-]+)',log,re.M);v=re.search(r'^low\s*=\s*([0-9.eE+-]+)',log,re.M)
 if m and v:results.append(dict(net=n,r_ohm=res,cap_pf=c,rise_sim_ns=float(m.group(1))*1e9,low_sim_V=float(v.group(1)),analytic_ns=a['rise_ns_max']))
 else:raise RuntimeError(log[-2000:])
result={'sources':{'pullups':'a8c0e0a BOM: R9,R10 4.7k 1% to 3V3_SYS; alternatives hypothetical','gauge_max_pf':60,'i2c_spec':'NXP UM10204 fast-mode 30-70% rise <=300ns / 3mA sink at 0.4V; standard <=1000ns','unknowns':'MAX typical unspecified, BQ and ESP pin cap unverified; 5..15pF each, route 0.06..0.22pF/mm, pad/via 1..5pF are stress estimates, not probability or guaranteed worst case','route':'CAD stroke total including branches; distributed capacitance lumped','ngspice':'100 ohm hypothetical open-drain R_on, no actual pin IV or transient model'},'length_mm':length,'summary':summary,'spice':results,'corners':r}
(P/'i2c_margin.json').write_text(json.dumps(result,indent=2));print(json.dumps({'length_mm':length,'summary':summary,'spice':results},indent=2))

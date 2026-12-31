"""Reproduce refined extrema, bare nominal and USB candidate sensitivity; no board edit."""
from manufacturing import *
rows=json.loads((P/'manufacturing_refined_extrema.json').read_text());out=[]
for a in rows:
 params=tuple(a[k] for k in ['h_mm','cu_mm','etch_factor','dk','mask_er','mask_substrate_mm','mask_over_cu_mm']);r=solve(params,.0025);q=dict(a);q.update({'rf_z':r[0][0],'rf_eeff':r[0][1],'launch_z':r[1][0],'launch_eeff':r[1][1],'usb_zdiff':r[2][0],'usb_eeff':r[2][1],'grid_mm':.0025});out.append(q);(P/'manufacturing_extrema_2p5um.json').write_text(json.dumps(out,indent=2));print(q,flush=True)
r=solve((.0994,.035,1.,4.1,0,0,0),.0025);d={k:{'z_ohm':v[0],'epsilon_eff':v[1]} for k,v in zip(['rf','launch','usb'],r)};(P/'field2d_air_2p5um.json').write_text(json.dumps(d,indent=2));print(d)
orig=M['usb_dp'].copy();pitch=orig['width_mm']+orig['left_gap_mm'];result=[]
for width in [.178,.170,.160,.155]:
 M['usb_dp']['width_mm']=width;M['usb_dp']['left_gap_mm']=pitch-width;cap.cache_clear()
 for tol in [.20,.10]:
  for label,par in [('nominal',(.0994,.035,1.,4.1,3.8,.0305,.0152)),('low_Z',(.08946,.042,1+tol,4.3,3.8,.035,.030)),('high_Z',(.10934,.028,1-tol,3.9,3.5,.025,.010))]:
   h,t,etch,dk,er,c1,c2=par;s=.005;vac=cap('usb',s,h,t,etch,1.,0,0,0);c=cap('usb',s,h,t,etch,dk,er,c1,c2);q={'drawn_width_mm':width,'drawn_gap_mm':pitch-width,'assumed_width_tolerance_pct':tol*100,'corner':label,'zdiff_ohm':float(2/(C0*np.sqrt(vac*c)))};result.append(q);print(q,flush=True);(P/'usb_candidate_sensitivity.json').write_text(json.dumps(result,indent=2))

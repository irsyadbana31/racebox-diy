"""Differential-mode transmission-line screening in ngspice; not normative USB eye compliance.
Ideal differential Thevenin driver, high-Z endpoint, assumed cable/launch/load, 2D FDM representative Z/eps.
"""
import pathlib,json,math,subprocess,sys,numpy as np
P=pathlib.Path(__file__).resolve().parent
ng=sys.argv[1] if len(sys.argv)>1 else 'ngspice'
rows=json.loads((P/'usb_fdm_results.json').read_text())
fine=[r for r in rows if r['grid_mm']==.005]
z={k:[r for r in fine if r['case']==k] for k in ('nom_mask_float','low_z_stress','high_z_stress')}
profile={k:([r['zdiff_ohm'] for r in q],[r['epsilon_eff'] for r in q]) for k,q in z.items()}
# Six representative cross sections along measured 53.6 mm total path; each assumed equal length.
# Source bitstream uses NRZI and avoids runs >6 ones with inserted zero.
rng=np.random.default_rng(8923);bits=[0,0,0,0,0,0,0,1]+rng.integers(0,2,40).tolist();stuff=[];run=0
for b in bits:
 if run==6:stuff.append(0);run=0
 stuff.append(b);run=run+1 if b else 0
levels=[];state=-1
for b in stuff:
 if not b:state=-state
 levels.append(state)
ui=1e-6/12; length=.053; out=[]
folder=P/'usb_eye';folder.mkdir(exist_ok=True)
cases=[('nom_mask_float',1,4,90,3.45,2.5),('nom_mask_float',5,4,75,3.45,5),('low_z_stress',5,4,60,3.45,10),('high_z_stress',5,4,60,3.45,10),('low_z_stress',1,20,90,3.45,10),('high_z_stress',1,20,90,3.45,10)]
for j,(key,cable,edge_ns,rs,esd_pf,rx_pf) in enumerate(cases):
 tag=f'{j}_{key}'; zs,eps=profile[key];points=[(0,levels[0]*3.3)]
 for i,l in enumerate(levels[1:],1):
  if l!=levels[i-1]:points.extend([(i*ui,levels[i-1]*3.3),(i*ui+edge_ns*1e-9,l*3.3)])
 points.append((len(levels)*ui,levels[-1]*3.3))
 lines=['* USB FS differential-mode screening only', 'Vdrv src 0 PWL('+ ' '.join(f'{t:.12g} {v}' for t,v in points)+')',f'Rsrc src a {rs}']
 for i,(zz,ee) in enumerate(zip(zs,eps)):
  start='a' if i==0 else f'b{i-1}';end=f'b{i}';tau=length/6*math.sqrt(ee)/299792458
  lines.extend([f'Rpcb{i} {start} q{i} 0.02',f'Lpcb{i} q{i} {end} {zz*tau:.10g}',f'Cpcb{i} {end} 0 {tau/zz:.10g}'])
 lines.append(f'Cesd b5 0 {esd_pf}p')
 # 40 LC cells per meter, 125ps delay/cell, <=4ns edge /32; assumed series resistance 0.25ohm/m differential.
 cells=int(cable*40);dt=cable/2e8/cells
 for k in range(cells):
  left='b5' if k==0 else f'c{k-1}';right='rx' if k==cells-1 else f'c{k}'
  lines.extend([f'Rcab{k} {left} qcab{k} {0.25*cable/cells}',f'Lcab{k} qcab{k} {right} {90*dt:.10g}',f'Ccab{k} {right} 0 {dt/90:.10g}'])
 lines += [f'Crx rx 0 {rx_pf}p','Rrx rx 0 30000','.options method=gear reltol=0.001',f'.tran 0.1n {len(levels)*ui:.12g} 0 0.1n', '.control','run','set wr_singlescale','set wr_vecnames',f'wrdata {tag}.dat v(src) v(rx)','quit','.endc','.end']
 f=folder/(tag+'.cir');f.write_text('\n'.join(lines)+'\n')
 with (folder/(tag+'.log')).open('w') as fp:subprocess.run([ng,'-b',f.name],cwd=folder,stdout=fp,stderr=subprocess.STDOUT,check=True)
 a=np.loadtxt(folder/(tag+'.dat'),skiprows=1);delay=cable/2e8+sum(length/6*math.sqrt(e)/299792458 for e in eps)
 centers=np.arange(len(levels))*ui+ui/2+delay;valid=(centers<a[-1,0])&(np.arange(len(levels))>2)
 y=np.interp(centers[valid],a[:,0],a[:,2]);sign=y*np.array(levels)[valid]
 rec=dict(case=tag,pcb_Zdiff_min_ohm=float(min(zs)),pcb_Zdiff_max_ohm=float(max(zs)),pcb_epsilon_eff_mean=float(np.mean(eps)),cable_m=cable,driver_rdiff_ohm=rs,edge_ns=edge_ns,esd_diff_pf=esd_pf,receiver_diff_pf=rx_pf,assumed_delay_ns=delay*1e9,center_samples=len(sign),min_correct_polarity_center_V=float(sign.min()),wrong_polarity=int(np.sum(sign<=0)),rx_peak_abs_V=float(abs(a[:,2]).max()))
 out.append(rec);print(rec,flush=True)
 # Store compact resampled traces for reproducible eye plots, keep raw ngspice as compressed data.
 np.savez_compressed(folder/(tag+'.npz'),time_s=a[:,0],source_V=a[:,1],rx_V=a[:,2],levels=levels,ui_s=ui,delay_s=delay)
 (folder/(tag+'.dat')).unlink()
(P/'usb_eye_results.json').write_text(json.dumps(out,indent=2))

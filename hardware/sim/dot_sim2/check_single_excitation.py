"""Offline check of a single validated RF excitation; never emits a two-port matrix."""
import argparse,csv,json,pathlib,numpy as np
p=argparse.ArgumentParser();p.add_argument('path',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
cfg=json.loads((a.path/'config.json').read_text()); validation=json.loads((a.path/'validated.json').read_text());assert cfg['kind']=='rf' and validation['decay_db']<=-40 and validation['unused_primitive_count']==0
data=np.load(a.path/'waves.npz',allow_pickle=False); f,s,u,i=(data[k] for k in ('f','s','u','i'))
assert f.ndim==1 and all(x.shape==(2,len(f)) for x in (s,u,i)) and all(np.isfinite(x).all() for x in (f,s,u,i))
assert np.array_equal(f,np.unique(np.r_[np.linspace(1e9,2.5e9,301),[1.559e9,1.57542e9,1.61e9,1.7e9]]))
trace_checks={}
for label in ('ut','it'):
 for n in (1,2):
  name=f'port_{label}_{n}'; x=np.loadtxt(a.path/name,comments='%'); assert x.ndim==2 and x.shape[1]>=2 and np.isfinite(x).all() and np.all(np.diff(x[:,0])>0) and np.max(abs(x[:,1]))>0
  trace_checks[name]={'samples':len(x),'peak_absolute':float(np.max(abs(x[:,1])))}
exc=cfg['excited_port']-1; inc=(u[exc]+50*i[exc])/2; ref=(u-50*i)/2
ratio=float(abs(inc).min()/abs(inc).max()); assert ratio>0.01
err=float(np.max(abs(ref/inc-s))); assert err<1e-9
power=float(np.max(np.sum(abs(s)**2,axis=0))); assert power<=1.01
a.output.mkdir(parents=True,exist_ok=True)
result={'status':'single_excitation_only','excitation_port':exc+1,'freq_points':len(f),'incident_min':float(abs(inc).min()),'incident_max':float(abs(inc).max()),'incident_relative_min':ratio,'wave_reconstruction_error':err,'max_output_power_fraction':power,'trace_checks':trace_checks,'limitation':'Native stop met, no reciprocal column, fine mesh or sustained decay validation; not a complete two-port network.'}
(a.output/'single_excitation_check.json').write_text(json.dumps(result,indent=2)+'\n')
with (a.output/'single_excitation.csv').open('w') as out:
 w=csv.writer(out); w.writerow(['frequency_Hz','driven_port','S1_driven_dB','S2_driven_dB','Zin_driven_real_ohm','Zin_driven_imag_ohm'])
 for k in range(len(f)):
  z=50*(1+s[exc,k])/(1-s[exc,k]); w.writerow([f[k],exc+1,*list(20*np.log10(np.maximum(abs(s[:,k]),1e-15))),z.real,z.imag])
print(json.dumps(result,indent=2))

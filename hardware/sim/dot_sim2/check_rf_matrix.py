"""Audit paired completed RF excitations and time-tail stability; no FDTD."""
import argparse,json,pathlib,xml.etree.ElementTree as ET,numpy as np,skrf as rf
p=argparse.ArgumentParser();p.add_argument('run',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
paths=[a.run/f'p{i}' for i in (1,2)]
cfg=[json.loads((x/'config.json').read_text()) for x in paths]
assert [c['excited_port'] for c in cfg]==[1,2]
def cfg_norm(c):return {k:v for k,v in c.items() if k not in ('excited_port','runtime_s')}
assert cfg_norm(cfg[0])==cfg_norm(cfg[1]),'mismatched model/config'
def geometry(path,port):
 root=ET.parse(path/'geometry.xml').getroot(); props=root.find('Properties'); exc=[x for x in props if x.tag=='Excitation']
 assert [x.get('Name') for x in exc]==[f'port_excite_{port}']
 for x in exc:props.remove(x)
 for x in props:x.attrib.pop('ID',None)
 def norm(x):return (x.tag,tuple(sorted(x.attrib.items())),(x.text or '').strip(),tuple(norm(c) for c in x if c.tag not in ('FillColor','EdgeColor')))
 return norm(root)
assert geometry(paths[0],1)==geometry(paths[1],2),'physical geometry mismatch'
data=[np.load(x/'waves.npz',allow_pickle=False) for x in paths]; f=data[0]['f']
assert np.array_equal(f,data[1]['f']) and np.array_equal(f,np.unique(np.r_[np.linspace(1e9,2.5e9,301),[1.559e9,1.57542e9,1.61e9,1.7e9]]))
l1=np.argmin(abs(f-1.57542e9)); tails=[]
for j,(path,d) in enumerate(zip(paths,data)):
 val=json.loads((path/'validated.json').read_text());assert val['decay_db']<=-40 and val['unused_primitive_count']==0
 assert all(d[k].shape==(2,len(f)) and np.isfinite(d[k]).all() for k in ('s','u','i'))
 traces=[np.loadtxt(path/f'port_{q}_{n}',comments='%') for q in ('ut','it') for n in (1,2)]
 assert all(x.shape[0]>2 and np.isfinite(x).all() and np.all(np.diff(x[:,0])>0) and np.max(abs(x[:,1]))>0 for x in traces)
 end=min(x[-1,0] for x in traces);cuts=[]
 for frac in (.7,.8,.9,.95,1.):
  def dft(x):
   if frac<1:x=x[x[:,0]<=end*frac]
   return 2*(x[1,0]-x[0,0])*np.sum(x[:,1]*np.exp(-2j*np.pi*f[:,None]*x[:,0]),axis=1)
  u=np.stack([dft(x) for x in traces[:2]]); i=np.stack([dft(x) for x in traces[2:]])
  inc=(u[j]+50*i[j])/2; assert np.min(abs(inc))/np.max(abs(inc))>.01
  s=(u-50*i)/(2*inc); err=abs(s-d['s'])
  cuts.append({'fraction':frac,'time_ns':end*frac*1e9,'max_complex_error':err.max(axis=1).tolist(),'worst_frequency_GHz':(f[np.argmax(err,axis=1)]/1e9).tolist(),'L1_complex_error':err[:,l1].tolist(),'L1_magnitude_delta_dB':(20*np.log10(abs(s[:,l1]))-20*np.log10(abs(d['s'][:,l1]))).tolist(),'incident_relative_min':float(abs(inc).min()/abs(inc).max())})
 assert max(cuts[-1]['max_complex_error'])<1e-9
 tails.append({'driven_port':j+1,'cuts':cuts})
s=np.stack([d['s'].T for d in data],axis=2);sv=np.linalg.svd(s,compute_uv=False)[:,0];rec=abs(s[:,1,0]-s[:,0,1])
assert sv.max()<=1.01,'passivity violation'
# Record discrepancy without averaging/clipping or claiming exact reciprocity.
# This is a preliminary engineering screen, not a production tolerance.
result={'status':'medium_or_fine_matrix_simulated_not_mesh_convergence','geometry_matches_excluding_intentional_port_excitation_ids_display_colors':True,'config_matches_except_driven_port_and_runtime':True,'reference_ohm':50,'frequency_points':len(f),'max_singular_value':float(sv.max()),'singular_value_worst_GHz':float(f[sv.argmax()]/1e9),'reciprocity_max_complex_difference':float(rec.max()),'reciprocity_worst_GHz':float(f[rec.argmax()]/1e9),'reciprocity_L1_complex_difference':float(rec[l1]),'reciprocity_L1_magnitude_delta_dB':float(20*np.log10(abs(s[l1,1,0])/abs(s[l1,0,1]))),'reciprocity_screen_limit_absolute':0.03,'reciprocity_preliminary_screen_pass':bool(rec.max()<=.03),'tail_diagnostics':tails,'limitations':'Native energy stop and finite record only; no enforced symmetry. 0.03 complex residual is a provisional numerical screen, not a customer specification. Whole-band tail comparison is not ground-truth error.'}
(a.output/(a.run.name+'_matrix_qa.json')).write_text(json.dumps(result,indent=2)+'\n')
assert result['reciprocity_preliminary_screen_pass'],'excessive reciprocity residual (see QA)'
net=rf.Network(f=f,s=s,z0=50,name=a.run.name);net.write_touchstone(str(a.output/(a.run.name+'.s2p')))
roundtrip=rf.Network(str(a.output/(a.run.name+'.s2p')))
assert np.array_equal(roundtrip.f,f) and np.max(abs(roundtrip.s-s))<1e-10 and np.allclose(roundtrip.z0,50)
result['touchstone_roundtrip_max_complex_error']=float(np.max(abs(roundtrip.s-s)));(a.output/(a.run.name+'_matrix_qa.json')).write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='tail_diagnostics'},indent=2))

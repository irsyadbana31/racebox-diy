"""Four independent single-ended waves -> differential/common-mode S matrices.
No deembedding of lumped-port launches, so sqrt(B/C) diagnostic only.
"""
from pathlib import Path
import numpy as np,json,sys
import skrf as rf
P=Path(__file__).resolve().parent
summary=[]
for mesh in ['medium','fine']:
 f=P/'usb_openems'/mesh
 if not all((f/('p'+str(i))/'waves.npz').exists() for i in range(1,5)):continue
 a=[np.load(f/('p'+str(i))/'waves.npz') for i in range(1,5)];freq=a[0]['f'];assert all(np.array_equal(x['f'],freq) for x in a)
 s=np.stack([x['s'].T for x in a],axis=2);nw=rf.Network(f=freq,s=s,z0=50,name='section_'+mesh+'_se');nw.write_touchstone(str(f/'section_se'),write_z0=True)
 # Standard power-normalized mixed mode; port order pair (1,2) and (3,4).
 mm=nw.copy();mm.se2gmm(p=2);mm.name='section_'+mesh+'_mixed';mm.write_touchstone(str(f/'section_mixed100'),write_z0=True)
 d=rf.Network(f=freq,s=mm.s[:,:2,:2],z0=100);d90=d.copy();d90.renormalize(90);d90.write_touchstone(str(f/'section_diff90'),write_z0=True)
 z=np.sqrt(d.a[:,0,1]/d.a[:,1,0]);z=np.where(z.real<0,-z,z)
 rt=[];db=lambda v:20*np.log10(np.maximum(abs(v),1e-15))
 for hz in [.5e9,1e9,2e9,3e9,4e9]:
  i=np.argmin(abs(freq-hz))
  rt.append(dict(f_GHz=float(freq[i]/1e9),Sdd11_dB=float(db(d90.s[i,0,0])),Sdd21_dB=float(db(d90.s[i,1,0])),Sdd12_dB=float(db(d90.s[i,0,1])),Sdd22_dB=float(db(d90.s[i,1,1])),Z_diagnostic_real=float(z[i].real),Z_diagnostic_imag=float(z[i].imag),S_cd21_dB=float(db(mm.s[i,3,0]))))
 look=np.linalg.svd(s,compute_uv=False)[:,0];err=abs(s-np.swapaxes(s,1,2))
 summary.append(dict(mesh=mesh,max_singular_value=float(look.max()),max_reciprocity_complex_error=float(err.max()),median_Zdiag_real=float(np.median(z.real)),median_Zdiag_imag=float(np.median(z.imag)),rows=rt))
(P/'usb_openems_summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))

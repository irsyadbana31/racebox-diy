"""Transmission-line ABCD screening, not full-wave worst-case or production acceptance.
Uses fresh FDM Z0/epsilon_eff; lumped values and trace lengths from handoff/vendor PDFs.
"""
import pathlib,json,itertools,math
import numpy as np
P=pathlib.Path(__file__).parent; C=299792458.;MU0=4e-7*np.pi; SIGMA=5.8e7
F=np.array([1.559e9,1.57542e9,1.610e9,1.700e9]); W=2*np.pi*F
rows=json.loads((P/'manufacturing_corners.json').read_text()); assert len(rows)>=65
nom=rows[0]; component={'L':27e-9,'srf':1.7e9,'D7':.1e-12,'C15':100e-12,'R41':18.,'R42':300.,'R43':300.,'Rp':3000.}; launch={'Llaunch':.4e-9,'Claunch':.20e-12,'padscale':1.}
def mat(a,b,c,d):
 # All inputs broadcast on N x frequency.
 a,b,c,d=np.broadcast_arrays(a,b,c,d);return np.stack([a,b,c,d],axis=-1).reshape(a.shape+(2,2))
def series(z):return mat(1,z,0,1)
def shunt(y):return mat(1,0,y,1)
def line(z,eeff,mm,width):
 z=np.asarray(z)[...,None];eeff=np.asarray(eeff)[...,None];width=np.asarray(width)[...,None]
 beta=W*np.sqrt(eeff)/C; Rs=np.sqrt(np.pi*F*MU0/SIGMA); alpha_d=beta*.02/2; alpha_c=1.3*Rs/(2*z*width*1e-3) # screening approx, 1.3 return loss factor assumed
 gl=(alpha_d+alpha_c+1j*beta)*mm/1000.;a=np.cosh(gl);b=z*np.sinh(gl);c=np.sinh(gl)/z;return mat(a,b,c,a)
def calc(m,comp,ln):
 # Inputs lists of dicts or singleton broadcast, deterministic independent corners.
 z=np.array([r['rf_z'] for r in m]);er=np.array([r['rf_eeff'] for r in m]);zl=np.array([r['launch_z'] for r in m]);el=np.array([r['launch_eeff'] for r in m]);w=np.array([.14501*r['etch_factor'] for r in m]);h=np.array([r['h_mm'] for r in m]);dk=np.array([r['dk'] for r in m]);
 c=lambda n:np.array([r[n] for r in comp])[...,None]
 a=lambda n:np.array([r[n] for r in ln])[...,None]
 # Parallel L4+Cpar+Rp; use deliberately ideal 100nF C21 from handoff with no package parasitics.
 cp=1/((2*np.pi*c('srf'))**2*c('L')); zL=1/(1/c('Rp')+1/(1j*W*c('L'))+1j*W*cp)+1/(1j*W*100e-9)
 stub=line(z,er,1.797,w); A,B,Cc,D=stub[...,0,0],stub[...,0,1],stub[...,1,0],stub[...,1,1];zstub=(A*zL+B)/(Cc*zL+D)
 # Pad estimate from Gerber overlap plus parallel-plate approximation: 1.6 mm² to G1. J2 G1 antipad means no direct parallel plate to G1.
 cpad=(8.8541878128e-12*dk*1.6e-6/(h*1e-3))[...,None]*a('padscale')
 T=series(1j*W*a('Llaunch'))@shunt(1j*W*a('Claunch'))@line(zl,el,3.698,w)@shunt(1j*W*c('D7')+1/zstub)@line(z,er,2.753,w)@series(1/(1j*W*c('C15')))@line(z,er,3.011,w)@shunt(1/c('R43'))@series(c('R41'))@shunt(1/c('R42'))@line(z,er,13.907,w)@shunt(1j*W*cpad)
 A,B,Cc,D=T[...,0,0],T[...,0,1],T[...,1,0],T[...,1,1]; den=A+B/50+Cc*50+D
 return np.stack([(A+B/50-Cc*50-D)/den,2/den,2*(A*D-B*Cc)/den,(-A+B/50-Cc*50+D)/den],axis=-1)
def db(a):return 20*np.log10(np.maximum(abs(a),1e-15))
def stats(s,m,comp,l,tag):
 q=db(s); i=np.unravel_index(np.argmax(q[:,:,0]),q[:,:,0].shape); j=np.unravel_index(np.argmin(q[:,:,1]),q[:,:,1].shape); return {'group':tag,'cases':int(s.shape[0]),'S11_db_min':float(q[:,:,0].min()),'S11_db_worst':float(q[i[0],i[1],0]),'S11_worst_at_GHz':float(F[i[1]]/1e9),'S21_db_min':float(q[j[0],j[1],1]),'S21_db_max':float(q[:,:,1].max()),'S11_worst_case':{'manufacturing':m[i[0] if len(m)>1 else 0],'component':comp[i[0] if len(comp)>1 else 0],'launch':l[i[0] if len(l)>1 else 0]},'worst_by_frequency':[{ 'f_GHz':float(f/1e9),'S11_worst_db':float(q[:,i,0].max()),'S21_min_db':float(q[:,i,1].min()),'S21_max_db':float(q[:,i,1].max()) } for i,f in enumerate(F)]}
# Published part tolerance and explicit assumption for SRF upper/diode lower, Rp sensitivity.
ca={'L':[27e-9*.95,27e-9*1.05],'srf':[1.7e9,2.5e9],'D7':[.07e-12,.15e-12],'C15':[95e-12,105e-12],'R41':[17.82,18.18],'R42':[297,303],'R43':[297,303],'Rp':[1500,6000]}
cc=[dict(zip(ca,vals)) for vals in itertools.product(*ca.values())]; la={'Llaunch':[.2e-9,.8e-9],'Claunch':[.10e-12,.35e-12],'padscale':[.8,1.2]};lc=[dict(zip(la,v)) for v in itertools.product(*la.values())]; allstats=[]
for tag,m,c,l in [('nominal',[nom],[component],[launch]),('manufacturing',rows,[component],[launch]),('component_corner',[nom],cc,[launch]),('connector_pad_corner',[nom],[component],lc)]:
 s=calc(m,c,l);allstats.append(stats(s,m,c,l,tag));print(tag,allstats[-1]['S11_db_worst'],allstats[-1]['S21_db_min'])
# Fully crossed process, component, connector envelope. Each case is a deterministic stress corner, not statistical probability.
mi=[];ci=[];li=[]
for m in rows[:65]:
 for c in cc:
  for l in lc:mi.append(m);ci.append(c);li.append(l)
S=calc(mi,ci,li);allstats.append(stats(S,mi,ci,li,'combined_corners'));print('combined',len(mi),allstats[-1]['S11_db_worst'],allstats[-1]['S21_db_min'])
# Source/load mismatch does not change intrinsic 50-ohm S; compute load-dependent Gamma_in and transducer gain.
# Illustrative VSWR <= 2 for both terminations, no manufacturer S1P for antenna/receiver.
rng=np.random.default_rng(20261231); n=60000; idx=rng.integers(0,len(S),n); sample=S[idx]; gs=(rng.random(n)/3*np.exp(1j*rng.uniform(0,2*np.pi,n)))[:,None];gl=(rng.random(n)/3*np.exp(1j*rng.uniform(0,2*np.pi,n)))[:,None]
s11,s21,s12,s22=(sample[...,i] for i in range(4));gamma=s11+s12*s21*gl/(1-s22*gl);gt=abs(s21)**2*(1-abs(gs)**2)*(1-abs(gl)**2)/abs((1-s11*gs)*(1-s22*gl)-s12*s21*gs*gl)**2
# Nominal worst-phase grid includes exact |Gamma|=1/3 and matched state; independent of combined random search.
phase=np.linspace(0,2*np.pi,32,endpoint=False);gamma_values=np.r_[0,np.exp(1j*phase)/3];g1,g2=np.meshgrid(gamma_values,gamma_values,indexing='ij');g1=g1.ravel()[:,None];g2=g2.ravel()[:,None];q=calc([nom],[component],[launch])[0];a,b,c,d=q.T;gin=a+c*b*g2/(1-d*g2);gtn=abs(b)**2*(1-abs(g1)**2)*(1-abs(g2)**2)/abs((1-a*g1)*(1-d*g2)-c*b*g1*g2)**2
mismatch={'nominal_phase_grid_cases':int(len(g1)),'nominal_gamma_in_worst_db':float(db(gin).max()),'nominal_transducer_gain_min_db':float((10*np.log10(gtn)).min()),'nominal_transducer_gain_max_db':float((10*np.log10(gtn)).max()),'sampled_combined_cases':n,'sampled_gamma_in_worst_db':float(db(gamma).max()),'sampled_GT_min_db':float((10*np.log10(gt)).min()),'sampled_GT_max_db':float((10*np.log10(gt)).max()),'assumption':'source and load Gamma magnitude <= 1/3, arbitrary phase; illustrative, not measured QU1712B or NEO-M9N S1P; 60k random draws, not guaranteed extremum'}
result={'frequency_GHz':(F/1e9).tolist(),'nominal_s_db':db(calc([nom],[component],[launch])[0]).tolist(),'order':['S11','S21','S12','S22'],'groups':allstats,'mismatch':mismatch,'assumptions':{'srflimit':'Murata min 1.7GHz; 2.5GHz upper assumed','D7':'Nexperia typ 0.1pF, max .15pF at 1MHz; .07 lower assumed','Rp':'3000Ω handoff, 1500–6000 stress','launch':'series .2–.8nH and shunt .1–.35pF engineering sensitivity, not measured','pad':'parallel plate from actual U4 pad area and prepreg, scale ±20% assumed','line':'2D FDM Z0 and eps_eff, loss estimate dielectric + skin resistance with 1.3 return factor; trace lengths from handoff; no EM discontinuity/gap/cavity coupling','C21':'ideal 100nF reference, package ESL/SRF unknown'}};(P/'rf_sensitivity.json').write_text(json.dumps(result,indent=2));print('mismatch',mismatch)

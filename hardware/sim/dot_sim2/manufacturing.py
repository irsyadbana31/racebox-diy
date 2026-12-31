"""Deterministic manufacturing screening: quasi-static 2D finite-volume, not 3D yield proof.
All ranges stated by source/engineering assumption in SIM2 report.
"""
import pathlib,itertools,json,math,csv,functools
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from shapely import from_wkb
from shapely.geometry import box
from shapely.affinity import translate
P=pathlib.Path(__file__).parent; M=json.loads((P/'gerber_measurements.json').read_text()); EPS0=8.8541878128e-12; C0=299792458.
@functools.lru_cache(maxsize=2048)
def cap(kind,step,h,t,etch,dk,mask_er,c1,c2):
 x=np.arange(-2+step/2,2,step); z=np.arange(step/2,1.2,step);X,Z=np.meshgrid(x,z,indexing='ij')
 if kind=='usb':
  w0=M['usb_dp']['width_mm'];w=w0*etch; pitch=M['usb_dp']['width_mm']+M['usb_dp']['left_gap_mm']; a=(pitch-w)/2; g=.25655-(w-w0); p=(X>=a)&(X<=a+w);n=(X<=-a)&(X>=-a-w);gs=abs(X)>=a+w+g; strips=[p,n];vals=[1.,-1.]
 else:
  spec=M['rf_cross_section'] if kind=='rf' else M['launch']; w0=spec['width_mm'];w=w0*etch; p=abs(X)<=w/2;gl=spec['left_gap_mm']-(w-w0);gr=spec['right_gap_mm']-(w-w0);gs=(X<=-w/2-gl)|(X>=w/2+gr);strips=[p]; vals=[1.]
 mz=(Z>=h)&(Z<=h+t);l=np.zeros(X.shape,np.int8);l[gs&mz]=1;l[:,0]=1;l[0,:]=l[-1,:]=l[:,-1]=1
 for k,p in enumerate(strips,2):l[p&mz]=k
 E=np.where(Z<h,dk,1.)
 if mask_er:
  E[(Z>=h)&(Z<=h+c1)]=mask_er;mx=gs.copy()
  for p in strips:mx|=p
  E[mx&(Z>h+t)&(Z<=h+t+c2)]=mask_er
 fixed=l>0;id=np.full(l.shape,-1,dtype=int);id[~fixed]=np.arange((~fixed).sum());v=np.zeros(l.shape)
 for k,p in enumerate(vals,2):v[l==k]=p
 rr=[];cc=[];vv=[];rhs=np.zeros((~fixed).sum());diag=rhs.copy();faces=[]
 for s1,s2 in [((slice(None,-1),slice(None)),(slice(1,None),slice(None))),((slice(None),slice(None,-1)),(slice(None),slice(1,None)))]:
  a,b=E[s1],E[s2];l1,l2=l[s1],l[s2];g=np.where((l1>0)&(l2==0),2*b,np.where((l2>0)&(l1==0),2*a,2*a*b/(a+b)));faces.append((s1,s2,g));ia,ib=id[s1],id[s2]
  for i,j,w in [(ia,ib,v[s2]),(ib,ia,v[s1])]:
   ok=i>=0;np.add.at(diag,i[ok],g[ok]);both=ok&(j>=0);rr.append(i[both]);cc.append(j[both]);vv.append(-g[both]);known=ok&(j<0);np.add.at(rhs,i[known],g[known]*w[known])
 n=len(rhs);rr.append(np.arange(n));cc.append(np.arange(n));vv.append(diag);A=coo_matrix((np.concatenate(vv),(np.concatenate(rr),np.concatenate(cc))),shape=(n,n)).tocsr();v[~fixed]=spsolve(A,rhs)
 return sum(np.sum(g*(v[a]-v[b])**2) for a,b,g in faces)*EPS0/(2 if kind=='usb' else 1)
def solve(params,step=.010):
 h,t,etch,dk,er,c1,c2=params;ret=[]
 for kind in ['rf','launch','usb']:
  vac=cap(kind,step,h,t,etch,1.,0,0,0);c=cap(kind,step,h,t,etch,dk,er,c1,c2);ret.append((float((2 if kind=='usb' else 1)/(C0*np.sqrt(vac*c))),float(c/vac)))
 return ret
# Manufacturer publishes trace width ±20%, board thickness ±10% (NOT a prepreg tolerance), and typical mask parameters.
# Individual prepreg ±10%, Dk ±0.2 and Cu ±20% are deliberate engineering stress assumptions, not verified vendor guarantees.
if __name__=="__main__":
 nom=(.0994,.035,1.,4.1,3.8,.0305,.0152)
 axes=[(.08946,.10934),(.028,.042),(.8,1.2),(3.9,4.3),(3.5,3.8),(.025,.035),(.010,.030)]
 # Joint soldermask thickness corners keep C1/C2 correlated (low-low, high-high), not physically contradicted extremes.
 scenarios=[tuple(a)+(k[0],k[1]) for a in itertools.product(*axes[:5]) for k in [(axes[5][0],axes[6][0]),(axes[5][1],axes[6][1])]]
 scenarios=[nom]+scenarios
 # One-factor low/high cases for ranking independent of the simultaneous extremes.
 for i,ends in enumerate(axes):
  for v in ends:
   a=list(nom);a[i]=v;scenarios.append(tuple(a))
 scenarios=list(dict.fromkeys(scenarios));rows=[]
 for i,p in enumerate(scenarios):
  r=solve(p);row=dict(zip(['h_mm','cu_mm','etch_factor','dk','mask_er','mask_substrate_mm','mask_over_cu_mm'],p));row.update({'rf_z':r[0][0],'rf_eeff':r[0][1],'launch_z':r[1][0],'launch_eeff':r[1][1],'usb_zdiff':r[2][0],'usb_eeff':r[2][1],'grid_mm':.01});rows.append(row)
  if i%8==0:print('corner',i,'/',len(scenarios),row,flush=True)
  (P/'manufacturing_corners.json').write_text(json.dumps(rows,indent=2))
 # Refine exact extrema found on 10-um mesh to 5 um.
 idx={0}
 for k in ['rf_z','usb_zdiff','launch_z']:
  idx.add(min(range(len(rows)),key=lambda i:rows[i][k]));idx.add(max(range(len(rows)),key=lambda i:rows[i][k]))
 ref=[]
 for i in sorted(idx):
  p=scenarios[i];r=solve(p,.005);q=dict(rows[i]);q.update({'rf_z':r[0][0],'rf_eeff':r[0][1],'launch_z':r[1][0],'launch_eeff':r[1][1],'usb_zdiff':r[2][0],'usb_eeff':r[2][1],'grid_mm':.005,'coarse_index':i});ref.append(q);print('refined',i,q,flush=True)
 (P/'manufacturing_refined_extrema.json').write_text(json.dumps(ref,indent=2));
 # Actual aperture registration sweep: no invented mask opening around the straight RF trace.
 G=P/'gerber_geometry';metal=from_wkb((G/'top.wkb').read_bytes());op=from_wkb((G/'topmask.wkb').read_bytes());line=metal.intersection(box(117.0,53.0,117.4,57.5)); register=[]
 for dx,dy in itertools.product([-.025,0,.025],repeat=2):register.append({'dx_mm':dx,'dy_mm':dy,'straight_trace_overlap_opening_mm2':float(line.intersection(translate(op,dx,dy)).area)})
 (P/'mask_registration.json').write_text(json.dumps(register,indent=2));print('mask registration:',register)

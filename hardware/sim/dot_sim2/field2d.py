"""Independent electrostatic cross-section estimate, not openEMS/gerber2ems.
Cell-centered finite-volume solve of div(epsilon grad V)=0; exact measured widths/gaps quantized by grid.
"""
import json, pathlib, os, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
P=pathlib.Path(__file__).parent; M=json.loads((P/'gerber_measurements.json').read_text()); eps0=8.8541878128e-12; c=299792458.
def solve(kind,h,er,mask,mode):
 x=np.arange(-2+h/2,2,h); z=np.arange(h/2,1.2,h); X,Z=np.meshgrid(x,z,indexing='ij'); H=.0994; t=.035; spec=M['rf_cross_section'] if kind=='rf' else M['launch'] if kind=='launch' else None
 if kind=='usb':
  w=M['usb_dp']['width_mm']; s=M['usb_dp']['left_gap_mm']; gap=.25655; a=s/2; pos=(X>=a)&(X<=a+w); neg=(X<=-a)&(X>=-a-w); edge=a+w+gap; gnd=(abs(X)>=edge); strips=[pos,neg]; vals=[1.,-1. if mode=='odd' else 1.]
 else:
  w=spec['width_mm']; pos=abs(X)<=w/2; gl=spec['left_gap_mm'];gr=spec['right_gap_mm']; gnd=(X<=-w/2-gl)|(X>=w/2+gr); strips=[pos];vals=[1.]
 metalz=(Z>=H)&(Z<=H+t); labels=np.zeros(X.shape,dtype=np.int8); labels[gnd&metalz]=1; labels[:,0]=1; labels[0,:]=labels[-1,:]=labels[:,-1]=1
 for k,p in enumerate(strips,2):labels[p&metalz]=k
 E=np.where(Z<H,er,1.)
 if mask:
  # Conformal step profile: 30.5 um on exposed substrate, 15.2 um over Cu.
  mat=(Z>=H)&(Z<=H+.0305); E[mat]=mask
  metalx=gnd.copy()
  for p in strips:metalx|=p
  E[metalx&(Z>H+t)&(Z<=H+t+.0152)]=mask
 nx,nz=E.shape; N=nx*nz; fixed=labels>0; index=np.arange(N).reshape(E.shape); id=np.full(E.shape,-1,dtype=int);id[~fixed]=np.arange((~fixed).sum()); potential=np.zeros(E.shape)
 for k,v in enumerate(vals,2):potential[labels==k]=v
 rr=[];cc=[];vv=[];rhs=np.zeros((~fixed).sum()); diag=np.zeros_like(rhs)
 for sl1,sl2 in [((slice(None,-1),slice(None)),(slice(1,None),slice(None))),((slice(None),slice(None,-1)),(slice(None),slice(1,None)))]:
  a,b=E[sl1],E[sl2]; l1,l2=labels[sl1],labels[sl2]; conduct=np.where((l1>0)&(l2==0),2*b,np.where((l2>0)&(l1==0),2*a,2*a*b/(a+b))); ia,ib=id[sl1],id[sl2]; pa,pb=potential[sl1],potential[sl2];
  for i,j,pother in [(ia,ib,pb),(ib,ia,pa)]:
   valid=i>=0; np.add.at(diag,i[valid],conduct[valid]); both=valid&(j>=0);rr.extend(i[both]);cc.extend(j[both]);vv.extend(-conduct[both]); known=valid&(j<0);np.add.at(rhs,i[known],conduct[known]*pother[known])
 n=len(rhs); rr.extend(np.arange(n));cc.extend(np.arange(n));vv.extend(diag); A=coo_matrix((vv,(rr,cc)),shape=(n,n)).tocsr();potential[~fixed]=spsolve(A,rhs)
 # Discrete energy of the same finite-volume operator. For symmetric odd
 # excitation (+1,-1), total energy = Codd*1^2; single-port energy=C/2.
 Q=0.
 for sl1,sl2 in [((slice(None,-1),slice(None)),(slice(1,None),slice(None))),((slice(None),slice(None,-1)),(slice(None),slice(1,None)))]:
  l1,l2=labels[sl1],labels[sl2];a,b=E[sl1],E[sl2];v1,v2=potential[sl1],potential[sl2]; conduct=np.where((l1>0)&(l2==0),2*b,np.where((l2>0)&(l1==0),2*a,2*a*b/(a+b))); Q+=np.sum(conduct*(v1-v2)**2)
 return Q*eps0/(2 if kind=='usb' else 1)

out=[]
for h in [.010,.005]:
 for kind in ['rf','launch','usb']:
  mode='odd' if kind=='usb' else 'single'; C0=solve(kind,h,1.,0,mode)
  for mask in [0,3.5,3.8]:
   C=solve(kind,h,4.1,mask,mode); z=1/(c*np.sqrt(C*C0))*(2 if kind=='usb' else 1); row={'kind':kind,'grid_mm':h,'mask_er':mask,'Z_ohm':float(z),'C_F_m':float(C),'C0_F_m':float(C0),'epsilon_eff':float(C/C0)};out.append(row);print(row,flush=True)
 (P/'field2d_new.json').write_text(json.dumps(out,indent=2))

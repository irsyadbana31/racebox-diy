"""Quasi-static 2D electrostatic finite-volume solver for actual sampled cross sections.
Floating non-GND copper has an equipotential unknown with zero net charge.
Ground plane ideal, each slice independently, no launches/3D/crosstalk signoff.
"""
import json,math,itertools,pathlib,sys,time
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
P=pathlib.Path(__file__).resolve().parent
sections=json.loads((P/'usb_sections.json').read_text())['sections']
EPS=8.8541878128e-12; C=299792458.
def cap(sec,step,h,t,etch,dk,mask_er,mask_sub,mask_over,power_ac_ground=False):
 x=np.arange(-2+step/2,2,step);z=np.arange(step/2,1.2,step)
 X,Z=np.meshgrid(x,z,indexing='ij')
 # l: fixed ground -1, fixed D+ -2, fixed D- -3, dielectric 0, floating conductor >0.
 l=np.zeros(X.shape,np.int16);metal=(Z>=h)&(Z<h+t);float_ids={};conductors=np.zeros_like(l,dtype=bool)
 δ=(etch-1)*.16/2
 for m in sec['copper']:
  net=m['net'];lo=m['lo_mm'];hi=m['hi_mm']
  # Apply absolute etch edge shift to all copper as a screening assumption.
  lo-=δ;hi+=δ;area=(X>=lo)&(X<hi)&metal
  if not area.any():continue
  if net=='GND' or (power_ac_ground and net=='3V3_SYS'):label=-1
  elif net=='USB_DP':label=-2
  elif net=='USB_DM':label=-3
  else:
   label=float_ids.setdefault(net,len(float_ids)+1)
  if ((l!=0)&area&(l!=label)).any():raise ValueError('overlapping copper; invalid corner')
  l[area]=label;conductors|=area
 # Outer boundary ideal ground, approximates distant return; USB pair inside.
 l[:,0]=-1;l[0,:]=l[-1,:]=l[:,-1]=-1
 e=np.where(Z<h,dk,1.)
 if mask_er:
  covered=np.ones_like(l,bool)
  for a,b in sec['mask_openings']:covered&=~((X>=a)&(X<=b))
  mx=conductors.any(axis=1)[:,None]
  e[covered&(Z>=h)&(Z<=h+mask_sub)]=mask_er
  e[covered&mx&(Z>=h+t)&(Z<=h+t+mask_over)]=mask_er
 # All cells of a floating net share one node. Sum KCL over its boundary => zero net charge.
 diel=l==0;ids=np.full(l.shape,-1,dtype=np.int32);ids[diel]=np.arange(diel.sum(),dtype=np.int32);n=int(diel.sum())
 for i in float_ids.values():
  if (l==i).any():ids[l==i]=n;n+=1
 v=np.zeros(l.shape);v[l==-2]=1;v[l==-3]=-1
 diag=np.zeros(n);rhs=np.zeros(n);rr=[];cc=[];vv=[];faces=[]
 for s1,s2 in [((slice(None,-1),slice(None)),(slice(1,None),slice(None))),((slice(None),slice(None,-1)),(slice(None),slice(1,None)))]:
  a,b=e[s1],e[s2];la,lb=l[s1],l[s2];ia,ib=ids[s1],ids[s2]
  g=np.where((la!=0)&(lb==0),2*b,np.where((lb!=0)&(la==0),2*a,2*a*b/(a+b)))
  g=np.where((la!=0)&(lb!=0)&(la==lb),0,g);faces.append((s1,s2,g))
  for i,j,jv in [(ia,ib,v[s2]),(ib,ia,v[s1])]:
   ok=(i>=0)&(i!=j);np.add.at(diag,i[ok],g[ok]);both=ok&(j>=0);rr.append(i[both]);cc.append(j[both]);vv.append(-g[both]);fixed=ok&(j<0);np.add.at(rhs,i[fixed],g[fixed]*jv[fixed])
 rr.append(np.arange(n));cc.append(np.arange(n));vv.append(diag);A=coo_matrix((np.concatenate(vv),(np.concatenate(rr),np.concatenate(cc))),shape=(n,n)).tocsc();sol=spsolve(A,rhs);valid=ids>=0;v[valid]=sol[ids[valid]]
 # Under +/-1 V, Cdiff = sum(g*dv^2)*eps/4, i.e. energy/(.5*Vdiff^2).
 cd=sum(np.sum(g*(v[a]-v[b])**2) for a,b,g in faces)*EPS/4
 return cd,{net:float(v[l==idx][0]) for net,idx in float_ids.items() if (l==idx).any()}
def run(sec,case,step):
 h,t,etch,dk,er,c1,c2,ac=case
 c0,_=cap(sec,step,h,t,etch,1.,0,0,0,ac)
 c,fl=cap(sec,step,h,t,etch,dk,er,c1,c2,ac)
 return dict(x_mm=sec['x_mm'],grid_mm=step,h_mm=h,cu_mm=t,etch_factor=etch,dk=dk,mask_er=er,mask_sub_mm=c1,mask_cu_mm=c2,ac_ground_3v3=ac,zdiff_ohm=1/(C*np.sqrt(c*c0)),epsilon_eff=c/c0,floating_net_V_for_2Vdiff=fl)
def main():
 nom=(.0994,.035,1.,4.1,3.8,.0305,.0152,False)
 lo=(.08946,.042,1.2,4.3,3.8,.035,.030,True)
 hi=(.10934,.028,.8,3.9,3.5,.025,.010,False)
 cases=[('nom_mask_float',nom),('nom_mask_power_ac_gnd',nom[:-1]+(True,)),('nom_air',nom[:4]+(0,0,0,False)),('low_z_stress',lo),('high_z_stress',hi)]
 rows=[];start=time.monotonic()
 for st in [.010,.005]:
  for sec, (name,case) in itertools.product(sections,cases):
   out=run(sec,case,st);out['case']=name;rows.append(out);print(name,st,sec['x_mm'],round(out['zdiff_ohm'],3),'ohm',flush=True)
   (P/'usb_fdm_results.json').write_text(json.dumps(rows,indent=2))
 # Refine extrema and one nominal section at 2.5µm.
 candidates=[r for r in rows if r['grid_mm']==.005]
 sel={min(range(len(candidates)),key=lambda i:candidates[i]['zdiff_ohm']),max(range(len(candidates)),key=lambda i:candidates[i]['zdiff_ohm']),next(i for i,r in enumerate(candidates) if r['case']=='nom_mask_float' and r['x_mm']==35)}
 for i in sorted(sel):
  r=candidates[i];sec=next(s for s in sections if s['x_mm']==r['x_mm']);case=next(c for n,c in cases if n==r['case']);out=run(sec,case,.0025);out['case']=r['case'];rows.append(out);print('refined',out,flush=True);(P/'usb_fdm_results.json').write_text(json.dumps(rows,indent=2))
 print('elapsed_s',time.monotonic()-start)
if __name__=='__main__': main()

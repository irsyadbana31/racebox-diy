"""Estimate only. DC square mesh from native trace, fill, probe pad and via geometry.
Run from the export directory with NumPy, Shapely 2 and SciPy.
35/17.5 um outer/inner foil, 20 um barrel plating, 1.4/0.2 mm spans.
Ideal equipotential pad faces and via rims. Contact, component, manufacturing
variation and etched sidewall effects excluded. Check mesh sensitivity and bench.
"""
from geo import *
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
import sys
cases={'VBUS':['J1.A4B9 J1.B4A9','U2.1 U2.24'],
 'BAT_RAW':['J5.1','F1.1'],'VBAT_PROT':['Q3.2','U2.13 U2.14'],
 'VSYS':['L1.2','U6.10 U6.11 U6.12 U6.13','U2.15 U2.16'],
 '3V3_SYS':['U6.4 U6.5','U1.2','U5.5','U8.2 U8.3','J3.4']}
def calc(n,step):
 layers=[1,16,2]
 holes=[(x,y,r['HoleDiameter']*.0254) for r,(m,x,y,d) in zip(V,v) if m==n]
 links=[]; terminals={}; offset=0
 for h,j in enumerate(layers):
  faces=[(k,g) for m,t,k,g in obs if m==n and t in [0,j]]
  union=sh.union_all([g for k,g in faces])
  cell=set()
  for g in sh.get_parts(union):
   x,y,u,t=np.array(g.bounds)/step
   a,b=np.mgrid[int(x):int(u)+1,int(y):int(t)+1]
   keep=sh.contains_xy(g,a*step,b*step)
   cell.update(zip(a[keep],b[keep]))
  cells=np.array(sorted(cell),dtype=int)
  if not len(cells):continue
  x,y=cells.T*step
  label=np.arange(len(x))
  for i,(a,b,d) in enumerate(holes):
   r=np.hypot(x-a,y-b)
   label[r<d/2+step*.65]=-i-1
  for k,g in faces:
   if '.' in str(k) and any(k in s.split() for s in cases[n]):
    lab=-len(holes)-1-cases[n].index(next(s for s in cases[n] if k in s.split()))
    label[sh.contains_xy(g,x,y)]=lab
  unique,ids=np.unique(label,return_inverse=True)
  ids+=offset
  for i,q in enumerate(unique):
   if q>=0:break
   terminals[j,-q-1]=offset+i
  offset+=len(unique)
  ix=np.full(tuple(cells.max(axis=0)+2),-1,dtype=int)
  ix[tuple(cells.T)]=ids
  for delta in [[0,1],[1,0]]:
   b=ix[tuple((cells+delta).T)]
   ok=(b>=0)&(b!=ids)
   links.append((ids[ok],b[ok],np.full(ok.sum(),(17.5 if j==16 else 35)/17.24)))
 for i,(_,_,d) in enumerate(holes):
  for a,b,h in [(1,16,1.4),(16,2,.2)]:
   links.append(([terminals[a,i]],[terminals[b,i]],[math.pi*d*.020/(.01724*h)]))
 a,b,g=map(np.concatenate,zip(*links))
 A=coo_matrix((np.r_[g,g,-g,-g],(np.r_[a,b,a,b],np.r_[a,b,b,a])),shape=(offset,offset)).tocsr()
 for i,term in enumerate(cases[n][1:],1):
  src=terminals[c[cases[n][0].split('.')[0]]['Layer'],len(holes)]
  end=terminals[c[term.split('.')[0]]['Layer'],len(holes)+i]
  # Retain only source-connected copper
  from scipy.sparse.csgraph import connected_components
  _,cc=connected_components(A)
  use=cc==cc[src];assert use[end],(n,term)
  use[end]=False
  rhs=np.zeros(offset);rhs[src]=1
  sol=spsolve(A[use][:,use],rhs[use])
  r=sol[use[:src].sum()]
  print('estimate',n,cases[n][0],'to',term,'mesh mm',step,'mOhm 20C %.3f 60C %.3f'%(r,r*1.1572),flush=True)
if __name__=='__main__':
 for n in sys.argv[2:] or cases:calc(n,float(sys.argv[1]))

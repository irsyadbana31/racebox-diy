from shapely.geometry import *
from shapely.ops import unary_union
import json,zipfile,math
C,L,V=[json.load(open(k+'.json')) for k in ('Component','Line','Via')]
c={r['Designator']:r for r in C}
v=[(r['Net'],r['X']*.0254,r['Y']*.0254,r['Diameter']*.0254) for r in V]
l=[[r['Net'],r['Layer'],*[r[k]*.0254 for k in ('StartX','StartY','EndX','EndY','LineWidth')]] for r in L]
z=zipfile.ZipFile('Gerber_PCB1.zip')
p=json.loads(z.read('FlyingProbeTesting.json'))
rows=next(v['rows'] for v in p.values() if isinstance(v,dict) and 'PIN_NAME' in v['fields'])
pads=[]
for r in rows:
 k=r[1].replace('_','.')
 w,h=r[9]*.0127,r[10]*.0127
 if int(r[13])%180==90:w,h=h,w
 x,y=r[2]*.0254,r[3]*.0254
 pads.append((k,x,y,w,h,r[5]))
def show(ns):
 for i,(n,j,*xy) in enumerate(l):
  if n in ns.split(): print(i,n,j,*[round(x,3) for x in xy])
def parts(ns):
 for k,x,y,w,h,t in pads:
  a=k.split('.')[0]
  if a in ns.split():print(k,next((p['net'] for p in c[a]['Pads'] if p['padNumber']==k.split('.')[-1]),''),*[round(i,3) for i in [x,y,w,h]])
def area(x,y,a,b,js=[1]):
 g=box(x,y,a,b)
 for i,(n,j,u,t,h,k,w) in enumerate(l):
  if j in js and g.intersects(LineString([(u,t),(h,k)])):print(i,n,j,*[round(d,3) for d in [u,t,h,k,w]])
 print('vias',[(n,round(u,2),round(t,2)) for n,u,t,d in v if g.contains(Point(u,t))])
 print('pads',[(k,round(u,2),round(t,2)) for k,u,t,w,h,s in pads if g.contains(Point(u,t))])
import shapely as sh, numpy as np
obs=[]
for i,(n,j,x,y,a,b,w) in enumerate(l):obs.append((n,j,i,LineString([(x,y),(a,b)]).buffer(w/2)))
for i,(n,x,y,d) in enumerate(v):obs.append((n,0,'v'+str(i),Point(x,y).buffer(d/2)))
for k,x,y,w,h,t in pads:
 a,i=k.split('.',1)
 if a not in c: continue
 n=next((p['net'] for p in c[a]['Pads'] if p['padNumber']==i),'')
 obs.append((n,c[a]['Layer'] if t=='SMD' else 0,k,box(x-w,y-h,x+w,y+h)))
for i,r in enumerate(json.load(open("Fill.json"))):
 p=r["ComplexPolygon"]["polygon"]
 obs.append((r["Net"],r["Layer"],'f'+str(i),Polygon(np.array([a*.0254 for a in p if type(a)!=str]).reshape(-1,2))))
for x,y in [(20,5.62),(112,5.62),(20,55.12),(112,55.12),(36,34.87),(104,17.87)]:
 obs.append(('',0,'NPTH',Point(x,y).buffer(1.6 if x in (20,112) else 2)))
def near(n,j,points,w=0,lim=.16,exclude=[]):
 g=LineString(points) if len(points)>1 else Point(points[0])
 return sorted([(round(g.distance(b)-w/2,3),m,str(i))for m,k,i,b in obs if i not in exclude and (k==0 or j==0 or j==k) and (m!=n or j==0 and '.' in str(i)) and g.distance(b)-w/2<lim])

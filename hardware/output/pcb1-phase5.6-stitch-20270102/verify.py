from pathlib import Path
import csv,json,zipfile,os
from shapely.geometry import box,LineString,Point,Polygon
from shapely.ops import unary_union
from gerbonara import GerberFile
os.chdir(Path(__file__).parent)
o=Path(".")
C,L,V=[json.load(open(k+'.json')) for k in ('Component','Line','Via')]
c={r['Designator']:(r['Layer'],r['ManufacturerId'],[(p['padNumber'],p['net']) for p in r['Pads']]) for r in C}
v=[(r['Net'],r['X']*.0254,r['Y']*.0254,r['Diameter']*.0254) for r in V]
l=[[r['Net'],r['Layer'],*[r[k]*.0254 for k in ('StartX','StartY','EndX','EndY','LineWidth')]] for r in L]
pins={r+'.'+i:n for r,(_,_,pads) in c.items() for i,n in pads if n}
for file in ('schematic.asc','pcb.asc'):
 s=(o/file).read_text(errors='replace').split('*NET*')[1].split('*MISC*')[0]
 d={}
 for group in s.split('*SIGNAL*')[1:]:
  n,*p=group.split()
  for k in p:
   if '.' in k:d[k]=n
 diff=set(pins.items())^set(d.items())
 print(file,len(d),'pin/net symmetric differences',len(diff),sorted(diff)[:10])
 assert not diff
z=zipfile.ZipFile(o/'Gerber_PCB1.zip')
p=json.loads(z.read('FlyingProbeTesting.json'))
rows=next(v['rows'] for v in p.values() if isinstance(v,dict) and 'PIN_NAME' in v['fields'])
mapping={};seen=set();over=[]
for r in rows:
 k=r[1].replace('_','.')
 if k in pins:seen.add(k);mapping.setdefault(pins[k],set()).add(r[6])
 if r[5]!='SMD':continue
 w,h=r[9]*.0127,r[10]*.0127
 if int(r[13])%180==90:w,h=h,w
 x,y=r[2]*.0254,r[3]*.0254
 rect=box(x-w,y-h,x+w,y+h)
 for n,a,b,d in v:
  if abs(a-x)<w+1 and abs(b-y)<h+1 and Point(a,b).distance(rect)<d/2:over.append((k,n,a,b))
assert not set(pins)-seen
print('probe nets',len(mapping),'missing pads',set(pins)-seen,'splits',{k:s for k,s in mapping.items() if len(s)!=1})
print('SMD bounding box via overlaps',len(over),sorted(set(k for k,*_ in over)))
assert len(mapping)==len(set.union(*mapping.values()))==len(set(pins.values())) and all(len(s)==1 for s in mapping.values())
for net in ('USB_DM','USB_DP'):
 pair=unary_union([LineString([(x,y),(a,b)]) for n,j,x,y,a,b,w in l if n==net and j==2])
 print(net,'layer 16 crossings',sorted({n for n,j,x,y,a,b,w in l if j==16 and n!='GND' and pair.intersects(LineString([(x,y),(a,b)]))}))
print('unique EP overlaps',sorted(set(over)))
assert not any(k not in ('U2.25','U6.15') for k,*_ in over)
clip=box(13,32,47,47)
plane=Polygon()
for obj in GerberFile.from_string(z.read('Gerber_InnerLayer2.G2').decode()).objects:
 for prim in obj.to_primitives():
  g=Polygon(prim.to_arc_poly().approximate_arcs(.00001).outline).buffer(0)
  if g.intersects(clip):
   g=g.intersection(clip)
   plane=plane.union(g) if prim.polarity_dark else plane.difference(g)
for net in ('USB_DM','USB_DP'):
 lines=[(j,LineString([(x,y),(a,b)]),w) for n,j,x,y,a,b,w in l if n==net]
 print(net, 'sum mm',sum(g.length for j,g,w in lines),'Bottom mm',sum(g.length for j,g,w in lines if j==2))
 corridor=unary_union([g.buffer(w/2) for j,g,w in lines if j==2])
 for n,x,y,d in v:
  if n==net:corridor=corridor.difference(Point(x,y).buffer(d/2+.26))
 missing=corridor.difference(plane)
 print('G2 uncovered mm2',missing.area,missing.bounds,'edge margin mm',corridor.distance(plane.boundary))
 for n,j,x,y,a,b,w in l:
  if j==16 and n!='GND':assert not LineString([(x,y),(a,b)]).buffer(w/2).intersects(corridor)
 assert missing.area < 1e-8
# Check the same continuous copper region covers both tracks and joins a known GND via.
for a in getattr(plane,'geoms',[plane]):
 if not a.covers(Point(16.4,35.8)):continue
 print('GND via region area mm2',a.area)
 for net in ('USB_DM','USB_DP'):
  trace=unary_union([LineString([(x,y),(u,b)]).buffer(w/2) for n,j,x,y,u,b,w in l if n==net and j==2])
  for n,x,y,d in v:
   if n==net:trace=trace.difference(Point(x,y).buffer(d/2+.26))
  print('GND-connected coverage',net,trace.difference(a).area)
  assert trace.difference(a).area<1e-8
  raw=unary_union([LineString([(x,y),(u,b)]).buffer(w/2) for n,j,x,y,u,b,w in l if n==net and j==2])
  uncovered=raw.difference(a)
  print(net,'raw G2 void bounds incl. launch antipad',uncovered.bounds)
  for n,x,y,d in v:
   if n==net:
    print(net,'launch G2 clearance measured from via center mm',Point(x,y).distance(a))
    uncovered=uncovered.difference(Point(x,y).buffer(d/2+.26))
  assert uncovered.area<1e-8

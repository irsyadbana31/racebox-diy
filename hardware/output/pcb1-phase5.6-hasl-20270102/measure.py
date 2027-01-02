from gerbonara import GerberFile
from zipfile import ZipFile
from shapely.geometry import Polygon, Point, box
from shapely import union_all
def polygons(f):
 for o in GerberFile.from_string(z.read('Gerber_'+f).decode()).objects:
  for p in o.to_primitives():
   try: yield Polygon(p.to_arc_poly().approximate_arcs(.0005).outline).buffer(0)
   except ZeroDivisionError:
    assert f.endswith(("GTO","GBO"))
    a,b=p.bounding_box()
    yield box(*a,*b)
from pathlib import Path
import math, json, csv, collections
from shapely.geometry import LineString
from shapely import STRtree
from shapely.ops import polygonize
prev=Path('../pcb1-phase5.5-resume-20270102')
def get(k,d=Path('.')):return json.loads((d/(k+'.json')).read_text())
def objects(z,f):return GerberFile.from_string(z.read('Gerber_'+f).decode()).objects
def copper(z,f):
 shapes=[]
 for o in objects(z,f):
  for g in o.to_primitives():
   assert g.polarity_dark
   shapes.append(Polygon(g.to_arc_poly().approximate_arcs(.001).outline).buffer(0))
 return union_all(shapes,grid_size=.00001)
def bounds(g):return tuple(round(x,6) for x in g.bounds)
z=ZipFile("Gerber_PCB1.zip")
mask=union_all([p for p in polygons("TopSolderMaskLayer.GTS") if p.intersects(box(75.5,7,78,9))])
a,b=[min(mask.geoms,key=lambda p:p.distance(pt)) for pt in [Point(76.2,8.5),Point(76.95,7.65)]]
print("C8-C50 mask web",a.distance(b));assert abs(a.distance(b)-.15238)<.00001
usb=('USB_DP','USB_DM')
lens=collections.Counter()
widths=collections.Counter()
paths={}
for j,k in [(1,'TopLayer.GTL'),(2,'BottomLayer.GBL')]:
 objs=objects(z,k)
 for t in get('Line'):
  if t['Layer']!=j or t['Net'] not in usb:continue
  l=LineString([(t['StartX']*.0254,t['StartY']*.0254),(t['EndX']*.0254,t['EndY']*.0254)])
  lens[t['Net']]+=l.length
  w=.15001 if t['LineWidth']<6 else .16
  matches=[o for o in objs if hasattr(o,'x1') and getattr(o.aperture,'diameter',None)==w and LineString([(o.x1,o.y1),(o.x2,o.y2)]).hausdorff_distance(l)<.00002]
  assert len(matches)==1,t
  widths[w]+=1
  o=matches[0]
  if j==2 and l.length>10:paths.setdefault(t['Net'],[]).append(LineString([(o.x1,o.y1),(o.x2,o.y2)]))
print('Gerber USB widths',widths,'lengths',lens,'skew',abs(lens[usb[0]]-lens[usb[1]]))
assert widths=={.16:24,.15001:6} and abs(lens[usb[0]]-lens[usb[1]])<.05
for x in paths['USB_DP']:
 pitch=x.distance(paths['USB_DM'][0])
 print('long run pitch',pitch,'edge gap',pitch-.16)
 assert abs(pitch-.38)<.0001
print('PASS')

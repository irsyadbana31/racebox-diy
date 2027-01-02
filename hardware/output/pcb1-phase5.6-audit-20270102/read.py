from gerbonara import GerberFile
from zipfile import ZipFile
from shapely.geometry import Polygon, Point, box, LineString
from shapely import union_all
from shapely.ops import nearest_points
import json,csv,math,re,collections,pickle
z=ZipFile('Gerber_PCB1.zip')
from functools import cache
@cache
def get(n):return json.load(open(n+'.json'))
refs={o['PrimitiveId']:o['Designator'] for o in get('Component')}
layers={'GTL':1,'G1':15,'G2':16,'GBL':2}
A=box(25.5,62.885,43.5,68.885)
K=box(10,62.2,44.9,68)
M=box(25.5,43.385,43.5,68.885)
Z=box(25.5,62.885,58.5,68.885)
clip=box(-1,-1,133,70)
def geoms(l):
 d=z.read(next(n for n in z.namelist() if n.endswith('.'+l))).decode()
 header=d[:d.index('G04 Copper Start')]
 for cat,part in re.findall(r'G04 (\w+) Start\*(.*?)(?=G04 |M02)',d,re.S):
  ff=GerberFile.from_string(header+part+'\nM02*')
  for o in ff.objects:
   assert o.polarity_dark
   (x,y),(xx,yy)=o.bounding_box()
   if xx<0 or x>132 or yy<0: continue
   nm='GND' if cat=='Copper' else ''
   ref=oid=''
   t=type(o).__name__
   core=None;r=0
   if cat in ['Via','Pad','Track']:
    if cat=='Track':
     assert t=='Line'
     def dist(p):return sum(abs(p[k]*.0254-a) for k,a in zip(['StartX','StartY','EndX','EndY'],[o.x1,o.y1,o.x2,o.y2]))
    else:
     def dist(p):return abs(p['X']*.0254-o.x)+abs(p['Y']*.0254-o.y)
    p=min((p for p in get('Line' if cat=='Track' else cat) if p.get('Layer',12) in (layers[l],12)),key=dist)
    assert dist(p)<0.004,(cat,o,p)
    nm,oid=p['Net'],p['PrimitiveId']
    if cat=='Pad':
     if not p['Metallization'] and p['Hole']:continue
     ref=refs.get(oid[:16],'')+'.'+p['PadNumber']
   if t=='Line':
    core=LineString([(o.x1,o.y1),(o.x2,o.y2)]);r=o.aperture.diameter/2
   elif t=='Flash' and hasattr(o.aperture,'diameter'):
    core=Point(o.x,o.y);r=o.aperture.diameter/2
   elif t=='Flash' and type(o.aperture).__name__=='RectangleAperture':
    core=box(x,y,xx,yy)
   if core is not None:g=core.buffer(r,quad_segs=128) if r else core
   else:
    g=union_all([Polygon(p.to_arc_poly().approximate_arcs(.0001).outline).buffer(0) for p in o.to_primitives()]).intersection(clip)
    core=g
   if g.is_empty:continue
   yield cat,nm,ref,oid,core,r,g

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
from shapely.geometry import MultiPoint,MultiPolygon
import shapely as sh,pickle,sys
import numpy as np
z=zipfile.ZipFile("Gerber_PCB1.zip")
pre="review"
def copper(k):
 fn=Path(pre+k+'.pickle')
 if fn.exists():return pickle.loads(fn.read_bytes())
 a=[]
 for obj in GerberFile.from_string(z.read('Gerber_'+k).decode()).objects:
  for prim in obj.to_primitives():
   assert prim.polarity_dark
   g=Polygon(prim.to_arc_poly().approximate_arcs(.001).outline).buffer(0)
   a.append(g)
 plane=sh.union_all(a,grid_size=.00001)
 fn.write_bytes(pickle.dumps(plane))
 return plane
layers={15:'InnerLayer1.G1',16:'InnerLayer2.G2',1:'TopLayer.GTL',2:'BottomLayer.GBL'}
ground={};planes={}
for j,k in layers.items():
 if pre and j in [1,2]:continue
 p=planes[j]=copper(k)
 g=ground[j]=max(p.geoms,key=lambda r:r.area)
 if j in (15,16):
  anchors=MultiPoint([(x,y) for n,x,y,d in v if n=="GND"]);g=ground[j]=MultiPolygon([r for r in p.geoms if r.intersects(anchors)])
 print(k,'area',g.area,'keepout',p.intersection(box(10,62.2,44.9,68)).area,'GND vias off main',[(round(x,2),round(y,2)) for n,x,y,d in v if n=='GND' and not g.contains(Point(x,y))],flush=True)
for net in ('SD_D0','SPI3_MISO','SPI3_CLK','LCD_CLK_MCU','LCD_CLK','SPI3_MOSI','SD_CLK','SD_CMD','USB_DP','USB_DM'):
 lengths=[]
 for j in [1,2]:
  path=unary_union([LineString([(x,y),(a,b)]) for n,h,x,y,a,b,w in l if n==net and h==j])
  for n,x,y,d in v:
   if n==net:path=path.difference(Point(x,y).buffer(d/2+.26))
  off=path.difference(ground[j+14])
  lengths.append([round(path.length,4),round(off.length,4)])
  if net in ('SD_D0','SPI3_MISO'):print(net,j,[(round(g.length,2),tuple(round(i,2) for i in g.bounds)) for g in getattr(off,'geoms',[off]) if g.length>.001])
 print(net,lengths)

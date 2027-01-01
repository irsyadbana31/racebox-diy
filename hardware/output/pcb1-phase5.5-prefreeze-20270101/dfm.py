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
for path in ('../pcb1-phase5.5-tuned-20261231/','.'):
 z=ZipFile(path+'/Gerber_PCB1.zip')
 print(path)
 for f in ('TopLayer.GTL','TopPasteMaskLayer.GTP','TopSolderMaskLayer.GTS'):
  ps=[p for p in polygons(f) if p.intersects(box(75.5,7,78,9))]
  a,b=[min(ps,key=lambda p:p.centroid.distance(Point(*xy))) for xy in [(76.2,8.5),(76.95,7.65)]]
  print(f,a.bounds,b.bounds,'gap mm',a.distance(b),'overlap mm2',a.intersection(b).area)
 for f in ('TopSilkscreenLayer.GTO','BottomSilkscreenLayer.GBO'):
  g=union_all(list(polygons(f)))
  print(f,g.bounds,'outside mm2',g.difference(box(8,8,124,60).buffer(8,quad_segs=128)).area)

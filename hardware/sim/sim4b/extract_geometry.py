"""Fresh Gerbonara extraction, no imported numerical results from old runs."""
import json, math, sys, zipfile, pathlib
from collections import defaultdict
import numpy as np
from gerbonara import GerberFile, ExcellonFile
from gerbonara.utils import MM, approximate_arc
from shapely.geometry import Point, LineString, Polygon, box, MultiPolygon
from shapely.ops import unary_union
from shapely.affinity import rotate, translate
from shapely import make_valid, to_wkb, from_wkb
ROOT=pathlib.Path(__file__).resolve().parents[3]
ZIP=ROOT/'hardware/output/pcb1-phase5.5-prefreeze-20270101/Gerber_PCB1.zip'
OUT=pathlib.Path(__file__).resolve().parent
G=OUT/'gerber_geometry'; G.mkdir(exist_ok=True)
LFILES={'top':'Gerber_TopLayer.GTL','g1':'Gerber_InnerLayer1.G1','g2':'Gerber_InnerLayer2.G2','bottom':'Gerber_BottomLayer.GBL','topmask':'Gerber_TopSolderMaskLayer.GTS','bottommask':'Gerber_BottomSolderMaskLayer.GBS'}
def polygons(g):
 if g.is_empty:return []
 if g.geom_type=='Polygon':return [g]
 if hasattr(g,'geoms'):return [p for item in g.geoms for p in polygons(item)]
 return []
def convert(p):
 t=type(p).__name__
 if t=='Circle': return Point(p.x,p.y).buffer(p.r,quad_segs=24)
 if t=='Rectangle':
  v=box(p.x-p.w/2,p.y-p.h/2,p.x+p.w/2,p.y+p.h/2)
  return rotate(v,p.rotation,origin=(p.x,p.y),use_radians=True) if p.rotation else v
 if t=='Line':return LineString([(p.x1,p.y1),(p.x2,p.y2)]).buffer(p.width/2,quad_segs=16)
 if t=='Arc':return LineString(list(approximate_arc(p.cx,p.cy,p.x1,p.y1,p.x2,p.y2,p.clockwise,max_error=0.001))).buffer(p.width/2,quad_segs=16)
 if t=='ArcPoly':return make_valid(Polygon(p.approximate_arcs(max_error=0.001).outline))
 raise ValueError(t)
def load_layer(zf,name):
 tmp=G/name; tmp.write_bytes(zf.read(name)); g=GerberFile.open(tmp)
 parts=[]; polarity=True; accum=Polygon()
 for obj in g.objects:
  for p in obj.to_primitives(unit=MM):
   if p.polarity_dark!=polarity:
    u=unary_union(parts); accum=accum.union(u) if polarity else accum.difference(u); parts=[]; polarity=p.polarity_dark
   parts.extend(polygons(convert(p)))
 u=unary_union(parts); accum=accum.union(u) if polarity else accum.difference(u)
 return make_valid(accum)
def intervals(g,axis,coord,lo,hi):
 l=LineString([(lo,coord),(hi,coord)] if axis=='x' else [(coord,lo),(coord,hi)]); q=g.intersection(l)
 lines=[q] if q.geom_type=='LineString' else list(getattr(q,'geoms',[])); out=[]
 for s in lines:
  if s.geom_type=='LineString' and s.length>0:
   b=s.bounds; out.append((b[0],b[2]) if axis=='x' else (b[1],b[3]))
 return sorted(out)
def section(g,axis,coord,lo,hi,center):
 ints=intervals(g,axis,coord,lo,hi); i=next(i for i,(a,b) in enumerate(ints) if a<=center<=b); a,b=ints[i]; return {'trace_interval_mm':[a,b], 'width_mm':b-a,'left_gap_mm':a-ints[i-1][1] if i else None,'right_gap_mm':ints[i+1][0]-b if i+1<len(ints) else None,'intervals_mm':ints}
def main():
 with zipfile.ZipFile(ZIP) as z:
  layers={k:load_layer(z,n) for k,n in LFILES.items()}; fpt=json.loads(z.read('FlyingProbeTesting.json')); dp=G/'Drill_PTH_Through_Via.DRL'; dp.write_bytes(z.read(dp.name)); drill=ExcellonFile.open(dp)
  vias=[]
  for o in drill.objects:
   for p in o.to_primitives(unit=MM):
    if type(p).__name__=='Circle':vias.append([p.x,p.y,p.r*2])
  json.dump(vias,open(G/'vias.json','w'))
  for k,v in layers.items():(G/(k+'.wkb')).write_bytes(to_wkb(v))
  pins=[dict(zip(fpt['pins']['fields'],r)) for r in fpt['pins']['rows']]; json.dump(pins,open(G/'pins.json','w'),indent=2)
  out={'source':str(ZIP.relative_to(ROOT)), 'rf_cross_section':section(layers['top'],'x',55,115.5,119.1,117.199),'launch':section(layers['top'],'x',62.5,110,115,112.499),'usb_dm':section(layers['bottom'],'y',35,38,43,40.34),'usb_dp':section(layers['bottom'],'y',35,38,43,40.72),'rf_mask_open_mm2':layers['topmask'].intersection(box(116.8,54.5,117.6,55.5)).area,'usb_mask_open_mm2':layers['bottommask'].intersection(box(21.5,40,22.5,41)).area,'via_count':len(vias)}
  for k,v in layers.items():out[k+'_area_mm2']=v.area
  print(json.dumps(out,indent=2)); json.dump(out,open(OUT/'gerber_measurements.json','w'),indent=2)
if __name__=='__main__':main()

"""Extract actual connected copper cross-sections with net IDs from matching CAD trace/via centerpoints."""
from pathlib import Path
import json,math
from shapely import from_wkb
from shapely.geometry import Point,LineString
from shapely.ops import unary_union
P=Path(__file__).resolve().parent
E=P.parents[1]/'output/pcb1-phase5.5-prefreeze-20270101'
G=P/'gerber_geometry'
bottom=from_wkb((G/'bottom.wkb').read_bytes()); mask=from_wkb((G/'bottommask.wkb').read_bytes())
components=list(bottom.geoms)
vias=json.loads((E/'Via.json').read_text()); lines=json.loads((E/'Line.json').read_text())
labels=[]
for poly in components:
 lab={r['Net'] for r in vias if poly.covers(Point(r['X']*.0254,r['Y']*.0254))}
 lab|={r['Net'] for r in lines if r['Layer']==2 and poly.covers(Point((r['StartX']+r['EndX'])*.0254/2,(r['StartY']+r['EndY'])*.0254/2))}
 labels.append(sorted(lab))
def sections(q,y0):
 s=[q] if q.geom_type=='LineString' else getattr(q,'geoms',[])
 return [[line.bounds[1]-y0,line.bounds[3]-y0] for line in s if line.geom_type=='LineString' and line.length>1e-9]
result=[]
for x in [20,25,31,35,39,43]:
 y0=(40.34+40.72001)/2
 path=LineString([(x,y0-2),(x,y0+2)])
 nets=[]
 for idx,poly in enumerate(components):
  for a,b in sections(poly.intersection(path),y0):
   nets.append(dict(lo_mm=a,hi_mm=b,net=labels[idx][0] if len(labels[idx])==1 else ('FLOAT_UNIDENTIFIED_'+str(idx)),candidates=labels[idx]))
 for n in ('USB_DP','USB_DM'):
  q=[s for s in nets if s['net']==n];assert len(q)==1 and abs(q[0]['hi_mm']-q[0]['lo_mm']-.16)<1e-5
 result.append(dict(x_mm=x,y_center_mm=y0,copper=sorted(nets,key=lambda r:r['lo_mm']),mask_openings=sections(mask.intersection(path),y0)))
route={n:{'strokes':[dict(layer=r['Layer'],start_mm=[r['StartX']*.0254,r['StartY']*.0254],end_mm=[r['EndX']*.0254,r['EndY']*.0254],width_mm=r['LineWidth']*.0254) for r in lines if r['Net']==n]} for n in ('USB_DP','USB_DM')}
for v in route.values():
 v['total_stroke_mm']=sum(math.dist(r['start_mm'],r['end_mm']) for r in v['strokes'])
 v['bottom_stroke_mm']=sum(math.dist(r['start_mm'],r['end_mm']) for r in v['strokes'] if r['layer']==2)
 v['top_stroke_mm']=v['total_stroke_mm']-v['bottom_stroke_mm']
out={'source':str(E.relative_to(P.parents[2])) if E.is_relative_to(P.parents[2]) else E.name,'sections':result,'route':route}
(P/'usb_sections.json').write_text(json.dumps(out,indent=2))
for s in result:print(s['x_mm'],[(round(r['lo_mm'],4),round(r['hi_mm'],4),r['net']) for r in s['copper']])
for n,v in route.items():print(n,v['total_stroke_mm'],v['bottom_stroke_mm'])

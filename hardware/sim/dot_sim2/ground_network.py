"""Ground membership derived from the complete four-layer artwork + plated drilling + FPT GND pins.
No synthetic stitching and no inferred GND merely from a crop seed.
"""
import json,pathlib,zipfile
from collections import defaultdict,Counter
import numpy as np
from shapely import from_wkb,to_wkb
from shapely.geometry import Point
from shapely.strtree import STRtree
from shapely.ops import unary_union
from geometry import polygons,ZIP,G
from gerbonara import ExcellonFile
from gerbonara.utils import MM
P=pathlib.Path(__file__).parent; layers=['top','g1','g2','bottom']; parts={k:polygons(from_wkb((G/(k+'.wkb')).read_bytes())) for k in layers};trees={k:STRtree(v) for k,v in parts.items()}; parent={ (k,i):(k,i) for k in layers for i in range(len(parts[k])) }
def root(x):
 while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
 return x
def union(a,b):
 a,b=root(a),root(b)
 if a!=b:parent[b]=a
def at(k,x,y):
 pt=Point(x,y);return [(k,int(i)) for i in trees[k].query(pt,predicate='intersects')]
via=[]
with zipfile.ZipFile(ZIP) as z:
 for name in ['Drill_PTH_Through_Via.DRL','Drill_PTH_Through.DRL']:
  f=G/name;f.write_bytes(z.read(name));ex=ExcellonFile.open(f)
  for o in ex.objects:
   for q in o.to_primitives(unit=MM):
    if type(q).__name__!='Circle':continue
    nodes=[i for k in layers for i in at(k,q.x,q.y)]
    for b in nodes[1:]:union(nodes[0],b)
    via.append({'x_mm':q.x,'y_mm':q.y,'drill_mm':q.r*2,'source':name,'nodes':nodes})
pins=json.loads((G/'pins.json').read_text()); seeds=defaultdict(list)
for pin in pins:
 net=pin['NET_NAME'];layer=pin['LAYER'];x=pin['PIN_X']*.0254;y=pin['PIN_Y']*.0254
 if not net:continue
 ll=['top'] if layer=='T' else ['bottom'] if layer=='B' else layers
 for k in ll:
  for i in at(k,x,y):seeds[root(i)].append((net,pin['PIN_NAME']))
roots={root(i) for i in parent};ground={r for r,n in seeds.items() if any(a=='GND' for a,b in n)}
conflicts={str(k):sorted(set(a for a,b in seeds[k] if a!='GND')) for k in ground if any(a!='GND' for a,b in seeds[k])}; print('components',len(roots),'GND roots',len(ground),'conflicts',conflicts,flush=True)
# Exclude roots with conflicting named signals, report explicitly rather than shorting.
ground={r for r in ground if all(a=='GND' for a,b in seeds[r])}
for k in layers:
 p=unary_union([g for i,g in enumerate(parts[k]) if root((k,i)) in ground]); (G/('fullground_'+k+'.wkb')).write_bytes(to_wkb(p));print(k,'ground area',p.area,flush=True)
out_by_hole={}
for v in via:
 if v['nodes'] and root(v['nodes'][0]) in ground:
  k=(round(v['x_mm'],4),round(v['y_mm'],4),round(v['drill_mm'],4))
  out_by_hole.setdefault(k,{k:v[k] for k in ('x_mm','y_mm','drill_mm','source')}|{'layers':sorted(set(k for k,i in v['nodes']))})
out=list(out_by_hole.values())
json.dump(out,open(G/'fullground_vias.json','w'),indent=2)
checks={}
for tag,n,xy in [('questioned_RF_via','GND',(115.694,49.072)),('LCD_CS','LCD_CS',(25.0,41.8)),('USB_DM','USB_DM',(25,40.34)),('USB_DP','USB_DP',(25,40.72))]:
 nodes=[i for layer in (layers if tag=='questioned_RF_via' else ['bottom']) for i in at(layer,*xy)]
 checks[tag]={'coordinate_mm':xy,'root_names':sorted(set(net for i in nodes for net,_ in seeds[root(i)])),'is_gnd':any(root(i) in ground for i in nodes),'nodes':nodes}
info={'all_plated_drill_entries':len(via),'ground_holes_deduplicated':len(out),'ground_stitching_vias':sum(x['source'].endswith('Via.DRL') for x in out),'conflicting_ground_roots_excluded':conflicts,'roots_ground':len(ground),'checks':checks,'method':'Gerber copper connected components joined at plated drill centers; named GND FPT pads seed roots; duplicate PTH/Via file entries deduplicated; named conflicting roots excluded.'}; print(json.dumps(info,indent=2));json.dump(info,open(P/'ground_network_check.json','w'),indent=2)

# Export named conductor roots separately; no forced connection to GND.
for name in ['CHIP_EN','LCD_CS','USB_DP','USB_DM']:
 named={r for r,pins in seeds.items() if any(n==name for n,_ in pins)}
 assert not (named&ground),name
 for layer in layers:
  poly=unary_union([g for i,g in enumerate(parts[layer]) if root((layer,i)) in named]);(G/(name.lower()+'_'+layer+'.wkb')).write_bytes(to_wkb(poly))
 named_vias={}
 for v in via:
  if v['nodes'] and root(v['nodes'][0]) in named:
   k=(round(v['x_mm'],4),round(v['y_mm'],4),round(v['drill_mm'],4)); named_vias.setdefault(k,{k:v[k] for k in ('x_mm','y_mm','drill_mm','source')}|{'layers':sorted(set(k for k,i in v['nodes']))})
 json.dump(list(named_vias.values()),open(G/(name.lower()+'_vias.json'),'w'),indent=2)

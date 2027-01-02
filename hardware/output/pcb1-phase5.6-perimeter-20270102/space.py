from identify import *
from shapely import affinity
d=Path(sys.argv[1] if len(sys.argv)>1 else '.')
z=ZipFile(d/'Gerber_PCB1.zip')
c=get(d,'Component');pads=get(d,'Pad')
def load(l,cat):
 if cat=='mask':return GerberFile.from_string(z.read(next(n for n in z.namelist() if n.endswith(l))).decode()).objects
 return section(z,l,cat)
def shape2(o):
 return union_all([Polygon(p.to_arc_poly().approximate_arcs(.0003).outline).buffer(0) for p in o.to_primitives()])
def shapes(l,cat):
 return [shape2(o) for o in load(l,cat) if any(o.bounding_box()[0][0]<x+7 and o.bounding_box()[1][0]>x-7 and o.bounding_box()[0][1]<18 and o.bounding_box()[1][1]>4 for x in (46.5,66.5))]
def group(l,cat):return union_all(shapes(l,cat))
clip=union_all([box(x-5,6,x+5,16) for x in [46.5,66.5]])
bodies=get(Path('.'),'bodies')
courts={}
for o in c:
 key=o['Footprint']['uuid']
 if key not in bodies:continue
 path=bodies[key][0]
 if type(path[0])==list:path=path[0]
 body=affinity.translate(affinity.rotate(rect(path),o['Rotation'],origin=(0,0)),o['X']*.0254,o['Y']*.0254)
 if not body.intersects(clip.buffer(1)):continue
 lands=[]
 for p in pads:
  if not p['PrimitiveId'].startswith(o['PrimitiveId']):continue
  if p['Pad'][0]=='POLYGON':lands.append(rect(p['Pad'][1]));continue
  x,y=p['X']*.0254,p['Y']*.0254
  w,h=[v*.0127 for v in p['Pad'][1:3]]
  if int(round(p['Rotation']))%180:w,h=h,w
  lands.append(box(x-w,y-h,x+w,y+h))
 courts[o['Designator']]=union_all([body,*lands]).envelope.buffer(.25,join_style=2)
planes={l:group(l,'Copper').intersection(clip) for l in layers}
mask=union_all([group(l,'mask') for l in ('GTS','GBS')])
pads_geo=union_all([group(l,'Pad') for l in layers])
vias=group('GTL','Via')
other=union_all([LineString([(p[t+'X']*.0254,p[t+'Y']*.0254) for t in ('Start','End')]).buffer(p['LineWidth']*.0127) for p in get(d,'Line') if p['Net']!='GND']+[rect(p['ComplexPolygon']['polygon']) for p in get(d,'Fill') if p['Net']!='GND'])
if __name__=='__main__':
 plan=get(d,'thermal')
 locs=plan['U2']+plan['U6']
 holes=section(z,'GTL','Via')
 silk=[]
 for suffix in ['GTO','GBO']:
  for o in load(suffix,'mask'):
   if not o.polarity_dark or o.bounding_box()[0][1]>16:continue
   try:silk.append(shape2(o))
   except ZeroDivisionError:
    a,b=o.bounding_box()
    silk.append(box(*a,*b))
 ink=union_all(silk)
 results=[]
 for name,g,_ in ep(z,d):
  for x,y in plan[name[:2]]:
   p=Point(x,y)
   assert any((v.x,v.y)==(x,y) and v.aperture.diameter==.50 for v in holes)
   assert min(p.distance(Point(a,b))-.55 for a,b in get(d,"locations"))>=.20
   gap=min(p.distance(Point(o.x,o.y))-.25-o.aperture.diameter/2 for o in holes if (x,y)!=(o.x,o.y))
   margin,ref=min((p.distance(court)-.25,ref) for ref,court in courts.items())
   vals=[p.distance(g),p.distance(g)-.25,p.distance(pads_geo)-.25,p.distance(mask)-.25,
         margin,p.distance(other)-.25,gap,p.distance(ink)-.125]
   assert min(vals)>0 and min(vals[5:7])>=.152 and vals[3]>=.1,(name,x,y,vals)
   results.append([name,x,y,ref,*[round(v,5) for v in vals]])
 with open('perimeter.csv','w') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(['land','x_mm','y_mm','nearest_courtyard','ep_center_gap_mm','ep_copper_gap_mm','pad_gap_mm','mask_gap_mm','courtyard_gap_mm','other_net_gap_mm','via_gap_mm','hole_ink_gap_mm'])
  w.writerows(results)

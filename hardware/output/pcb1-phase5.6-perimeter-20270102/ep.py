from identify import *
d=Path(sys.argv[1] if len(sys.argv)>1 else '.')
z=ZipFile(d/'Gerber_PCB1.zip')
rem={r['via_id'] for r in csv.DictReader(open('removed.csv'))}
def geom(cat):
 return union_all([Polygon(p.to_arc_poly().approximate_arcs(.0005).outline).buffer(0) for o in section(z,'GTL',cat) for p in o.to_primitives()],grid_size=.00001)
pour=geom('Copper')
cu=union_all([pour]+[geom(k) for k in ('Track','Rect','PolygonModel','Via','Pad')],grid_size=.00001)
for ref,g,native in ep(z,d):
 top,=[p for p in cu.geoms if p.covers(g.centroid)]
 print(ref,top.bounds,top.area,'pour overlap mm2',pour.intersection(g).area)
 print('pad boundary covered by pour',g.boundary.intersection(pour).length,'full',g.length)
 print('nearest remaining vias',sorted((round(p.distance(g),5),round(p.x,5),round(p.y,5)) for v in get(d,'Via') if v['Net']=='GND' and v['PrimitiveId'] not in rem and top.covers(p:=Point(v['X']*.0254,v['Y']*.0254)))[:6])
 for v in get(d,'Line'):
  p=LineString([(v[k+'X']*.0254,v[k+'Y']*.0254) for k in ('Start','End')])
  if v['Layer']==1 and v['Net']=='GND' and p.distance(g)<.5:print(p,round(v['LineWidth']*.0254,4))
 print('near GND pad contacts')
 for v in get(d,'Pad'):
  if v['Net']!='GND' or v['Layer']!=1:continue
  p=Point(v['X']*.0254,v['Y']*.0254)
  if p.distance(g)<1 and top.contains(p):print(v['PadNumber'],p,p.distance(pour))
 clip=g.buffer(8).envelope
 for width in (.15,.2,.24,.25,.26,.30):
  thin=top.intersection(clip).buffer(-width/2)
  island=next((o for o in getattr(thin,'geoms',[thin]) if o.covers(g.centroid)),None)
  if island:print('Top path width',width,'region bounds',tuple(round(v,3) for v in island.bounds),'area',round(island.area,3))
 # Check actual holes and annuli, including partial overlap with the comb-shaped U6 land.
 gap=min(Point(o.x,o.y).distance(g)-o.aperture.diameter/2 for o in section(z,'GTL','Via'))
 print('minimum via copper clearance mm',round(gap,6))
 assert gap>0
 safe=top.intersection(clip).buffer(-.125)
 path,=[o for o in getattr(safe,'geoms',[safe]) if o.covers(g.centroid)]
 assert path.area>100 and path.intersection(pour).area>75
 print('Top-only connected pour area in local 8 mm window after 0.125 mm erosion',path.intersection(pour).area)
 # Check individual exits separately in narrow windows to exclude detours.
 corridors={'U2.25':[('pin 18',box(45,11.3,45.55,13.8)),('pin 9',box(47.3,10,50.4,10.7))],
            'U6.15':[('west',box(63.3,11.1,65.6,11.9)),('east',box(67.4,11.1,69.8,11.9))]}
 for label,window in corridors[ref]:
  mask=top.intersection(window).buffer(-.12)
  segment,=[o for o in getattr(mask,'geoms',[mask]) if o.intersects(g.buffer(-.1))]
  print(label,'0.24 mm path contacts pour outside EP',segment.intersection(pour).difference(g).area,segment.bounds)
  assert segment.intersection(pour).difference(g).area > 0
 # GTL sections cut through the exits between the EP and the outer lands.
 sections={'U2.25':[('north',45.25,12.02,True),('east',48.02,10.25,False)],
           'U6.15':[('west',64.15,11.50,False),('east',68.85,11.50,False)]}
 for name,x,y,horiz in sections[ref]:
  line=LineString([(x-2,y),(x+2,y)]) if horiz else LineString([(x,y-2),(x,y+2)])
  cut=top.intersection(line)
  neck,=[s for s in getattr(cut,'geoms',[cut]) if s.distance(Point(x,y))<.0001]
  print('GTL section',ref,name,'at',x,y,'width mm',round(neck.length,6),neck)
 if d==Path('.'):
  # Exclude the drill void when checking local GTL continuity to each barrel.
  pts=get(d,'thermal')[ref[:2]]
  local=top.intersection(g.envelope.buffer(4,join_style=2))
  local=local.difference(union_all([Point(o.x,o.y).buffer(.125) for o in section(z,'GTL','Via') if (o.x,o.y) in map(tuple,pts)]))
  local,=[s for s in getattr(local,'geoms',[local]) if s.covers(g.centroid)]
  for pt in pts:assert local.intersection(Point(pt).buffer(.25)).area>.14,pt
  print(len(pts),'local annuli connected on Top')

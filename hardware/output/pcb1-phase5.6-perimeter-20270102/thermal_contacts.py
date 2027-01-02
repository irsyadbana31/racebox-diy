"""Measure contact on each layer excluding via flashes and drilled holes."""
from grid import *
z=ZipFile('Gerber_PCB1.zip')
plan=json.load(open('thermal.json'));loc=plan['U2']+plan['U6']
def xy(x,y):return round(x,5),round(y,5)
xs={xy(*p):{} for p in loc}
assert len(xs)==len(loc)
tools={}
drills={}
for row in z.read('Drill_PTH_Through_Via.DRL').decode().splitlines():
 if row.startswith('T'):
  if 'C' in row:
   t,s=row.split('C')
   tools[t]=float(s)
  else:dia=tools[row]
 if row.startswith('X'):
  p=xy(*map(float,row[1:].split('Y')))
  assert p not in drills
  drills[p]=dia
print('drills',len(drills),collections.Counter(drills.get(p) for p in xs))
for l in layers:
 flash={xy(o.x,o.y):o.aperture.diameter for o in section(z,l,'Via')}
 print(l,'flashes',len(flash),collections.Counter(flash.get(p) for p in xs),flush=True)
 assert set(flash)==set(drills)
 gs=[Polygon(p.to_arc_poly().approximate_arcs(.0001).outline).buffer(0) for o in section(z,l,'Copper') for p in o.to_primitives()]
 t=STRtree(gs)
 for a,v in xs.items():
  g=Point(a)
  ring=g.buffer(.25,quad_segs=96).difference(g.buffer(.125,quad_segs=96))
  v[l]=round(union_all([gs[i].intersection(ring) for i in t.query(ring)]).area,6)
 print('min GND overlap mm2',min(v[l] for v in xs.values()),'no contact',[a for a,v in xs.items() if not v[l]],flush=True)
 assert all(flash.get(a)==.50 and drills.get(a)==.25 for a in xs)
with open('perimeter-contacts.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['x_mm','y_mm',*[l+'_mm2' for l in layers]])
 for a,v in xs.items():w.writerow([*a,*v.values()])
assert all(min(v.values())>0 for v in xs.values())

"""Centered 100 mil lattice. All lengths in mm. Native PCB objects use mil."""
from pathlib import Path
import math,csv,sys,json,collections,re
from zipfile import ZipFile
from gerbonara import GerberFile
from shapely import union_all, STRtree, prepare
from shapely.geometry import Polygon, Point, LineString, box
from outline import outline
layers=['GTL','G1','G2','GBL']
def get(d,k):return json.loads((d/(k+'.json')).read_text())
def rect(p):
 if p[0]=='R':
  x,y,w,h=[v*.0254 for v in p[1:5]]
  assert p[5:]==[0,0]
  return box(x,y-h,x+w,y)
 assert set(v for v in p if type(v)==str)=={'L'}
 vs=[v*.0254 for v in p if type(v)!=str]
 return Polygon(list(zip(vs[::2],vs[1::2])))
def section(z,l,cat):
 s=z.read(next(n for n in z.namelist() if n.endswith('.'+l))).decode()
 start='G04 '+cat+' Start*'
 if start not in s:return []
 data=s.split(start)[1].split('G04 ')[0]
 return GerberFile.from_string(s.split('G04 Copper Start')[0]+data+'\nM02*').objects
def shape(o):
 assert o.polarity_dark
 return union_all([Polygon(p.to_arc_poly().approximate_arcs(.00002).outline).buffer(0) for p in o.to_primitives()])
def planes(z):
 for l in layers:
  g=union_all([shape(o) for o in section(z,l,'Copper')],grid_size=.000001)
  prepare(g)
  yield g
def plan(base):
 z=ZipFile(base/'Gerber_PCB1.zip')
 board,_=outline(z)
 contract=get(base,'interface-contract')
 obstacles=collections.defaultdict(list)
 regs=get(base,'Region')
 assert len(regs)==26
 for r in regs:
  geo=rect(r['ComplexPolygon']['polygon'])
  kind='antenna' if geo.bounds[1]>62 and geo.bounds[0]<60 else 'GNSS' if r['Layer']==15 else 'mechanical/region'
  obstacles[kind].append(geo)
 for k in contract['keepouts_mm']:obstacles['antenna'].append(box(k['min_x'],k['min_y'],k['max_x'],k['max_y']))
 for group in ('mounting_holes_mm','battery_pegs_mm'):
  k=contract[group]
  for t in k['holes']:obstacles['mechanical/region'].append(Point(t['x_mm'],t['y_mm']).buffer(k.get('boss_keepout_dia_mm',k['drill_dia_mm'])/2,quad_segs=256))
 for c in get(base,'Component'):
  if c['Designator']=='F1':
   x,y=c['X']*.0254,c['Y']*.0254
   obstacles['F1'].append(box(x-3.505,y-2.3,x+3.505,y+2.3))
 # Include the spaces between USB lines and the skew tuning detour.
 obstacles['USB'] += [box(6.5,33.05,15.4,34.95),box(14.5,34.95,15.4,39.82),box(15.4,40.34,45.28,40.72),box(28,40.72,30,41.45),box(44.9,40.72,45.28,46.15),box(43.25,44.88,45.28,46.15)]
 obstacles['GNSS'].append(box(109.3,60.3,115.7,68))
 for o in get(base,'Line'):
  line=LineString([(o[p+'X']*.0254,o[p+'Y']*.0254) for p in ('Start','End')])
  w=o['LineWidth']*.0127
  if o['Net'].startswith('GNSS_RF_'):obstacles['GNSS'].append(line.buffer(1+w))
  if o['Net'] in ('USB_DM','USB_DP'):obstacles['USB'].append(line.buffer(w))
  obstacles['track'].append(line.buffer(w,quad_segs=128))
 for o in get(base,'Fill'):obstacles['solid fill'].append(rect(o['ComplexPolygon']['polygon']))
 for o in get(base,'Via'):obstacles['existing via'].append(Point(o['X']*.0254,o['Y']*.0254).buffer(o['Diameter']*.0127,quad_segs=128))
 # The battery locating holes are footprint-level slots, absent from Region.getAll.
 for fname in ['Drill_NPTH_Through.DRL','Drill_PTH_Through.DRL']:
  tools={}
  for line in z.read(fname).decode().splitlines():
   if line.startswith('T'):
    if 'C' in line:
     t,d=line.split('C')
     tools[t]=float(d)
    else:rad=tools[line]/2
   elif line.startswith('X'):
    coords=[tuple(map(float,p[1:].split('Y'))) for p in line.split('G85')]
    if fname.startswith('Drill_NPTH') or len(coords)>1:
     g=Point(coords[0]) if len(coords)==1 else LineString(coords)
     obstacles['mechanical/region'].append(g.buffer(rad,quad_segs=256))
 for l in layers:
  for cat,k in [('Pad','pad'),('Via','existing via'),('Track','track'),('Rect','solid fill'),('PolygonModel','solid fill')]:
   obstacles[k].extend(shape(o) for o in section(z,l,cat))
 trees={k:STRtree(v) for k,v in obstacles.items()}
 pours=list(planes(z))
 grid=[];accepted=[]
 for j in range(27):
  for i in range(52):
   x=round(1.23+i*2.54,2);y=round(.98+j*2.54,2);p=Point(x,y)
   gaps={k:round(p.distance(t.geometries[t.nearest(p)])-.3,6) for k,t in trees.items()}
   edge=round(p.distance(board.boundary)-.3,6) if board.contains(p) else -1
   blocked=[k for k in ['antenna','GNSS','USB','F1','mechanical/region','pad','solid fill','track','existing via'] if gaps[k]<.20005]
   if edge<.29977:blocked.insert(0,'board edge')
   missing=[l for l,g in zip(layers,pours) if not g.covers(p)]
   if missing:blocked.append('incomplete GND coverage')
   row=dict(i=i,j=j,x_mm=x,y_mm=y,result=blocked[0] if blocked else 'placed',conflicts='|'.join(blocked),no_pour='|'.join(missing),edge_mm=edge,**gaps)
   grid.append(row)
   if not blocked:accepted.append((x,y))
 print('Grid',len(grid),'results',collections.Counter(o['result'] for o in grid))
 print('Minimum edge clearances',[(k,min(o[k] for o in grid if o['result']=='placed')) for k in ['edge_mm',*trees]])
 return grid,accepted
if __name__=='__main__':
 grid,accepted=plan(Path(sys.argv[1] if len(sys.argv)>1 else '../pcb1-phase5.6-audit-20270102'))
 with open('grid.csv','w') as f:
  w=csv.DictWriter(f,grid[0],lineterminator='\n');w.writeheader();w.writerows(grid)
 json.dump(accepted,open('locations.json','w'))

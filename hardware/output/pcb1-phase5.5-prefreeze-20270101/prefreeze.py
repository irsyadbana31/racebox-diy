"""Measure post-reopen changes against the archived Phase 5.5 baseline. Run from this directory."""
from pathlib import Path
import math, json, zipfile, csv, collections
from gerbonara import GerberFile
from shapely.geometry import Polygon, box, LineString
from shapely import union_all
prev=Path('../pcb1-phase5.5-tuned-20261231')
read=lambda k,base=Path('.'):json.loads((base/(k+'.json')).read_text())
def keyed(k,field='PrimitiveId'):
 return [{x[field]:x for x in read(k,b)} for b in (prev,Path('.'))]
old,cur=keyed('Component','Designator')
assert {k for k in cur if cur[k]!=old[k]}=={'R24'} and old.keys()==cur.keys()
r=cur['R24']
for k in ('Footprint','Pads','X','Y','Layer','Rotation','UniqueId'):
 assert r[k]==old['R24'][k],k
s=read('R24-schematic')
assert s['Component']['uuid']==r['Component']['uuid']['uuid']
assert s['Footprint']['uuid']==r['Footprint']['uuid']
for k in ('Manufacturer','ManufacturerId','SupplierId','Supplier','Name','UniqueId','Designator'):
 assert s[k]==r[k],k
for k in set(s['OtherProperty'])&set(r['OtherProperty']):
 assert s['OtherProperty'][k]==r['OtherProperty'][k],k
assert r['ManufacturerId']==r['Component']['uuid']['name']=='0402WGF2202TCE' and r['SupplierId']=='C25768'
assert r['OtherProperty']['Value']=='22kΩ' and r['OtherProperty']['Tolerance']=='±1%'
print('R24 common attributes, library device, footprint, pads and placement verified')
for k in ('Via','Fill'):
 a,b=keyed(k)
 assert a==b
 print(k,len(a),'unchanged')
a,b=keyed('Line')
assert a.keys()==b.keys()
usb=('USB_DP','USB_DM')
lens=collections.Counter()
changed=[]
for k,x in b.items():
 if x['Net'] in usb:
  lens[x['Net']]+=math.hypot(x['StartX']-x['EndX'],x['StartY']-x['EndY'])*.0254
 if x==a[k]:continue
 assert x['Net'] in usb and a[k]==dict(x,LineWidth=a[k]['LineWidth'])
 assert abs(a[k]['LineWidth']*.0254-.178)<.00001 and abs(x['LineWidth']*.0254-.16)<.00001
 changed.append(x)
assert len(changed)==24
print('Centerline lengths mm',lens,'skew mm',abs(lens[usb[0]]-lens[usb[1]]))
assert abs(lens[usb[0]]-lens[usb[1]])<.05
print('All',len(a),'centerlines retained. Width-only changes',len(changed))
rule=read('rules')['result']['config']['Physics']['Differential Pair']['USB_90R']['form']
for key,mm in [('strokeWidthTables',.16),('diffPairSpacingTables',.22)]:
 assert all(abs(q['defaultValue']-mm)<.000001 for q in rule[key]['data'].values())
assert {x['name'] for x in read('netrules')['result'] if x.get('Differential Pair')=='USB_90R'}==set(usb)
assert len(read('Poured'))==4 and all(x[0]==x[3] and x[4]>0 for x in read('Poured'))
print('USB_90R rule assigned to both nets. All 4 pours linked.')
def geom(g):
 return Polygon(g.to_arc_poly().approximate_arcs(.001).outline).buffer(0)
def ger(z,k):
 return GerberFile.from_string(z.read('Gerber_'+k).decode()).objects
def copper(objs):
 shapes=[]
 for o in objs:
  for g in o.to_primitives():
   assert g.polarity_dark
   shapes.append(geom(g))
 return union_all(shapes,grid_size=.00001)
z=zipfile.ZipFile('Gerber_PCB1.zip')
base=zipfile.ZipFile(prev/'Gerber_PCB1.zip')
for j,k in [(1,'TopLayer.GTL'),(2,'BottomLayer.GBL'),(15,'InnerLayer1.G1'),(16,'InnerLayer2.G2')]:
 objs=ger(z,k)
 p=copper(objs)
 q=copper(ger(base,k))
 d=p.symmetric_difference(q)
 print(k,'changed mm2',round(d.area,7),'bounds',d.bounds,'R24 ±3 mm',d.intersection(box(31.5,6.5,37.5,12.5)).area,'keepout mm2',p.intersection(box(10,62.2,44.9,68)).area,flush=True)
 assert d.intersection(box(31.5,6.5,37.5,12.5)).area<1e-8
 assert p.intersection(box(10,62.2,44.9,68)).area<1e-8
 if j>2:
  assert d.area<1e-8
  continue
 traces=[]
 paths={}
 for t in changed:
  if t['Layer']!=j:continue
  l=LineString([(t['StartX']*.0254,t['StartY']*.0254),(t['EndX']*.0254,t['EndY']*.0254)])
  matches=[o for o in objs if hasattr(o,'x1') and getattr(o.aperture,'diameter',None)==.16 and LineString([(o.x1,o.y1),(o.x2,o.y2)]).hausdorff_distance(l)<.00002]
  assert len(matches)==1,t
  o=matches[0]
  traces.append(l)
  if l.length>10:paths.setdefault(t['Net'],[]).append(LineString([(o.x1,o.y1),(o.x2,o.y2)]))
 print('Gerber 0.160 mm segments',len(traces),'outside local 0.5 mm USB corridor delta mm2',d.difference(union_all(traces).buffer(.5)).area,flush=True)
 if j==2:
  for x in paths['USB_DP']:
   pitch=x.distance(paths['USB_DM'][0])
   print('long parallel section length mm',x.length,'Gerber pitch mm',pitch,'edge gap mm',pitch-.16)
   assert abs(pitch-.38)<.0001

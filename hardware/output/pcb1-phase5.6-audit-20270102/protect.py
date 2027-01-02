from pathlib import Path
import collections,csv,json,zipfile,re,sys,math,hashlib
base=Path(sys.argv[1] if len(sys.argv)>1 else '../pcb1-phase5.6-20270102')
def resolved(raw):
    # Compare every exposure with its actual aperture. EasyEDA inserts
    # unused definitions and renumbers the selected aperture codes.
    raw = re.sub(rb'EasyEDA Pro v[.0-9]+, [-0-9: ]+',b'EasyEDA',raw)
    defs = dict(re.findall(rb'^%ADD(\d+)(.*)$',raw,re.M))
    if not defs:
        return raw
    raw = re.sub(rb'^%ADD.*?\n',b'',raw,flags=re.M)
    return re.sub(rb'^(?:G54)?D([1-9]\d+)\*',lambda m: defs[m[1]],raw,flags=re.M)
def artwork(d):
    with zipfile.ZipFile(d/'Gerber_PCB1.zip') as z:
        return {k:resolved(z.read(k)) for k in z.namelist()}
a,b=artwork(base),artwork(Path('.'))
print('Files with different normalized content',[n for n in a if a[n]!=b[n]])
assert a['Gerber_BoardOutlineLayer.GKO']==b['Gerber_BoardOutlineLayer.GKO']
def get(k,d=Path('.')):return json.load(open(d/(k+'.json')))
for k in ('Via','Region','Pour','Polyline','pair','rules','netrules'):assert get(k)==get(k,base),k
def pad_data(d):
 return sorted(json.dumps({k:v for k,v in p.items() if k!='PrimitiveId'},sort_keys=True) for p in get('Pad',d))
assert pad_data(base)==pad_data(Path('.'))
for net in ('USB_DM','USB_DP','GNSS_RF_ANT','GNSS_RF_AC','GNSS_RF_IN'):
 groups=[[o for o in get('Line',d) if o['Net']==net] for d in (base,Path('.'))]
 assert groups[0]==groups[1]
 print(net,len(groups[0]),'unchanged')
def comps(d):return {o['Designator']:o for o in get('Component',d)}
p,q=comps(base),comps(Path('.'))
assert {k for k in q if p[k]!=q[k]}=={'R9','R10'}
for ref in ('R9','R10'):
 assert all(p[ref][k]==q[ref][k] for k in ('UniqueId','Pads','Footprint','Rotation','X','Y','Layer'))
assert [f['PrimitiveId'] for f in get('Fill') if f not in get('Fill',base)]==['97005e12ab73b491']
print('All pads and vias match. Only R9/R10 device bindings and one 5V_LCD fill changed among components and fills.')
for k in ('15daea8764d580e0','63808fcb72fca2fc'):
 for r in get(k):
  if r['Designator'] in ('R9','R10','R46'):
   assert r['Component']['uuid']==q[r['Designator']]['Component']['uuid']['uuid']==q['R46']['Component']['uuid']['uuid']
   assert r['ManufacturerId']=='0402WGF2201TCE' and r['SupplierId']=='C25879'
   print('Matching schematic and PCB Device',r['Designator'],r['Component']['name'])
vias=get('Via');gnd=[v for v in vias if v['Net']=='GND']
with open('nearest-return.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(('net','via','x_mm','y_mm','nearest_gnd_via','distance_mm'))
 for v in vias:
  if v in gnd:continue
  dist=lambda t:math.hypot(v['X']-t['X'],v['Y']-t['Y'])*.0254
  t=min(gnd,key=dist)
  w.writerow([v['Net'],v['PrimitiveId'],round(v['X']*.0254,5),round(v['Y']*.0254,5),t['PrimitiveId'],round(dist(t),5)])
from gerbonara import GerberFile
from shapely import Polygon,union_all
def exposures(d,l):
 z=zipfile.ZipFile(d/'Gerber_PCB1.zip')
 objs=GerberFile.from_string(z.read(next(t for t in z.namelist() if t.endswith(l))).decode()).objects
 return union_all([Polygon(g.to_arc_poly().approximate_arcs(.0001).outline).buffer(0) for o in objs for g in o.to_primitives()])
for l in ('GTS','GTP'):
 diff=exposures(base,l).symmetric_difference(exposures(Path('.'),l)).area
 print('Mask/paste XOR area',l,diff)
 assert diff<1e-8

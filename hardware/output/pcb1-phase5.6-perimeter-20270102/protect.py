from pathlib import Path
import collections,csv,json,zipfile,re,sys,math,hashlib
base=Path(sys.argv[1] if len(sys.argv)>1 else '../pcb1-phase5.6-hasl-20270102')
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
delta=[k for k in a if b[k]!=a[k]]
print('Changed normalized export members',delta)
assert not any(k.endswith(('.GKO','.GTP','.GBP','.GTO','.GBO','.GTS','.GBS')) or 'NPTH' in k for k in delta)
def get(k,d=Path('.')):return json.load(open(d/(k+'.json')))
for k in 'Component Pad Line Region Pour Polyline Attribute String rules netrules pair'.split():
 assert get(k)==get(k,base),k
 print('Unchanged',k)
def vias(d):return {o['PrimitiveId']:o for o in get('Via',d)}
v0=vias(base)
v1=vias(Path('.'))
plan=get("thermal")
coords=set(map(tuple,plan["U2"]+plan["U6"]))
assert len(coords)==13 and len(v1)==len(get("Via"))==914
assert all(v1[k]==v for k,v in v0.items())
add=[v1[k] for k in set(v1)-set(v0)]
assert all(v["Net"]=="GND" and v["ViaType"]==0 for v in add)
assert {(round(v["X"]*.0254,4),round(v["Y"]*.0254,4)) for v in add}==coords
assert [f for f in get("Fill") if f["Net"]!="GND"]==get("Fill",base)
assert len(get("Fill"))==34
print("Original vias",len(v0),"added",len(add),"total GND",sum(o["Net"]=="GND" for o in v1.values()))
assert all(p['copperLinkStatus']=='present' and p['fillRecordCount']>0 for p in get('pour-links')['pours'])
assert len(get('pour-links')['pours'])==4 and get('refill')['rebuiltCount']==4
assert get('drc')['passed'] and get('drc')['total_violations']==0 and get('ratlines')['result']['total']==0
# Compare actual aperture-resolved drawing primitives. D codes may change.
from grid import section, layers
with zipfile.ZipFile(base/'Gerber_PCB1.zip') as old, zipfile.ZipFile('Gerber_PCB1.zip') as new_zip:
 for layer in layers:
  for kind in ('Track','Pad','Rect','PolygonModel','Via'):
   def drawings(z):
    return collections.Counter(repr(g) for o in section(z,layer,kind) for g in o.to_primitives())
   before,after=drawings(old),drawings(new_zip)
   assert not before-after,(layer,kind)
   assert sum((after-before).values())==(13 if kind=='Via' else 3 if kind=='PolygonModel' and layer=='GTL' else 0),(layer,kind)
  print(layer,'artwork unchanged for original tracks, pads, fills and vias')
def drills(d):
 with zipfile.ZipFile(d/'Gerber_PCB1.zip') as z:
  tools,holes={},{}
  for row in z.read('Drill_PTH_Through_Via.DRL').decode().splitlines():
   if row.startswith('T'):
    if 'C' in row:
     t,s=row.split('C')
     tools[t]=float(s)
    else:dia=tools[row]
   if row.startswith('X'):
    xy=tuple(map(float,row[1:].split('Y')))
    assert xy not in holes
    holes[xy]=dia
  return holes
old,now=drills(base),drills(Path('.'))
assert len(old)==901 and len(now)==914
assert now=={**old,**{pt:.25 for pt in coords}}
print("Drills match plan exactly")

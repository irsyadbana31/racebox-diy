"""Generate review BOM and placement files from native exports."""
import csv,json,sys
from pathlib import Path
base=Path(sys.argv[1] if len(sys.argv)>1 else '../pcb1-phase5.6-stitch-20270102')
def rows(p):
 with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(path,a):
 with open(path,'w',newline='') as f:
  w=csv.DictWriter(f,a[0].keys(),lineterminator='\n');w.writeheader();w.writerows(a)
def expand(p):
 d={}
 for r in rows(p):
  keys=r['reference'].split(', ')
  assert len(keys)==int(r['quantity'])
  for k in keys:
   assert k not in d
   d[k]={t:v for t,v in r.items() if t not in ('quantity','reference')}
 return d
parts=expand('bom-native.csv')
assert parts==expand('schematic-bom.csv')==expand(base/'bom-native.csv')
assert parts['R9']==parts['R10']==parts['R46']
spec=json.load(open('interface-contract.json'))
dnp=set(spec['board']['dnp_refs'])
cpl=rows('cpl-native.csv')
assert len(cpl)==157
for r in cpl:
 ref=r['Designator']
 if ref in ['R9','R10','R46']:assert r['Device']=='0402WGF2201TCE' and r['Value']==r['Comment']=='2.2kΩ'
 if ref in parts and parts[ref]['lcsc']:assert r['Footprint']==parts[ref]['footprint']
full=rows(base/'design-bom.csv')
for r in full:
 ref=r['Designator']
 if ref in parts and parts[ref]['lcsc']:
  r.update(parts[ref])
 else:assert ref in dnp
assert {r['Designator'] for r in cpl}=={r['Designator'] for r in full}
for name in ['design-bom.csv','bom.csv']:write(name,full)
jlc=[dict(Designator=r['reference'],**{k:v for k,v in r.items() if k!='reference'}) for r in rows('bom-native.csv') if r['lcsc']]
smt=[r for r in jlc if not dnp.intersection(r['Designator'].split(', '))]
write('bom_jlc.csv',jlc);write('bom_jlc_smt_only.csv',smt)
write('smt-cpl.csv',[r for r in cpl if r['Designator'] not in dnp])
Path('cpl.csv').write_bytes(Path('cpl-native.csv').read_bytes())
assert len(smt)==len(set(r['lcsc'] for r in smt))==57 and len(rows('smt-cpl.csv'))==146
assert {k for r in smt for k in r['Designator'].split(', ')}=={r['Designator'] for r in rows('smt-cpl.csv')}
print('Native BOM pin references',len(parts),'SMT placements',len(rows('smt-cpl.csv')),'unique fitted parts',len(smt))

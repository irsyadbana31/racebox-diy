"""Reconcile saved PCB components with exported placements and catalog rows."""
import csv,json,sys
from pathlib import Path
from decimal import Decimal
o=Path(sys.argv[1])
def read(p):
 with p.open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def write(name,rows):
 with (o/name).open("w",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
parts={r['Designator']:r for r in json.loads((o/'Component.json').read_text())}
cpl=read(o/'cpl.csv')
assert {r['Designator'] for r in cpl}==set(parts)
dnp=set(json.loads(Path(__file__).resolve().parents[1].joinpath('interface-contract.json').read_text())['board']['dnp_refs'])
stock=read(o/'stock.csv')
old={r['lcsc']:r['value'] for r in read(o.parent/'pcb1-phase5.4-canvas-20261231'/'bom_jlc.csv')}
def row(refs):
 p=parts[refs[0]]
 assert len({(parts[k]['SupplierId'],parts[k]['ManufacturerId'],parts[k]['Footprint']['name']) for k in refs})==1
 return dict(Designator=', '.join(refs),value=old.get(p['SupplierId'],p['OtherProperty'].get('Value') or p['ManufacturerId'] or p['Footprint']['name']),footprint=p['Footprint']['name'],lcsc=p['SupplierId'],quantity=len(refs),manufacturer=p['Manufacturer'],mpn=p['ManufacturerId'])
smt=[];prices=[];total=Decimal(0);pilot=Decimal(0)
for s in stock:
 refs=sorted(k for k,p in parts.items() if k not in dnp and p['SupplierId']==s['lcsc'])
 r=row(refs)
 assert r['quantity']==int(s['quantity']) and r['mpn']==s['catalog_mpn'],(r,s)
 smt.append(r)
 prices.append(dict(LCSC=s['lcsc'],MPN=r['mpn'],tier=s['tier'],per_board=r['quantity'],USD_each=s['USD_each'],source=s['url']))
 total+=Decimal(s['USD_each'])*r['quantity']
 pilot+=Decimal(s['USD_each'])*int(s['required'])
assert sum(r['quantity'] for r in smt)==len(parts)-len(dnp)
write('prices.csv',prices);write('bom_jlc_smt_only.csv',smt)
write('bom_jlc.csv',smt+[row(['RT1'])])
write('design-bom.csv',[dict(row([k]),assembly='optical mark' if k.startswith('FID') else 'manual' if k=='RT1' else 'DNP / owner fit' if k in dnp else 'Top SMT')for k in sorted(parts)])
write('smt-cpl.csv',[dict(r,MPN=parts[r['Designator']]['ManufacturerId']) for r in cpl if r['Designator'] not in dnp])
print('USD estimate per board, five boards, pilot with catalog floor and loss',total,total*5,pilot)

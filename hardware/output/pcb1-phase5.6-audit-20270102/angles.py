import json,csv,math,itertools,sys,collections as C
from pathlib import Path
from cmath import phase
path=Path(sys.argv[1])
def read(k):return json.load(open(path/(k+'.json')))
def xy(o,p=''):return complex(o[p+'X'],o[p+'Y'])*.0254
def angle(z):return math.degrees(phase(z))
def err(z):return abs((angle(z)+22.5)%45-22.5)
def fmt(x):return round(x,5)
cs={c['Designator']:c for c in read('Component')}
refs={c['PrimitiveId']:r for r,c in cs.items()}
pads=[(xy(p),p['Layer'],refs.get(p['PrimitiveId'][:16],'?')+'.'+p['PadNumber'],p['Net']) for p in read('Pad')]
vias=[(xy(v),12,'via',v['Net']) for v in read('Via')]
def anchor(x,l,tol=.06):
 return next((r for z,j,r,n in pads+vias if j in (l,12) and abs(x-z)<tol),'')
def protect(x,n):
 if n in ('USB_DP','USB_DM') or 'GNSS_RF' in n:return 'RF/USB'
 if abs(x-xy(cs['U6']))<2.2 or any(abs(z-x)<1.5 for z,j,r,q in pads if r.startswith('F1.')):return 'F1/U6'
 return ''
def audit(lines,prefix,scale=200):
 adj=C.defaultdict(list);counts=C.Counter();rows=[];seg=[];candidates=[]
 for i,h in enumerate(lines):
  l,n=h['Layer'],h['Net']
  if l not in (1,2,15,16):continue
  x,y=xy(h,'Start'),xy(h,'End');z=y-x
  if not z:counts['zero']+=1;continue
  counts['segments']+=1
  if err(z)>=.5:counts['off']+=1
  if err(z)>1e-7:counts['off_exact']+=1
  seg.append([n,l,h['PrimitiveId'],fmt(x.real),fmt(x.imag),fmt(y.real),fmt(y.imag),fmt(abs(z)),fmt(angle(z)),fmt(err(z)),int(err(z)>=.5),protect(x,n) or protect(y,n)])
  for a,b,key in [(x,y,'start'),(y,x,'end')]:adj[(n,l,round(a.real*scale),round(a.imag*scale))].append((i,a,b,key))
 for (n,l,_,_),s in adj.items():
  for (i,x,y,k),(j,u,v,m) in itertools.combinations(s,2):
   a,b=y-x,v-u;deg=abs(angle(a/b))
   if abs(deg-90)>5:continue
   p=anchor(x,l);q=anchor(y,l,.12);r=anchor(v,l,.12)
   widths=[lines[t]['LineWidth']*.0254 for t in (i,j)]
   padstub=any(h and h!='via' and abs(z)<.5 for h,z in [(q,a),(r,b)])
   prot=protect(x,n)
   cls='junction' if len(s)>2 else prot or ('anchor' if p else 'stub' if padstub or min(abs(a),abs(b))<.16 else 'other')
   counts[cls]+=1
   if len(s)==2:
    counts['total']+=1;counts['exact90']+=abs(deg-90)<1e-7
    candidates.append((cls,i,j,x,y,u,v,k,m,n,l,p,q,r))
   rows.append([n,l,fmt(x.real),fmt(x.imag),len(s),cls,fmt(deg),p,q,r,int(padstub),fmt(abs(a)),fmt(abs(b)),*map(fmt,widths),fmt(angle(a)),fmt(angle(b)),lines[i]['PrimitiveId'],lines[j]['PrimitiveId']])
 print(prefix,dict(counts))
 if prefix:
  for t,h,d in [('bends','net layer x_mm y_mm degree category angle_deg anchor endA endB pad_entry_lt_0.5 lengthA lengthB widthA widthB angleA angleB idA idB',rows),('segments','net layer id x1 y1 x2 y2 length angle_deg error_deg off_grid protected',seg)]:
   with open(prefix+'-'+t+'.csv','w') as f:w=csv.writer(f);w.writerow(h.split());w.writerows(sorted(d))
 return candidates
lines=read('Line')
if __name__=='__main__':audit(lines,sys.argv[2]);audit(lines,'',10000)

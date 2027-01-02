from read import *
D={l:list(geoms(l)) for l in layers}
def dist(o,a):return max(0,o[4].distance(a)-o[5])
def proj(o):
 g=o[6].intersection(box(43.5,62.885,133,70))
 if g.is_empty:return None
 return g.bounds[0]-43.5
def f(n):return '-' if n==None else f'{n:.6f}'
if __name__=='__main__':
 for l,oo in D.items():
  print(l,collections.Counter(o[0] for o in oo))
  for c in ('Copper','Track','Pad','Via','PolygonModel'):
   O=[o for o in oo if o[0]==c]
   if not O:continue
   p=union_all([o[-1].intersection(clip) for o in O])
   print(c,'A,K',f(min(dist(o,A) for o in O)),f(min(dist(o,K) for o in O)),*[str(q) for q in nearest_points(A,p)],'areas K,A,Z',*[round(p.intersection(a).area,6) for a in (K,A,Z)],'L,R',*[f(p.intersection(a).distance(A)) for a in (box(43.5,62.885,100,70),box(0,62.885,25.5,70))])
   if c=='Copper':continue
   for o in sorted(O,key=lambda o:dist(o,A)):
    if dist(o,Z)>0 and dist(o,A)>1.7:continue
    print(' ',o[1],o[2],f(dist(o,A)),f(dist(o,K)),f(proj(o)),str(o[4]),o[5])

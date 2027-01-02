from info import *
import sys
out=sys.argv[1]
fields=['layer','feature','feed_minusX_mm','open_plusX_mm','tip_plusY_mm','base_minusY_mm','min_any_direction_mm','nearest_net_or_pad','antenna_area_mm2','open_strip_area_mm2']
rays=[box(0,62.885,25.5,68.885),box(43.5,62.885,132,68.885),box(25.5,68.885,43.5,80),box(25.5,0,43.5,62.885)]
window=box(0,0,132,70).intersection(union_all(rays+[A,K,box(43.5,62.5,58.5,68.885)]))
with open(out,'w') as stream:
 w=csv.writer(stream);w.writerow(fields)
 for l,oo in D.items():
  for cat in ['all','Copper','Track','Pad','Via','fill']:
   subset=[o for o in oo if cat=='all' or cat==o[0] or cat=='fill' and o[0] in ('Rect','PolygonModel')]
   if not subset:continue
   g=union_all([o[-1].intersection(box(0,0,132,70)).intersection(window) for o in subset if o[-1].intersects(window)])
   def gap(b):
    h=b.intersection(g)
    return '-' if h.is_empty else f(h.distance(A))
   nearest=min(subset,key=lambda o:dist(o,A))
   row=[l,cat,*map(gap,rays),f(dist(nearest,A)),nearest[2] or nearest[1],f(g.intersection(A).area),f(g.intersection(Z).area)]
   w.writerow(row)
   if cat=='all':
    print(row,flush=True)
    if 'after' in out:
     assert all(float(v)>=15 for v in row[2:4]) and g.intersection(box(10.5,62.885,58.5,68.885)).is_empty
     assert g.disjoint(K)
     assert g.disjoint(box(43.5,62.5,58.5,68.885))

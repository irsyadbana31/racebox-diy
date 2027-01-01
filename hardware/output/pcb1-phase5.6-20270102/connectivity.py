"""Measure physical connectivity of dark Gerber copper through plated pads and vias."""
exec(open('measure.py').read().split('for base in')[0])
z=ZipFile('Gerber_PCB1.zip')
parent={}
def root(x):
 parent.setdefault(x,x)
 while x!=parent[x]:
  parent[x]=parent[parent[x]]
  x=parent[x]
 return x
trees={}; counts={}
for i,f in zip((1,15,16,2),('TopLayer.GTL','InnerLayer1.G1','InnerLayer2.G2','BottomLayer.GBL')):
 geom=copper(z,f)
 polys=list(getattr(geom,'geoms',[geom]))
 trees[i]=STRtree(polys)
 print(f,len(polys),flush=True)
refs={c['PrimitiveId']:c['Designator'] for c in get('Component')}
pads=[]
for kind in ('Via','Pad'):
 for p in get(kind):
  net=p['Net']
  if not net or (kind=='Pad' and p['Hole'] and not p['Metallization']):continue
  x,y=p['X']*.0254,p['Y']*.0254
  xy=Point(x,y)
  label=refs.get(p['PrimitiveId'][:16],'')+'.'+p.get('PadNumber','via') if kind=='Pad' else p['PrimitiveId']
  nodes=[]
  for l,t in trees.items():
   if p.get('Layer',12) not in [12,l]:continue
   hit=t.query(xy,predicate='intersects')
   if not len(hit):print('missing',net,label,x,y,l)
   for n in hit:nodes.append((l,int(n)))
  assert nodes,(net,label)
  for node in nodes[1:]:parent[root(node)]=root(nodes[0])
  pads.append((net,label,nodes[0],kind))
nets=collections.defaultdict(set);regions=collections.defaultdict(set)
for n,lab,node,kind in pads:
 nets[n].add(root(node));regions[root(node)].add(n)
print('Mapped',collections.Counter(k for n,lab,node,k in pads),'nets',len(nets))
shorts={str(g):sorted(n) for g,n in regions.items() if len(n)>1}
splits={n:sorted(g) for n,g in nets.items() if len(g)>1}
print('shared copper',shorts,'split nets',splits)
for n in splits:
 print(n,collections.Counter(root(node) for net,lab,node,k in pads if net==n))
assert len(nets)==93 and not shorts and not splits
print('completed')

import pathlib,json,math,heapq
P=pathlib.Path(__file__).resolve().parent; d=json.loads((P/'usb_sections.json').read_text());pins=json.loads((P/'gerber_geometry/pins.json').read_text())
out={}
for net,port,ends in [('USB_DP','U1_14',['J1_A6','J1_B6']),('USB_DM','U1_13',['J1_A7','J1_B7'])]:
 G={}
 def put(a,b,w):G.setdefault(a,[]).append((b,w));G.setdefault(b,[]).append((a,w))
 for r in d['route'][net]['strokes']:
  a=(r['layer'],*map(lambda z:round(z,5),r['start_mm']));b=(r['layer'],*map(lambda z:round(z,5),r['end_mm']));put(a,b,math.dist(a[1:],b[1:]))
 # Vertical length deliberately excluded to match measured planar length.
 for k in list(G):
  if k[0]==1 and (2,*k[1:]) in G:put(k,(2,*k[1:]),0)
 def locate(name):
  p=next(r for r in pins if r['PIN_NAME']==name);xyz=(1 if p['LAYER']=='T' else 2,p['PIN_X']*.0254,p['PIN_Y']*.0254);nearest=min((x for x in G if x[0]==xyz[0]),key=lambda x:math.dist(x[1:],xyz[1:]));err=math.dist(nearest[1:],xyz[1:]);assert err<0.02,(name,err);return nearest
 src=locate(port);dist={src:0};q=[(0,src)]
 while q:
  m,u=heapq.heappop(q)
  if m!=dist[u]:continue
  for z,w in G[u]:
   if m+w<dist.get(z,1e9):dist[z]=m+w;heapq.heappush(q,(m+w,z))
 out[net]={pin:dist[locate(pin)] for pin in ends}
out['A_skew_mm']=out['USB_DP']['J1_A6']-out['USB_DM']['J1_A7'];out['B_skew_mm']=out['USB_DP']['J1_B6']-out['USB_DM']['J1_B7']
out['scope']='CAD centerline shortest path from FPT connector pins to MCU, excludes equal via barrel lengths, package delay and pad/connector geometry. Actual differential skew is not total stroke sum.'
(P/'usb_route_paths.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))

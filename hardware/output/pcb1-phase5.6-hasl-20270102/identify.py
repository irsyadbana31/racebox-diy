from grid import *
def ep(z,d):
 pads=section(z,'GTL','Pad')
 for c in get(d,'Component'):
  ref=c['Designator']
  if ref not in ('U2','U6'):continue
  pin={'U2':'25','U6':'15'}[ref]
  p,=[o for o in get(d,'Pad') if o['PrimitiveId'].startswith(c['PrimitiveId']) and o['PadNumber']==pin]
  assert p['Net']=='GND' and p['Layer']==1
  xy=Point(p['X']*.0254,p['Y']*.0254)
  g,=[shape(o) for o in pads if (abs(o.x-xy.x)<.005 and abs(o.y-xy.y)<.005)]
  if ref=='U6':native=rect(p['Pad'][1])
  else:
   x,y=xy.coords[0];r=p['Pad'][1]*.0127
   native=box(x-r,y-r,x+r,y+r)
  assert native.hausdorff_distance(g)<.005
  yield ref+'.'+pin,g,native
if __name__=='__main__':
 d=Path(sys.argv[1] if len(sys.argv)>1 else '../pcb1-phase5.6-stitch-20270102')
 z=ZipFile(d/'Gerber_PCB1.zip')
 vias=get(d,'Via')
 grid=set(map(tuple,get(Path('.'),'locations')))
 rows=[]
 for ref,g,native in ep(z,d):
  print(ref,g.bounds)
  for o in section(z,'GTL','Via'):
   drill=Point(o.x,o.y)
   if g.distance(drill)>o.aperture.diameter/2:continue
   v,=[v for v in vias if math.hypot(v['X']*.0254-o.x,v['Y']*.0254-o.y)<.001]
   assert native.contains(drill) and g.contains(drill) and v['Net']=='GND' and (o.x,o.y) not in grid
   rows.append([ref,o.x,o.y,v['PrimitiveId'],v['Net']])
   print(rows[-1])
 assert collections.Counter(r[0] for r in rows)=={'U2.25':13,'U6.15':3}
 with open('removed.csv','w') as stream:
  w=csv.writer(stream,lineterminator='\n');w.writerow(['pad','x_mm','y_mm','via_id','net']);w.writerows(rows)

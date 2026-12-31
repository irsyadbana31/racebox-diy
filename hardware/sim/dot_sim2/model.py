"""New Gerber-derived openEMS models; no old Touchstone reused.
All distances mm, permittivity/loss and component models explicitly assumed.
"""
import argparse,json,pathlib,time,math,os,sys
import numpy as np
from scipy.ndimage import label,binary_dilation
from shapely import from_wkb,contains_xy
from shapely.geometry import Point,box
from shapely.affinity import translate
from shapely.ops import unary_union
from geometry import polygons
HERE=pathlib.Path(__file__).resolve().parent; G=HERE/'gerber_geometry'; OUT=HERE/'runs'; OUT.mkdir(exist_ok=True)
L={x:from_wkb((G/(x+'.wkb')).read_bytes()) for x in ['top','g1','g2','bottom','topmask','bottommask']}
V=np.array(json.loads((G/'vias.json').read_text()))
RFV=np.array([(109.95,62.39),(114.965,62.39),(106.521,55.141),(115.694,49.072),(112,59.6),(115.5,59.8),(118.2,62.4),(119.4,59.1),(116.2,54),(119.4,56.5),(118,51.7),(113.6,50.7),(114.5,47)])
RF_SEEDS={'ant':[(112.5,65.2),(112.5,61.5),(110.745,61.4),(114.48,61.4)],'ac':[(115.32,61.4),(117.2,60.033)],'in':[(117.2,59.167),(111.6,48.4)],'bias':[(109.655,61.4),(108.02,61.4)],'gnd':[(109.95,65.2),(115.05,65.2),(112.9,61.5),(107.18,61.4),(118.063,61),(118.063,58.2),(111.6,47.3),(111.6,49.5)]+RFV.tolist()}
LE=[('D7','x',(6.08,15.86),(6.32,16.14),{'C':.1e-12}),('L4','x',(3.53,15.63),(3.87,16.17),{'L':27e-9,'C':1/((2*np.pi*1.7e9)**2*27e-9),'R':3000}),('C21','x',(.91,15.63),(1.29,16.17),{'C':100e-9}),('C15','x',(8.21,15.63),(8.59,16.17),{'C':100e-12}),('R43','x',(10.96,15.23),(11.30,15.77),{'R':300}),('R41','y',(10.43,13.93),(10.97,14.27),{'R':18}),('R42','x',(10.96,12.43),(11.30,12.97),{'R':300})]
# Preserve both G2 ground polygons, not any unrelated signal islands.
def seeded(g,seeds):
 selected=[p for p in polygons(g) if any(p.buffer(.006).covers(Point(*s)) for s in seeds)]
 return unary_union(selected)
def local(g,x0,y0):return translate(g,-x0,-y0)
def geom(kind):
 if kind=='rf':
  x0,y0,W,H=106.5,45.5,14.5,22.5; clip=box(x0,y0,x0+W,y0+H); raw={k:v.intersection(clip) for k,v in L.items()}
  labels={'top':{k:local(seeded(raw['top'],s),x0,y0) for k,s in RF_SEEDS.items()}}
  labels['g1']={'gnd':local(seeded(raw['g1'],RFV.tolist()+[(111.6,48.4)]),x0,y0)}
  labels['g2']={'gnd':local(seeded(raw['g2'],[(112.5,65.5),(111.6,48.4)]),x0,y0)}
  labels['bottom']={'gnd':local(seeded(raw['bottom'],RFV.tolist()+[(112.5,65.5),(111.6,48.4)]),x0,y0)}
  vias=[]
  for xy in RFV:
   d=np.linalg.norm(V[:,:2]-xy,axis=1); i=np.argmin(d); assert d[i]<.009,(xy,d[i]); vias.append((V[i,0]-x0,V[i,1]-y0,.61,V[i,2]))
 elif kind=='usb':
  x0,y0,W,H=16.5,38,27.5,5; clip=box(x0,y0,x0+W,y0+H); raw={k:v.intersection(clip) for k,v in L.items()}
  labels={'bottom':{k:local(seeded(raw['bottom'],s),x0,y0) for k,s in {'dp':[(18,40.72),(42,40.72)],'dm':[(18,40.34),(42,40.34)],'gnd':[(21.5,38.8),(41.5,38.8),(16.708,41.888),(32.9,41.28),(40.4,42.3)]}.items()},'g2':{'gnd':local(seeded(raw['g2'],[(20,40.5),(35,40.5),(42,40.5)]),x0,y0)}}
  vias=[]
  for x,y,d in V:
   if clip.covers(Point(x,y)) and labels['bottom']['gnd'].buffer(.01).covers(Point(x-x0,y-y0)) and labels['g2']['gnd'].buffer(.01).covers(Point(x-x0,y-y0)):vias.append((x-x0,y-y0,.61,d))
 else:
  x0,y0,W,H=115.2,52.8,4,5; clip=box(x0,y0,x0+W,y0+H); raw={k:v.intersection(clip) for k,v in L.items()}
  labels={'top':{'in':local(seeded(raw['top'],[(117.2,55)]),x0,y0),'gnd':local(seeded(raw['top'],[(116,55),(118.4,55)]),x0,y0)},'g1':{'gnd':local(seeded(raw['g1'],[(117.2,55)]),x0,y0)}}
  vias=[]
  for x,y,d in V:
   if clip.covers(Point(x,y)) and labels['top']['gnd'].buffer(.01).covers(Point(x-x0,y-y0)) and labels['g1']['gnd'].buffer(.01).covers(Point(x-x0,y-y0)):vias.append((x-x0,y-y0,.61,d))
 for layer,parts in labels.items():
  for a,p in parts.items():
   assert not p.is_empty,(kind,layer,a)
   for b,q in parts.items():
    if a!=b:assert p.intersection(q).area<1e-8,(layer,a,b,p.intersection(q).area)
 return W,H,labels,vias,local(raw['topmask'],x0,y0),local(raw['bottommask'],x0,y0)
def axis(length,regions):
 # Region-specific mesh spacing with exact piecewise edges; 9 air cells per PML side.
 pts=[0.]
 for a,b,step in regions:
  assert abs(pts[-1]-a)<1e-7
  pts.extend(np.linspace(a,b,max(1,math.ceil((b-a)/step))+1)[1:])
 pad=np.cumsum([.22,.29,.38,.49,.64,.83,1.08,1.4,1.82,2.36]); return np.r_[-pad[::-1],pts,length+pad]
def grid(kind,fine,W,H,mask,compact=False):
 if kind=='rf' and compact:
  x=axis(W,[(0,2.5,.22),(2.5,6.3,.13),(6.3,10.4,.093),(10.4,11.2,.045),(11.2,12.4,.093),(12.4,W,.22)])
  y=axis(H,[(0,2.4,.20),(2.4,7.5,.093),(7.5,12.4,.145),(12.4,17.0,.085),(17,21.7,.16),(21.7,H,.14)])
 elif kind=='rf':
  d=.065 if fine else .085; e=.045 if fine else .06
  x=axis(W,[(0,3,.15),(3,10.1,d),(10.1,11.3,e),(11.3,12.3,d),(12.3,W,.15)])
  y=axis(H,[(0,2.4,.15),(2.4,21.7,d),(21.7,H,.12)])
 elif kind=='usb':
  x=axis(W,[(0,W,.095 if fine else .13)]); y=axis(H,[(0,1.8,.16),(1.8,3.3,.035 if fine else .05),(3.3,H,.16)])
 else:
  x=axis(W,[(0,1.2,.15),(1.2,2.8,.04 if fine else .06),(2.8,W,.15)]); y=axis(H,[(0,H,.10 if fine else .14)])
 # Stack: bottom copper .035, prepreg .0994, G2 .0175, core 1.265, G1 .0175, prepreg .0994, top copper .035.
 z0=0.; zb=.035; zg2=zb+.0994; zg2t=zg2+.0175; zg1=zg2t+1.265; zg1t=zg1+.0175; zt=zg1t+.0994; ztop=zt+.035
 planes=[(0,zb,2),(zb,zg2,5 if fine else 4),(zg2,zg2t,1),(zg2t,zg1,13 if fine else 10),(zg1,zg1t,1),(zg1t,zt,5 if fine else 4),(zt,ztop,2)]
 z=[0.]
 for a,b,n in planes:z.extend(np.linspace(a,b,n+1)[1:])
 if mask:z.extend([ztop+.0152]); z.extend([-0.0152]);
 # PML outside the physical coating; no tiny repeated edge cells.
 lower=-.0152 if mask else 0; upper=ztop+.0152 if mask else ztop
 pad=np.cumsum([.06,.10,.16,.25,.40,.64,1.0,1.6,2.56,4.0]); z=np.array(sorted(set(np.r_[z,lower-pad,upper+pad])))
 if kind=="usb":
  # GBL/G2 local two-layer slice per handoff, with upper air/PML beyond the reference plane.
  upper=zg2t; z=np.array(sorted(set(np.r_[z[z<=upper+1e-9],upper+pad])))
 return x,y,z,(zb,zg2,zg2t,zg1,zg1t,zt,ztop)
def ras(g,x,y):
 X,Y=np.meshgrid((x[:-1]+x[1:])/2,(y[:-1]+y[1:])/2,indexing='ij'); return contains_xy(g,X,Y)
def rects(m):
 # Maximal vertical runs of identical x-span, then extend along y.
 active={}
 for j in range(m.shape[1]):
  a=np.r_[False,m[:,j],False].astype(np.int8); ix=np.where(np.diff(a))[0]; now=set(zip(ix[::2],ix[1::2]));
  for span,i in list(active.items()):
   if span not in now:yield (*span,i,j); del active[span]
  for span in now:active.setdefault(span,j)
 for span,i in active.items():yield (*span,i,m.shape[1])
def place(prop,m,x,y,z0,z1,priority):
 n=0
 for i,k,j,l in rects(m):prop.AddBox([x[i],y[j],z0],[x[k],y[l],z1],priority=priority);n+=1
 return n
def snap(v,a):return float(a[np.argmin(abs(a-v))])
def run(kind,fine,mask,excite,er,threads,setup_only=False,compact=False,stitch=False):
 from CSXCAD import ContinuousStructure
 from openEMS import openEMS
 W,H,labels,vias,topmask,botmask=geom(kind); x,y,z,zs=grid(kind,fine,W,H,mask,compact); zb,zg2,zg2t,zg1,zg1t,zt,ztop=zs
 name=f'{kind}_{"compact" if compact else "fine" if fine else "medium"}_{"mask" if mask else "air"}_er{er:g}{'_stitch' if stitch else ''}'; path=OUT/name/f'p{excite}';path.mkdir(parents=True,exist_ok=True)
 csx=ContinuousStructure(); gridobj=csx.GetGrid();gridobj.SetDeltaUnit(1e-3)
 for a,k in zip([x,y,z],'xyz'):gridobj.AddLine(k,a)
 F=openEMS(NrTS=250000,EndCriteria=1e-4); F.SetCSX(csx);F.SetGaussExcite(1.75e9,1.5e9);F.SetBoundaryCond(['PML_8']*6)
 fref=1.57542e9 if kind!='usb' else 1e9
 for key,e,a,b in [('bottom_prepreg',4.1,zb,zg2),('core',4.6,zg2t,zg1),('top_prepreg',4.1,zg1t,zt)]:
  if kind=='usb' and key!='bottom_prepreg':continue
  csx.AddMaterial(key,epsilon=e,kappa=2*np.pi*fref*8.8541878128e-12*e*.02).AddBox([0,0,a],[W,H,b],priority=0)
 # Fill dielectric between omitted metal sheets in the bulk (same prepreg/core assumptions).
 for key,e,a,b in [('bottom_foil_space',4.1,0,zb),('g2_foil_space',4.6,zg2,zg2t),('g1_foil_space',4.6,zg1,zg1t),('top_foil_space',4.1,zt,ztop)]:
  if key in ('g2_foil_space','g1_foil_space') and not (kind=='usb' and key=='g1_foil_space'):csx.AddMaterial(key,epsilon=e,kappa=2*np.pi*fref*8.8541878128e-12*e*.02).AddBox([0,0,a],[W,H,b],priority=0)
 ranges={'bottom':(0,zb),'g2':(zg2,zg2t),'g1':(zg1,zg1t),'top':(zt,ztop)}; gates={}; metal_masks={}
 for layer,parts in labels.items():
  masks={k:ras(g,x,y) for k,g in parts.items()}; metal_masks[layer]=np.logical_or.reduce(list(masks.values())); gates[layer]={}
  for k,m in masks.items():
   count=int(m.sum()); comp=int(label(m)[1]); gate={'cells':count,'4_connected_parts':comp,'area_source_mm2':float(parts[k].area)}
   if k!='gnd':
    touches=int((binary_dilation(m)&masks['gnd']).sum()); gate['gnd_touch_cells']=touches
    if comp!=1 or touches:print('GEOMETRY WARNING',layer,k,gate,flush=True)
   gates[layer][k]=gate
   gate['rectangles']=place(csx.AddMetal(f'{layer}_{k}'),m,x,y,*ranges[layer],10)
 # Use real plated via locations only; cylindrical PEC solid approximation, no artificial stitches.
 vp=csx.AddMetal('via_pec')
 for vx,vy,od,drill in vias:vp.AddCylinder([vx,vy,0],[vx,vy,zg2t if kind=='usb' else ztop],od/2,priority=11)
 synthetic=[]
 if stitch:
  # Simulation-only continuity for cropped ground planes: place virtual barrels only where
  # all retained ground sheets overlap, outside RF signal corridor >=1.0 mm. No design edits.
  common=None
  for layer,parts in labels.items():
   common=parts['gnd'] if common is None else common.intersection(parts['gnd'])
  common=common.buffer(-.35)
  signals=unary_union([g for parts in labels.values() for k,g in parts.items() if k!='gnd'])
  for vx in np.arange(.65,W,.0+2.0):
   for vy in np.arange(.65,H,2.0):
    q=Point(vx,vy)
    if common.covers(q) and signals.distance(q)>=1.0 and all(math.hypot(vx-a,vy-b)>.65 for a,b,*_ in vias):
     vp.AddCylinder([vx,vy,0],[vx,vy,zg2t if kind=='usb' else ztop],.15,priority=11);synthetic.append([float(vx),float(vy)])
 if mask:
  # Step-conformal mask: substrate overlay 30.5 um; Cu top overlay 15.2 um, excluding mask openings.
  sm=csx.AddMaterial('soldermask',epsilon=er,kappa=2*np.pi*fref*8.8541878128e-12*er*.02)
  whole=ras(box(0,0,W,H),x,y)
  for layer,op,inside,outer,sign in [('top',topmask,zt,ztop,1),('bottom',botmask,zb,0,-1)]:
   if layer not in labels:continue
   cover=whole&~ras(op,x,y); metal=metal_masks[layer]; place(sm,cover&~metal,x,y,*sorted((inside,inside+sign*.0305)),3);place(sm,cover&metal,x,y,*sorted((outer,outer+sign*.0152)),3)
 ports=[]
 def port(n,a,b,za,zb0):
  ports.append(F.AddLumpedPort(n,50,[a[0],a[1],za],[b[0],b[1],zb0],'z',excite=1 if n==excite else 0,priority=20))
 if kind=='rf':
  for k,d,a,b,settings in LE:
   le=csx.AddLumpedElement(k,ny=d,LEtype=0,caps=True,**settings);le.AddBox([a[0],a[1],zt],[b[0],b[1],zt],priority=18)
  port(1,(5.8,21.2),(6.2,21.6),zg2t,zt);port(2,(4.9,2.75),(5.3,3.05),zg1t,zt)
 elif kind=='usb':
  for n,(a,b) in enumerate([((.95,2.631),(1.05,2.809)),((25.95,2.631),(26.05,2.809)),((.95,2.251),(1.05,2.429)),((25.95,2.251),(26.05,2.429))],1):port(n,a,b,zg2,zb)
 else:
  port(1,(1.96,.4),(2.04,.6),zg1t,zt);port(2,(1.96,4.4),(2.04,4.6),zg1t,zt)
 config={'kind':kind,'mask':mask,'er':er,'fine':fine,'compact':compact,'mesh_lines':[len(x),len(y),len(z)],'mesh_cells':int((len(x)-1)*(len(y)-1)*(len(z)-1)),'axis_mm':{'x':x.tolist(),'y':y.tolist(),'z':z.tolist()},'gates':gates,'vias':len(vias),'synthetic_crop_stitches':synthetic,'port_excited':excite,'end_criteria':1e-4,'nrts':250000,'assumptions':'PEC Cu thickness, real vias approximated solid PEC cylinders; mask step conformal; cropped net selection, optional synthetic crop-only ground stitches listed separately; dielectric constant-loss conductivity at reference f','slice':'GBL/G2 two-layer local slice' if kind=='usb' else 'full four-layer thickness','stack_mm':{'bottom_cu':.035,'prepreg1':.0994,'inner_cu':.0175,'core':1.265,'prepreg2':.0994,'top_cu':.035}}
 (path/'config.json').write_text(json.dumps(config,indent=2)); print('CONFIG',name,config['mesh_cells'],gates,flush=True)
 # No silent pass if signal raster connectivity failed.
 bad=[(layer,k,v) for layer,parts in gates.items() for k,v in parts.items() if k!='gnd' and (v['4_connected_parts']!=1 or v.get('gnd_touch_cells',0))]
 if bad:raise RuntimeError(f'grid connectivity gate failed: {bad}')
 csx.Write2XML(str(path/'geometry.xml'))
 t=time.monotonic(); F.Run(str(path),cleanup=False,setup_only=setup_only,numThreads=threads,verbose=2,dump_statistics=True); config['runtime_s']=time.monotonic()-t; (path/'config.json').write_text(json.dumps(config,indent=2))
 if not setup_only:
  f=np.unique(np.r_[np.linspace(1e9,2.5e9,301) if kind!='usb' else np.linspace(.1e9,2.5e9,241),[1.559e9,1.57542e9,1.61e9,1.7e9]])
  for p in ports:p.CalcPort(str(path),f,ref_impedance=50)
  arr=np.array([p.uf_ref/ports[excite-1].uf_inc for p in ports]); np.savez(path/'waves.npz',f=f,s=arr,u=np.array([p.uf_tot for p in ports]),i=np.array([p.if_tot for p in ports]))
 return config
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('kind',choices=['rf','usb','cpwg']);p.add_argument('--fine',action='store_true');p.add_argument('--air',action='store_true');p.add_argument('--port',type=int,default=1);p.add_argument('--er',type=float,default=3.8);p.add_argument('--threads',type=int,default=8);p.add_argument('--setup-only',action='store_true');p.add_argument('--compact',action='store_true');p.add_argument('--stitch',action='store_true');a=p.parse_args();run(a.kind,a.fine,not a.air,a.port,a.er,a.threads,a.setup_only,a.compact,a.stitch)

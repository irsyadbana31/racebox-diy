"""Board-wide grounded reference model, actual ground via graph, Gerber soldermask openings.
No synthetic stitching; grid changes density/quantization. RF excitation may be varied explicitly.
"""
import argparse,json,time,math,pathlib,os
import numpy as np
from scipy.ndimage import label,binary_dilation
from shapely import from_wkb, contains_xy
from shapely.geometry import Point,box
from shapely.ops import unary_union
from model import L,G,HERE,OUT,RF_SEEDS,LE,seeded,ras,place,polygons
W,H=132.,68.; BOARD=box(8,8,124,60).buffer(8,quad_segs=32) # contract R8 board outline
RF_X0,RF_Y0=106.5,45.5
GROUND={k:from_wkb((G/f'fullground_{k}.wkb').read_bytes()) for k in ['top','g1','g2','bottom']}
GVIA=json.loads((G/'fullground_vias.json').read_text())
def loadnet(net,k):return from_wkb((G/f'{net.lower()}_{k}.wkb').read_bytes())
def geometry(kind):
 labels={k:{'gnd':p} for k,p in GROUND.items()}
 vias=[dict(v,net='gnd') for v in GVIA]
 if kind=='rf':
  for net,pts in RF_SEEDS.items():
   if net!='gnd':labels['top'][net]=seeded(L['top'],pts)
  # Unrelated CHIP_EN conductor is explicitly omitted, never grounded. Its actual via is excluded from GND.
 else:
  c=box(16.5,38,44,43)
  # User-defined USB crop and reference planes, with actual complete board ground network.
  for net in ['USB_DP','USB_DM','LCD_CS']:
   for k in labels:
    g=loadnet(net,k).intersection(c)
    if not g.is_empty:labels[k][net.lower()]=g
  for net in ['USB_DP','USB_DM','LCD_CS']:
   vias.extend(dict(v,net=net.lower()) for v in json.loads((G/f'{net.lower()}_vias.json').read_text()) if c.covers(Point(v['x_mm'],v['y_mm'])))
 for layer,ps in labels.items():
  for n,g in ps.items():
   if g.is_empty:raise RuntimeError((layer,n))
   if n!='gnd' and g.intersection(ps['gnd']).area>1e-8:raise RuntimeError((layer,n,'physical GND overlap'))
 return labels,vias

def progressive_axis(length,regions,anchors=(),minspace=.018):
 points=[0.]
 for a,b,step in regions:
  assert abs(a-points[-1])<1e-7
  points.extend(np.linspace(a,b,max(1,math.ceil((b-a)/step))+1)[1:])
 # Snap exact pad/port edges if no tiny CFL-dominating interval would be created.
 for e in sorted(set(anchors)):
  if not 0<e<length:continue
  a=np.array(points); i=np.searchsorted(a,e)
  if min(abs(e-a[i-1]),abs(a[i]-e))>=minspace:points.insert(i,float(e))
 # More radiation/absorber margin than old crop: >=10 mm air before 12 PML layers.
 pad=np.cumsum([.25,.35,.5,.7,1.0,1.4,2.0,2.8,3.5,4.,4.,4.,4.,4.,4.,4.,4.,4.,4.,4.,4.,4.]);return np.r_[-pad[::-1],points,length+pad]
def mesh(kind,fine,mask):
 if kind=='rf':
  d=.04 if fine else .055; a=.055 if fine else .075; p=.032 if fine else .044
  arx=[RF_X0+x for _,_,q,r,_ in LE for x in [q[0],r[0]]]; ary=[RF_Y0+y for _,_,q,r,_ in LE for y in [q[1],r[1]]]
  x=progressive_axis(W,[(0,58,2),(58,68,.50),(68,100,2),(100,106.5,.32),(106.5,110.3,.115),(110.3,113,a),(113,116.7,d),(116.7,117.7,p),(117.7,119.3,a),(119.3,121,.13),(121,126,.4),(126,W,1.2)],arx)
  y=progressive_axis(H,[(0,30,1.7),(30,39,.50),(39,42,1.7),(42,45.5,.32),(45.5,48,.12),(48,54,d),(54,57.5,.1),(57.5,62.1,p),(62.1,66.5,.09),(66.5,H,.14)],ary)
 else:
  d=.055 if fine else .075; p=.032 if fine else .045
  x=progressive_axis(W,[(0,14,1.2),(14,16.5,.25),(16.5,44,d),(44,49,.35),(49,W,2.)])
  y=progressive_axis(H,[(0,36,1.7),(36,38,.25),(38,39.6,.12),(39.6,41.6,p),(41.6,43,.11),(43,45,.25),(45,H,1.7)])
 zb=.035; zg2=zb+.0994; zg2t=zg2+.0175; zg1=zg2t+1.265; zg1t=zg1+.0175; zt=zg1t+.0994; ztop=zt+.035
 z=[0.]
 for a,b,n in [(0,zb,2),(zb,zg2,6 if fine else 4),(zg2,zg2t,1),(zg2t,zg1,14 if fine else 10),(zg1,zg1t,1),(zg1t,zt,6 if fine else 4),(zt,ztop,2)]:z.extend(np.linspace(a,b,n+1)[1:])
 if mask:z.extend([-.0152,ztop+.0152])
 lower=-.0152 if mask else 0; upper=ztop+.0152 if mask else ztop
 pad=np.cumsum([.04,.065,.1,.15,.23,.35,.5,.7,1.,1.4,2.,2.8,3.5,4.,4.,4.,4.,4.,4.,4.,4.,4.,4.,4.]); z=np.array(sorted(set(np.r_[z,lower-pad,upper+pad])))
 return x,y,z,(zb,zg2,zg2t,zg1,zg1t,zt,ztop)
def build(kind,fine,mask,er,excite,threads,setup_only=False,max_steps=300000,run_tag="",rf_fc_ghz=1.5):
 from CSXCAD import ContinuousStructure
 from openEMS import openEMS
 x,y,z,zs=mesh(kind,fine,mask);zb,zg2,zg2t,zg1,zg1t,zt,ztop=zs; labels,vias=geometry(kind)
 name=f'fullboard_{kind}_{"fine" if fine else "medium"}_{"mask" if mask else "air"}_er{er:g}';name += ('_'+run_tag) if run_tag else '';path=OUT/name/f'p{excite}';path.mkdir(parents=True,exist_ok=True)
 csx=ContinuousStructure(); g=csx.GetGrid();g.SetDeltaUnit(1e-3)
 for a,k in zip([x,y,z],'xyz'):g.AddLine(k,a)
 F=openEMS(NrTS=max_steps,EndCriteria=1e-4);F.SetCSX(csx);F.SetGaussExcite(1.75e9,rf_fc_ghz*1e9 if kind=="rf" else 1.5e9);F.SetBoundaryCond(['PML_12']*6)
 fref=1.57542e9 if kind=='rf' else 1e9; board=ras(BOARD,x,y)
 for i,(k,e,a,b) in enumerate([('bottom_prepreg',4.1,zb,zg2),('core',4.6,zg2t,zg1),('top_prepreg',4.1,zg1t,zt),('g2_foil_space',4.6,zg2,zg2t),('g1_foil_space',4.6,zg1,zg1t)]):
  m=csx.AddMaterial(k,epsilon=e,kappa=2*np.pi*fref*8.8541878128e-12*e*.02);place(m,board,x,y,a,b,i%2)
 masks={k:{n:ras(p,x,y) for n,p in ps.items()} for k,ps in labels.items()};cell_x=(x[:-1]+x[1:])/2;cell_y=(y[:-1]+y[1:])/2
 # Actual GND via footprint and conductor identity. Far from RF path a coarse Cartesian cell
 # may under-resolve the barrel. Snap to the cell containing the actual drilled center, report quantization.
 via_masks={}; quant=[]; X,Y=np.meshgrid(cell_x,cell_y,indexing='ij')
 for v in vias:
  vx,vy=v['x_mm'],v['y_mm'];net=v['net'];radius=v['drill_mm']/2+.025 # assumed 25 um plating; solid PEC equivalent
  m=(X-vx)**2+(Y-vy)**2<=radius**2
  if not m.any():
   i=np.searchsorted(x,vx)-1;j=np.searchsorted(y,vy)-1;m[i,j]=True
  i,j=np.where(m);dist=np.sqrt((X[m]-vx)**2+(Y[m]-vy)**2);quant.append({'net':net,'xy':[vx,vy],'drill_mm':v['drill_mm'],'cells':int(m.sum()),'nearest_center_error_mm':float(dist.min()),'max_cell_pitch_mm':float(max(np.max(np.diff(x)[i]),np.max(np.diff(y)[j])))})
  # Add only to conductor identity at layers actually touched by this plated hole. Reject any signal/GND cross-net cell.
  for layer in v['layers']:
   if net not in masks[layer]:continue
   for n,other in masks[layer].items():
    if n!=net and (m&other).any():raise RuntimeError(('via raster collision',net,n,layer,vx,vy))
   masks[layer][net]|=m
  via_masks.setdefault(net,np.zeros_like(m));via_masks[net]|=m
 ranges={'bottom':(0,zb),'g2':(zg2,zg2t),'g1':(zg1,zg1t),'top':(zt,ztop)};gates={}
 for layer,parts in masks.items():
  gates[layer]={}
  for net,m in parts.items():
   gndtouch=int((binary_dilation(m)&parts['gnd']).sum()) if net!='gnd' else 0; components=int(label(m)[1]); gates[layer][net]={'cells':int(m.sum()),'4_connected_parts':components,'gnd_touch_cells':gndtouch}
   if net!='gnd' and gndtouch:raise RuntimeError(('signal-ground touch on discretized grid',layer,net,gndtouch))
   if net in ('ant','ac','in','bias','usb_dp','usb_dm') and layer in ('top' if kind=='rf' else 'bottom',) and components!=1:raise RuntimeError(('disconnected active signal',layer,net,components))
   layer_only=m&~via_masks.get(net,np.zeros_like(m)); gates[layer][net]['boxes']=place(csx.AddMetal(layer+'_'+net),layer_only,x,y,*ranges[layer],10)
 for n,m in via_masks.items():place(csx.AddMetal('actual_vias_'+n),m,x,y,0,ztop,11)
 if mask:
  # Boolean mask geometry from the actual GTS/GBS openings, no uniform overcoat box.
  sm=csx.AddMaterial('mask',epsilon=er,kappa=2*np.pi*fref*8.8541878128e-12*er*.02)
  for layer,key,inside,outer,sign in [('top','topmask',zt,ztop,1),('bottom','bottommask',zb,0,-1)]:
   cover=ras(BOARD.difference(L[key]),x,y); metal=np.logical_or.reduce(list(masks[layer].values()));
   place(sm,cover&~metal,x,y,*sorted((inside,inside+sign*.0305)),3);place(sm,cover&metal,x,y,*sorted((outer,outer+sign*.0152)),3)
 ports=[]
 def port(n,a,b,za,zb0):ports.append(F.AddLumpedPort(n,50,[a[0],a[1],za],[b[0],b[1],zb0],'z',excite=1 if n==excite else 0,priority=20))
 if kind=='rf':
  for k,d,a,b,settings in LE:
   le=csx.AddLumpedElement(k,ny=d,LEtype=0,caps=True,**settings);le.AddBox([a[0]+RF_X0,a[1]+RF_Y0,zt],[b[0]+RF_X0,b[1]+RF_Y0,zt],priority=18)
  port(1,(112.3,66.7),(112.7,67.1),zg2t,zt);port(2,(111.4,48.25),(111.8,48.55),zg1t,zt)
 else:
  for n,(a,b) in enumerate([((17.45,40.631),(17.55,40.809)),((42.45,40.631),(42.55,40.809)),((17.45,40.251),(17.55,40.429)),((42.45,40.251),(42.55,40.429))],1):port(n,a,b,zg2,zb)
 config={'gauss_f0_hz':1.75e9,'gauss_fc_hz':rf_fc_ghz*1e9 if kind=='rf' else 1.5e9,'kind':kind,'fine':fine,'mask':mask,'mask_er':er,'mesh_lines':[len(x),len(y),len(z)],'axis_mm':{'x':x.tolist(),'y':y.tolist(),'z':z.tolist()},'solver_cell_estimate':len(x)*len(y)*len(z),'gates':gates,'actual_ground_holes':len(GVIA),'all_via_quantization':quant,'pml':'PML_12; >=10mm air before PML','excited_port':excite,'max_steps':max_steps,'end_criteria':1e-4,'run_tag':run_tag,'approximations':'Board-wide ground and selected RF/USB plus floating LCD_CS metal only (CHIP_EN omitted and never grounded); other nets omitted. Contract R8 outline, NPTH omitted. PEC copper; via solid PEC equivalent with assumed 25um plating and grid quantization; dielectric frequency-fixed loss conductivity; conformal step mask with exact Gerber aperture footprint rasterized, actual thickness discretized. Ideal lumped RLC from handoff; no package S-param/connector model; USB signals cropped per handoff. No artificial vias.'}
 (path/'config.json').write_text(json.dumps(config,indent=2));print('CONFIG',name,config['solver_cell_estimate'],gates,flush=True);csx.Write2XML(str(path/'geometry.xml'));t=time.monotonic();F.Run(str(path),cleanup=False,setup_only=setup_only,numThreads=threads,engine='cpu',verbose=2,dump_statistics=True);config['runtime_s']=time.monotonic()-t;(path/'config.json').write_text(json.dumps(config,indent=2))
 if not setup_only:
  f=np.unique(np.r_[np.linspace(1e9,2.5e9,301) if kind=='rf' else np.linspace(.1e9,2.5e9,241),[1.559e9,1.57542e9,1.61e9,1.7e9]])
  for p in ports:p.CalcPort(str(path),f,ref_impedance=50)
  np.savez(path/'waves.npz',f=f,s=np.array([p.uf_ref/ports[excite-1].uf_inc for p in ports]),u=np.array([p.uf_tot for p in ports]),i=np.array([p.if_tot for p in ports]))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('kind',choices=['rf','usb']);p.add_argument('--fine',action='store_true');p.add_argument('--air',action='store_true');p.add_argument('--er',type=float,default=3.8);p.add_argument('--port',type=int,default=1);p.add_argument('--threads',type=int,default=8);p.add_argument('--setup-only',action='store_true');p.add_argument('--max-steps',type=int,default=300000);p.add_argument('--run-tag',default='');p.add_argument('--rf-fc-ghz',type=float,default=1.5,help='RF Gaussian -20 dB half-bandwidth in GHz; default preserves historical model');a=p.parse_args()
 if not math.isfinite(a.rf_fc_ghz) or a.rf_fc_ghz<0.75:p.error('RF Gaussian half-bandwidth must cover 1–2.5 GHz')
 if a.kind!='rf' and a.rf_fc_ghz!=1.5:p.error('RF bandwidth override cannot be applied to USB')
 if a.rf_fc_ghz!=1.5 and not a.run_tag:p.error('RF bandwidth override requires a distinct run tag')
 if a.max_steps<1 or (a.run_tag and not a.run_tag.replace('_','').isalnum()):p.error('invalid step cap or run tag')
 if a.max_steps!=300000 and not a.run_tag:p.error('nonstandard step caps require a distinct --run-tag to preserve prior results')
 # The controller may pause only future untagged queue runs; already-running solvers are untouched.
 dev=os.environ.get('SIM2_DEV_ROOT')
 if dev and (pathlib.Path(dev)/'pause-standard-queue').is_file() and not a.run_tag and not a.setup_only:
  raise SystemExit('Standard queue paused before starting a new solve. Existing runs are preserved.')
 build(a.kind,a.fine,not a.air,a.er,a.port,a.threads,a.setup_only,a.max_steps,a.run_tag,a.rf_fc_ghz)

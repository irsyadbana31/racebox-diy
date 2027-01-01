"""Full-wave cross-check for one *extruded actual cross-section*, not complete PCB channel.
Actual x=35 mm geometry from verified Gerber, modeled as uniform 8mm segment.
Four independent lumped-port excitations per resolution; local reference plane.
"""
import argparse,json,time,pathlib,math,numpy as np
from CSXCAD import ContinuousStructure
from openEMS import openEMS
P=pathlib.Path(__file__).resolve().parent
S=next(s for s in json.loads((P/'usb_sections.json').read_text())['sections'] if s['x_mm']==35)
def lin(a,b,maxstep):return np.linspace(a,b,math.ceil((b-a)/maxstep)+1)
def grid(a,b,anchors,step):
 arr=sorted(set([a,b]+[v for v in anchors if a<v<b]));return np.unique(np.concatenate([lin(x,y,step) for x,y in zip(arr,arr[1:])]))
def extend(core,pads):
 c=np.cumsum(pads);return np.r_[core[0]-c[::-1],core,core[-1]+c]
def main():
 p=argparse.ArgumentParser();p.add_argument('--port',type=int,choices=[1,2,3,4],required=True);p.add_argument('--mesh',choices=['medium','fine'],required=True);p.add_argument('--steps',type=int,default=300000);p.add_argument('--threads',type=int,default=8);p.add_argument('--setup-only',action='store_true');a=p.parse_args()
 L=8.;h=.0994;t=.035;z0=0;z1=h;z2=h+t
 out=P/'usb_openems'/a.mesh/f'p{a.port}';out.mkdir(parents=True,exist_ok=True)
 # Exact cross-section copper edges are anchoring lines, not quantized to uniform increments.
 widths=[e for m in S['copper'] for e in [m['lo_mm'],m['hi_mm']]]
 # Refine locally around pair; progressively larger outside strips.
 xy=.035 if a.mesh=='medium' else .023
 x=extend(grid(0,L,[.25,L-.25],.20 if a.mesh=='medium' else .14),[.15,.20,.30,.45,.65,.9,1.25,1.8,2.5,3.5,3.5,3.5])
 y=extend(grid(-2,2,widths,xy),[.05,.075,.11,.16,.24,.36,.54,.81,1.2,1.8,2.7,3.5])
 z=np.r_[-np.cumsum([.04,.06,.09,.135,.2,.3,.45,.675,1,1.5,2.25,3.4])[::-1],grid(0,z2+.0152,[h,h+.0305,z2],.020 if a.mesh=='medium' else .014),z2+.0152+np.cumsum([.025,.04,.06,.09,.135,.2,.3,.45,.675,1.,1.5,2.25,3.4])]
 # Avoid pathological tiny intervals: y metal endpoints can be very close to existing anchors
 # but measured cross-section itself has no <1um strips; exact y edges maintained.
 CSX=ContinuousStructure();F=openEMS(NrTS=a.steps,EndCriteria=1e-4);F.SetCSX(CSX);F.SetGaussExcite(2.25e9,2e9);F.SetBoundaryCond(['PML_8']*6)
 mesh=CSX.GetGrid();mesh.SetDeltaUnit(1e-3)
 for ax,r in zip('xyz',[x,y,z]):mesh.AddLine(ax,r)
 # Reference G2 is modeled as ideal PEC sheet; no need for stack below continuous G2.
 ref=CSX.AddMetal('G2_reference');ref.AddBox([x[0],y[0],0],[x[-1],y[-1],0],priority=10)
 diel=CSX.AddMaterial('prepreg',epsilon=4.1,kappa=2*math.pi*2.25e9*8.8541878128e-12*4.1*.020);diel.AddBox([x[0],y[0],0],[x[-1],y[-1],h],priority=1)
 # Conductors other than USB and GND remain isolated floating finite extrusions.
 # GND side copper tied to reference through ideal walls at far ends, a deliberate model approximation.
 mask=CSX.AddMaterial('soldermask',epsilon=3.8,kappa=2*math.pi*2.25e9*8.8541878128e-12*3.8*.020)
 mask.AddBox([0,-2,h],[L,2,h+.0305],priority=2)
 props={}
 for m in S['copper']:
  net=m['net'];lo=m['lo_mm'];hi=m['hi_mm']
  if net not in props:props[net]=CSX.AddMetal(net)
  props[net].AddBox([0,lo,h],[L,hi,z2],priority=10)
  mask.AddBox([0,lo,z2],[L,hi,z2+.0152],priority=2)
  if net=='GND':
   for xx in [0,L]:props[net].AddBox([xx,lo,0],[xx,hi,h],priority=10)
 ports=[]
 for i,(xx,net) in enumerate([(.25,'USB_DP'),(.25,'USB_DM'),(L-.25,'USB_DP'),(L-.25,'USB_DM')],1):
  q=next(q for q in S['copper'] if q['net']==net)
  ports.append(F.AddLumpedPort(i,50,[xx,q['lo_mm'],0],[xx,q['hi_mm'],h],'z',excite=1 if i==a.port else 0,priority=20))
 conf=dict(mesh=a.mesh,port=a.port,length_mm=L,port_separation_mm=L-.5,mesh_lines=[len(x),len(y),len(z)],cells=int((len(x)-1)*(len(y)-1)*(len(z)-1)),min_spacing_mm=[float(np.diff(q).min()) for q in (x,y,z)],max_steps=a.steps,criterion_dB=-40,gauss_center_Hz=2.25e9,gauss_fc_Hz=2e9,material='PEC conductor/ideal continuous G2; nominal 0.0994mm Dk4.1 prepreg, conformal mask step; GND patches connected by ideal end walls; unrelated LCD_CS/3V3 remain floating; crop uniform extrusion, no USB connector/ESD/launch or full route; no external ground via mesh')
 (out/'config.json').write_text(json.dumps(conf,indent=2));CSX.Write2XML(str(out/'geometry.xml'));print(conf,flush=True)
 start=time.monotonic();F.Run(str(out),cleanup=False,setup_only=a.setup_only,numThreads=a.threads,engine='cpu',verbose=2,dump_statistics=True)
 conf['runtime_s']=time.monotonic()-start;(out/'config.json').write_text(json.dumps(conf,indent=2))
 if not a.setup_only:
  freq=np.linspace(.5e9,4e9,176)
  for q in ports:q.CalcPort(str(out),freq,ref_impedance=50)
  np.savez(out/'waves.npz',f=freq,s=np.array([q.uf_ref/ports[a.port-1].uf_inc for q in ports]),incident=np.array([q.uf_inc for q in ports]),u=np.array([q.uf_tot for q in ports]),i=np.array([q.if_tot for q in ports]))
if __name__=='__main__':main()

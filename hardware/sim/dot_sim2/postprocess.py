"""Convert only completed fresh runs to Touchstone and plots."""
import pathlib,json,re,csv,sys
import numpy as np
import skrf as rf
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE=pathlib.Path(__file__).parent; ROOT=HERE/'runs'; OUT=HERE/'results';OUT.mkdir(exist_ok=True)
FREQ=[1.559e9,1.57542e9,1.610e9,1.7e9]
T=np.array([[1,0,-1,0],[0,1,0,-1],[1,0,1,0],[0,1,0,1]])/np.sqrt(2)
def db(x):return 20*np.log10(np.maximum(abs(x),1e-15))
def zchar(s,zref):
 a=rf.network.s2a(s,z0=zref); z=np.sqrt(a[:,0,1]/a[:,1,0]); return np.where(z.real<0,-z,z)
for folder in sorted(ROOT.glob('*')):
 n=4 if folder.name.startswith('usb') or folder.name.startswith('fullboard_usb') else 2
 files=[folder/f'p{i}'/'waves.npz' for i in range(1,n+1)]
 if not all(p.is_file() and (p.parent/'validated.json').is_file() for p in files):print('INCOMPLETE',folder.name,[p.name for p in files if not p.is_file()]); continue
 data=[np.load(p) for p in files]; f=data[0]['f']; assert all(np.array_equal(f,x['f']) for x in data)
 S=np.stack([x['s'] for x in data],axis=2).transpose(1,0,2); net=rf.Network(f=f,s=S,z0=50,name=folder.name); net.write_touchstone(str(OUT/(folder.name+f'.s{n}p')))
 if n==4:
  sm=np.einsum('ab,fbc,cd->fad',T,S,T.T); ss=sm[:,:2,:2]; z=zchar(ss,100); fig,ax=plt.subplots(2,1,figsize=(8,7)); ax[0].plot(f/1e9,db(sm[:,0,0]),label='SDD11');ax[0].plot(f/1e9,db(sm[:,1,0]),label='SDD21');ax[0].plot(f/1e9,db(sm[:,3,0]),label='SCD21');ax[1].plot(f/1e9,z.real,label='Re(Zdiff)');ax[1].plot(f/1e9,z.imag,label='Im(Zdiff)'); print(folder.name,'median Zdiff',float(np.median(z.real[(f>=.3e9)&(f<=2e9)])))
 else:
  z=50*(1+np.stack([S[:,0,0],S[:,1,1]],axis=1))/(1-np.stack([S[:,0,0],S[:,1,1]],axis=1)); fig,ax=plt.subplots(2,1,figsize=(8,7));
  for i,j in [(0,0),(1,0),(0,1),(1,1)]:ax[0].plot(f/1e9,db(S[:,i,j]),label=f'S{i+1}{j+1}')
  ax[1].plot(f/1e9,z[:,0].real,label='Re(Zin1)');ax[1].plot(f/1e9,z[:,1].real,label='Re(Zin2)');
  if folder.name.startswith('cpwg'):print(folder.name,'Zcharacteristic at 1.57542',zchar(S,50)[np.argmin(abs(f-1.57542e9))]);
  with open(OUT/(folder.name+'.csv'),'w') as out:
   w=csv.writer(out);w.writerow(['f_GHz','S11_dB','S21_dB','S12_dB','S22_dB','ZinJ2_real','ZinJ2_imag','ZinU4_real','ZinU4_imag'])
   for target in FREQ:
    k=np.argmin(abs(f-target));w.writerow([f[k]/1e9,db(S[k,0,0]),db(S[k,1,0]),db(S[k,0,1]),db(S[k,1,1]),z[k,0].real,z[k,0].imag,z[k,1].real,z[k,1].imag]);
 for a in ax:a.grid();a.legend();a.set_xlabel('Frequency (GHz)')
 ax[0].set_ylabel('dB');ax[1].set_ylabel('Ohm');fig.suptitle('SIMULATION: '+folder.name);fig.tight_layout();fig.savefig(OUT/(folder.name+'.png'),dpi=140);plt.close(fig)
 print('wrote',folder.name,'max reciprocity amplitude difference',np.max(abs(S-np.transpose(S,(0,2,1)))))

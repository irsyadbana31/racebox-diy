from pathlib import Path
import matplotlib.pyplot as plt,numpy as np,skrf
P=Path(__file__).resolve().parent
fig,axs=plt.subplots(1,2,figsize=(10,4.2))
for mesh in ['medium','fine']:
 n=skrf.Network(str(P/'usb_openems'/mesh/'section_diff90.s2p'));f=n.f/1e9
 axs[0].plot(f,20*np.log10(np.maximum(abs(n.s[:,0,0]),1e-15)),label=mesh)
 axs[1].plot(f,20*np.log10(np.maximum(abs(n.s[:,1,0]),1e-15)),label=mesh)
for ax,yl in zip(axs,['Sdd11 (dB), 90 Ω reference','Sdd21 (dB), 90 Ω reference']):ax.set(xlabel='Frequency (GHz)',ylabel=yl);ax.legend();ax.grid(alpha=.25)
fig.suptitle('openEMS representative 8 mm extruded USB section — not full channel')
fig.tight_layout();fig.savefig(P/'usb_openems_comparison.png',dpi=160)

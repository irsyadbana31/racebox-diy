"""Measure GTL pad edges and compare to the manufacturer's package projection."""
from read import *
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.ticker import FormatStrFormatter
cpl={o['Designator']:o for o in csv.DictReader(open('cpl.csv'))}
def mm(r,key):return float(r[key].removesuffix('mm'))
x=mm(cpl['LED1'],'Mid X')
y=mm(cpl['LED1'],'Mid Y')
assert all(mm(cpl['LED'+str(i+1)],'Mid X')==x+7*i and mm(cpl['LED'+str(i+1)],'Mid Y')==y and float(cpl['LED'+str(i+1)]['Rotation'])==270 for i in range(5))
pads=[o for o in geoms('GTL') if o[2].startswith('LED1.')]
assert len(pads)==4
edge=min(o[-1].bounds[0] for o in pads)
# OPSCO SK6812MINI-012 Rev B/0, p. 4. At 270° the 3.5 ±0.1 dimension is along X.
body=x-3.5/2
limit=43.5+15
print('Measured GTL LED1 minimum X and pad clearance mm',round(edge,6),round(edge-43.5,6))
print('Estimated nominal body minimum X and clearance mm',body,body-43.5)
print('Estimated body clearance mm at maximum width before assembly tolerance',x-3.6/2-43.5)
print('Estimated nominal body encroachment mm',round(max(0,limit-body),6))
assert edge>=limit
dark='#101c2a'
fig=plt.figure(figsize=(10.8,5.3),facecolor=dark)
ax=fig.add_axes([.09,.16,.85,.58])
ax.set_facecolor('#233747')
ax.axvspan(57.9,limit,color='#25495a')
ax.axvspan(body-.05,body+.05,color='#f89966',alpha=.25)
ax.axvline(body,c='#ffab77',lw=2)
ax.axvline(limit,c='#9fe7fb',lw=1.5,ls='--')
for o in pads:
 a,b,c,d=o[-1].bounds
 ax.add_patch(Rectangle((a,b),c-a,d-b,color='#ffcf80'))
ax.annotate("",(limit,65.04),(edge,65.04),arrowprops=dict(arrowstyle="<->",color="#8aefc5",lw=1.5))
ax.text(59.56,65.14,f"Pad margin   {edge-limit:.3f} mm",color="#8aefc5",ha="center",weight="bold",size=11)
ax.annotate("",(limit,64.4),(body,64.4),arrowprops=dict(arrowstyle="<->",color="#ffb484",lw=1.5))
ax.text(59.36,64.5,f"Body margin   {body-limit:.3f} mm",color="#ffb484",ha="center",weight="bold",size=11)
ax.text(58.25,63.77,"Open-side\nkeepout",ha="center",color="#c4e3fa",size=11)
ax.text(body-.10,63.54,"Estimated package edge",ha="right",color="#ffc199",size=10)
ax.text(edge+.34,64.10,"LED1 pin 4\nGND pad",ha="center",color=dark,size=11,weight="bold")
ax.text(limit+.04,63.17,"15 mm boundary",color="#9fe7fb",size=10)
ax.set_xlim(58.0,61.35);ax.set_ylim(63.05,65.55);ax.set_xticks([58.0,58.5,59.0,59.5,60.25,60.675,61.1]);ax.set_yticks([63.27,64,64.5,65,65.5])
ax.xaxis.set_major_formatter(FormatStrFormatter('%.3f'))
ax.tick_params(colors='#d2e7fb',labelsize=9)
for s in ax.spines.values():s.set_visible(False)
fig.text(.055,.885,'LED1   /   Open-side clearance',color='white',size=19,weight='bold')
fig.text(.055,.807,'GTL copper measured from Gerber. The orange band shows the package width tolerance at fixed placement.',color='#cadbea',size=10.4)
fig.text(.055,.044,'Board X and Y in mm    •    Horizontal scale expanded    •    OPSCO SK6812MINI-012, Rev B/0, page 4',color='#cadbea',size=10)
fig.savefig('LED1-margin.png',dpi=150)

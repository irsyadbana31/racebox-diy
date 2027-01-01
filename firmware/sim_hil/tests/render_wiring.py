#!/usr/bin/env python3
"""Render the exact linted diagram.json as a readable static wiring map."""
from pathlib import Path
import json
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle
P=Path(__file__).resolve().parents[1]
d=json.loads((P/'diagram.json').read_text())
edges=[tuple(c[:2]) for c in d['connections']]
def esp(device,pin):
 p=f'{device}:{pin}'
 return next((b[4:] for a,b in edges if a==p and b.startswith('esp:')),next((a[4:] for a,b in edges if b==p and a.startswith('esp:')),'—'))
bg='#101923';panel='#192935';white='#e8f2f5';muted='#a8bbc7';green='#62d6b0'
fig,ax=plt.subplots(figsize=(13,12.3),dpi=170);fig.patch.set_facecolor(bg);ax.set_facecolor(bg);ax.set_xlim(0,130);ax.set_ylim(0,123);ax.axis('off')
def text(x,y,s,sz=10,color=white,weight='normal',ha='left'):
 ax.text(x,y,s,fontsize=sz,color=color,weight=weight,ha=ha,va='center',family='DejaVu Sans')
def box(x,y,w,h,color,heading,sub=None):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.45,rounding_size=1.5',facecolor=panel,edgecolor=color,linewidth=1.5))
 ax.add_patch(Rectangle((x,y+h-0.9),w,.9,color=color,alpha=.88))
 text(x+2,y+h-3.5,heading,12,color,'bold')
 if sub:text(x+2,y+h-6,sub,8.6,muted)
def rows(x,y,device,pins,step=2.7):
 for i,p in enumerate(pins):
  q=esp(device,p);text(x,y-i*step,f'GPIO {q:>2}',9.5,white,'bold');text(x+13,y-i*step,p,9.3,muted)
def connector(x1,y,x2,c):
 ax.plot([x1,x2],[y,y],color=c,lw=3,solid_capstyle='round');ax.add_patch(Circle((x1,y),.42,color=c));ax.add_patch(Circle((x2,y),.42,color=c))
text(3,119,'RACEBOX DIY  /  SIMULATION #4',20,white,'bold')
text(3,115.5,'Wokwi fixture wiring map • Phase 5.5 • ESP32-S3',12,muted)
text(127,119,'STATIC PREVIEW',10,green,'bold','right')
text(127,115.5,'Generated from linted diagram.json',9,muted,'normal','right')
# board hub
x,y,w,h=48,30,34,79
ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.5,rounding_size=2',facecolor='#163d35',edgecolor='#58aa87',linewidth=2))
ax.add_patch(Rectangle((54,88),22,16,facecolor='#b7c4c1',edgecolor='#e6eeee',lw=1.4))
ax.add_patch(Rectangle((54,103),22,2,facecolor='#285b46'))
text(65,98,'ESP32-S3',15,'#223d39','bold','center')
text(65,94,'WROOM-1-N16R8',8.5,'#223d39','bold','center')
text(65,90.7,'16 MB FLASH  /  8 MB OCTAL',7,'#223d39','normal','center')
for n in range(12):
 ax.add_patch(Rectangle((49,34+n*4.4),1.25,1.8,color='#d0b26a'))
 ax.add_patch(Rectangle((79.75,34+n*4.4),1.25,1.8,color='#d0b26a'))
ax.add_patch(Rectangle((60,31),10,5,facecolor='#b7c4c1',edgecolor=white))
text(65,83,'SPI2 • LCD',11,'#66d6c8','bold','center')
text(65,78,'SPI3 • shared bus',11,'#68b7ff','bold','center')
text(65,73,'I2C0 • charger / gauge',10,'#d4b4ff','bold','center')
text(65,68,'UART1 • GNSS',11,'#f4be72','bold','center')
text(65,63,'RMT • LED chain',10,'#fb8f94','bold','center')
text(65,58,'LEDC • backlight / tone',10,'#fb8f94','bold','center')
text(65,53,'GPIO • three buttons',10,'#c9dc7b','bold','center')
text(65,47,'UART0 console → monitor',9.8,white,'normal','center')
text(65,41,'Reserved GPIO 35/36/37',8.8,white,'normal','center')
text(65,38,'45/46 • unconnected',8.8,white,'normal','center')
# groups
lcd='#66d6c8';spi='#68b7ff';i2c='#d4b4ff';gnss='#f4be72';io='#fb8f94';btn='#c9dc7b'
box(3,85,38,24,lcd,'ILI9341 display','Wokwi stand-in • ILI9488 real')
rows(5,100,'lcd',['CS','MOSI','SCK','RST','D/C','LED'],2.2)
text(5,86.7,'MISO NC • 10 MHz bring-up',8.2,muted)
connector(41.6,97,47.4,lcd)
box(89,85,38,24,spi,'LSM6DSV32X IMU','Custom WASM • 10 MHz')
rows(91,100,'lsm6dsv32x',['SCK','MOSI','MISO','CS','INT1','OTHER_CS'],2.2)
connector(82.6,97,88.4,spi)
box(89,62,38,20,spi,'XPT2046 touch','Custom WASM • 2 MHz')
rows(91,73,'xpt2046',['SCK','MOSI','MISO','CS','IRQ','OTHER_CS'],1.95)
connector(82.6,72,88.4,spi)
box(3,58,38,24,i2c,'I2C0  •  400 kHz','Shared SDA / SCL')
rows(5,73,'bq25601',['SDA','SCL'],2.8)
text(5,65.7,'BQ25601 • 0x6B',11,white,'bold')
text(5,62.5,'MAX17048 • 0x36',11,white,'bold')
text(5,60,'Both connected to GPIO 8 / 9',8,muted)
connector(41.6,70,47.4,i2c)
box(3,34,38,21,gnss,'NEO-M9N GNSS','Custom WASM • 25 Hz + PPS')
rows(5,46,'neo_m9n',['RX','TX','PPS','RST'],2.7)
text(5,36,'UART1 TX18 → RX, RX17 ← TX',8,muted)
connector(41.6,46,47.4,gnss)
box(89,42,38,17,io,'5× NeoPixel shift lights','Virtual stand-in for SK6812')
text(91,50,'GPIO 2 → DIN',10,white,'bold')
for n in range(5):
 xx=93+n*7
 ax.add_patch(Circle((xx,46.6),1.3,color=['#c95f72','#ebae6c','#6fd6b0','#63a8ed','#bc91e8'][n]))
 if n<4:ax.annotate('',xy=(xx+5.3,46.6),xytext=(xx+1.5,46.6),arrowprops=dict(arrowstyle='->',color=muted,lw=1.2))
text(91,43.6,'DOUT → DIN • 5V / GND',8.6,muted)
connector(82.6,50,88.4,io)
box(89,28,38,11,btn,'Three active-LOW buttons')
text(91,32.4,'GPIO 0 BOOT  •  3 QON  •  5 ACTION',8.4,white,'bold')
text(91,29.5,'10 kΩ pull-ups to 3V3; switch to GND',8.1,muted)
connector(82.6,33,88.4,btn)
box(3,20,38,11,io,'Buzzer  •  LEDC')
text(5,24.6,'GPIO 1 → buzzer pin 2',10,white,'bold');text(5,21.8,'Pin 1 → GND',8.6,muted)
# bottom
box(48,10,79,16,'#8da8ba','Logic analyzer  •  8 channels')
text(50,17.1,'D0=38     D1=16     D2=15     D3=13',10,white)
text(50,14.0,'D4=2       D5=21     D6=40     D7=4',10,white)
text(50,11.7,'Observe SPI chip selects, bus, LEDs, touch IRQ, PPS, backlight.',8,muted)
text(3,15.5,'3V3 → LCD + 5 custom chips',9,white,'bold')
text(3,12.8,'5V → five NeoPixels; common GND',8.5,muted)
ax.plot([3,127],[8,8],color='#496071',lw=1)
text(3,5.7,'NOT WIRED IN WOKWI: native SDMMC GPIO42/47/48 • USB GPIO19/20 (real-only).',9.2,white,'bold')
text(3,2.8,'Static wiring preview, not a simulator screenshot or physical HIL result. Exact fixture diagram is diagram.json.',8.3,muted)
fig.savefig(P/'evidence'/'Wokwi_Phase55_wiring.png',bbox_inches='tight',pad_inches=.24,facecolor=bg)

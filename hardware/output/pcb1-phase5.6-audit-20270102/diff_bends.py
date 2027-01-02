"""Match corners and identify replacement diagonals on the same pair of rays."""
import csv,math,cmath,collections
def rows(s):return list(csv.DictReader(open(s+'.csv')))
def xy(o):return complex(float(o['x_mm']),float(o['y_mm']))
def key(o):return o['net'],o['layer']
def matches(o,segs):
 x=xy(o)
 if o in moved:x+=2
 def check(p,q):
  return all(abs(z-x)>.001 and ((z-x)/cmath.rect(1,math.radians(float(o['angle'+u])))).real>0 and abs(((z-x)/cmath.rect(1,math.radians(float(o['angle'+u])))).imag)<.005 for z,u in [(p,'A'),(q,'B')])
 for h in segs:
  if key(o)!=key(h):continue
  p,q=[complex(float(h['x'+i]),float(h['y'+i])) for i in '12']
  if max(abs(p-x),abs(q-x))<.8 and abs(abs(p-x)-abs(q-x))<.01 and (check(p,q) or check(q,p)):return True
 return False
for a,b in [('old','in'),('in','after')]:
 sa,sb=[[o for o in rows(t+'-bends') if o['degree']=='2'] for t in (a,b)]
 moved=[o for o in sa if a=='old' and ((o['net']=='GND' and float(o['x_mm']) in [70.28264,90.55]) or (o['net']=='5V_LCD' and float(o['x_mm'])==88.875))]
 segs=rows(b+'-segments');count=collections.Counter()
 for o in sa:
  if any(key(o)==key(h) and abs(xy(o)+(2 if o in moved else 0)-xy(h))<.005 for h in sb):count['retained']+=1
  elif matches(o,segs):count['chamfered']+=1
  else:count['other']+=1;print('other',key(o),xy(o))
 print(a,b,count)

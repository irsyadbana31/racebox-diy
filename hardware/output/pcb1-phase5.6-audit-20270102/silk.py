from gerbonara import GerberFile
from zipfile import ZipFile
from shapely import union_all
from shapely.geometry import Polygon,box,Point
from shapely.ops import unary_union
import re,sys
z=ZipFile('Gerber_PCB1.zip')
def geom(l,how=None):
 s=z.read(next(n for n in z.namelist() if n.endswith(l))).decode()
 if how=='text':s=s.split('G04 Text End')[0]+'M02*'
 elif how:s=s.split('G04 Text Start')[0]+s.split('G04 Text End*')[1]
 for i,o in enumerate(GerberFile.from_string(s).objects):
  (x,y),(a,b)=o.bounding_box()
  if x>122 or a<110 or y>46 or b<23:continue
  for p in o.to_primitives():
   try:g=Polygon(p.to_arc_poly().approximate_arcs(.0005).outline).buffer(0)
   except ZeroDivisionError:g=box(x,y,a,b)
   yield i,g
mask=union_all([g for i,g in geom('GTS')]);out=union_all([g for i,g in geom('GTO','out')]);text=list(geom('GTO','text'))
def b(g):return [round(x,4) for x in g.bounds]
def report(group):
 g=union_all([h for i,h in group]);print(group[0][0],group[-1][0],b(g),'mask',round(mask.distance(g),5),round(mask.intersection(g).area,6),'outline',round(out.distance(g),4),round(out.intersection(g).area,6))
last=-10;group=[]
for i,g in text:
 if group and (i-last>1 or g.distance(group[-1][1])>1.3):
  report(group);group=[]
 group.append((i,g));last=i
report(group)
import json
holes=union_all([Point(p['X']*.0254,p['Y']*.0254).buffer(p['HoleDiameter']*.0127) for p in json.load(open('Via.json'))])
ranges={'C16':(577,618),'C25':(860,905),'TP1':(3197,3211),'D14':(4656,4673),'D15':(4674,4704),'D16':(4705,4741),'D17':(4742,4758),'D18':(4759,4801),'D19':(4802,4838)}
for ref,(s,t) in ranges.items():
 g=union_all([p for i,p in text if s<=i<=t]);others=union_all([p for i,p in text if i<s or i>t])
 vals=[round(g.distance(a),5) for a in (mask,out,holes,others)]
 print(ref,'mask, outline, via hole, other lettering (mm)',vals)
 assert not g.is_empty and min(vals)>0

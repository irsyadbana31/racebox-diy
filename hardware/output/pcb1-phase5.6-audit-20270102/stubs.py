from angles import *
out=[]
for h in lines:
 a,b=xy(h,'Start'),xy(h,'End');l=h['Layer'];n=h['Net']
 if abs(a-b)>=.5 or err(a-b)>=.5 or round(angle(a-b)/45)%2:continue
 for z in [a,b]:
  ref=next((r for p,j,r,m in pads if m==n and j in [l,12] and abs(z-p)<.12),None)
  if ref:
   out.append([n,l,ref,h['PrimitiveId'],round(abs(a-b),7)]);break
with open(sys.argv[2]+'-short-entries.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['net','layer','pad','id','length_mm']);w.writerows(sorted(out))
print(len(out))

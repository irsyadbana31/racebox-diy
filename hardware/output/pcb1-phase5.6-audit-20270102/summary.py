import csv,json,collections
for stage in ('old','in','after'):
 def data(kind):return list(csv.DictReader(open(stage+'-'+kind+'.csv')))
 b=data('bends');s=data('segments')
 print(stage)
 for l in ['1','15','16','2','all']:
  f=lambda o:l=='all' or o['layer']==l
  a=list(filter(f,s));d=list(filter(f,b))
  print(l,len(a),sum(int(r['off_grid']) for r in a),sum(r['degree']=='2' for r in d),sum(r['degree']!='2' for r in d))

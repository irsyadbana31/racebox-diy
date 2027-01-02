import json,csv
def get(k):
    return json.load(open(k+'.json'))
c=get('interface-contract')
parts={r['Designator']:r for r in csv.DictReader(open('design-bom.csv'))}
pads=get('Pad')
comp=[]
for item in get('Component'):
    ref=item['Designator']
    dnp=ref in c['board']['dnp_refs']
    if dnp and not ref.startswith(('FID','TP')):continue
    r=parts[ref]
    ps=[p for p in pads if p['PrimitiveId'].startswith(item['PrimitiveId'])]
    def extent(k):
        vals=[]
        for p in ps:
            if p['Pad'][0]=='POLYGON':
                vals.extend([a for a in p['Pad'][1] if isinstance(a,(int,float))][int(k=='Y')::2])
            else:
                radius=p['Pad'][1+((k=='Y')^(p['Rotation']%180==90))]/2
                vals.extend([p[k]-radius,p[k]+radius])
        return min(vals),max(vals)
    x,X=extent('X')
    y,Y=extent('Y')
    bounds=dict(minX=x,maxX=X,minY=y,maxY=Y)
    d=dict(ref=ref,primitiveId=item['PrimitiveId'],xMil=item['X'],yMil=item['Y'],layer='top',widthMil=X-x,heightMil=Y-y,boundsMil=bounds,rotationDeg=item['Rotation'],footprint=r['footprint'],value=r['value'])
    if dnp:d.update(dnp=True,role='fiducial' if ref.startswith('FID') else 'test_point')
    else:d.update(lcsc=r['lcsc'],mpn=r['mpn'])
    comp.append(d)
for p in pads:
    if p['PadNumber'].startswith('M3_'):
        comp.append(dict(ref=p['PadNumber'],primitiveId=p['PrimitiveId'],role='mounting_hole',dnp=True,layer='top',xMil=p['X'],yMil=p['Y'],widthMil=p['Hole'][1],heightMil=p['Hole'][1],rotationDeg=0,value='M3 NPTH'))
assert sum(not a.get('dnp') for a in comp)==146
keepouts=[dict(id=k['name'],xMil=k['min_x']/.0254,yMil=k['min_y']/.0254,widthMil=(k['max_x']-k['min_x'])/.0254,heightMil=(k['max_y']-k['min_y'])/.0254,layers=['L1','L15','L16','L2']) for k in c['keepouts_mm']]
print(json.dumps(dict(boardName='Board1',boardUuid='ca697d7c72870cf5',pcbUuid='e28c279a3001edce',widthMil=132/.0254,heightMil=68/.0254,layerCount=4,components=comp,tracks=[],vias=[],keepouts=keepouts),ensure_ascii=False))

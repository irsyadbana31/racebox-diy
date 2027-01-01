"""Measure the routed contour at the GKO tool centerline, including both G03 arcs."""
from math import hypot
from gerbonara import GerberFile
from shapely.geometry import LineString, Polygon, box
from zipfile import ZipFile
import json

def outline(z):
    edges=GerberFile.from_string(z.read('Gerber_BoardOutlineLayer.GKO').decode()).objects
    pts,arcs=[],[]
    for edge in edges:
        if not pts:
            pts.append((edge.x1,edge.y1))
        assert pts[-1]==(edge.x1,edge.y1)
        if hasattr(edge,'clockwise'):
            assert not edge.clockwise
            arcs.append((edge.center,hypot(edge.cx,edge.cy)))
            pts.extend((o.x2,o.y2) for o in edge.approximate(max_error=.00001))
        pts.append((edge.x2,edge.y2))
    board=Polygon(pts)
    assert pts[0]==pts[-1] and board.is_valid
    return board,arcs

if __name__=='__main__':
    contract=json.load(open('interface-contract.json'))
    ant=box(*contract['phase55']['antenna_review']['antenna_mm'])
    cut,=contract['board']['edge_cutouts_mm']
    x0,x1,y0,y1,r=[cut[k] for k in ('min_x','max_x','min_y','max_y','inside_corner_radius_mm')]
    assert (x0,x1,y0,y1)==(24.5,44.5,62.3,68) and 1.2<=r<=1.5
    with ZipFile('Gerber_PCB1.zip') as z:
        board,arcs=outline(z)
    print('Measured contour bounds mm',board.bounds)
    assert all(abs(a-b)<.0002 for a,b in zip(board.bounds,(0,0,132,68)))
    print('GKO arc centers and radii mm',arcs)
    assert len(arcs)==2
    for ((x,y),rad),xc in zip(arcs,(x0+r,x1-r)):
        assert max(abs(x-xc),abs(y-y0-r),abs(rad-r))<.00002
    for line in ([(x0,y1),(x0,y0+r)],[(x0+r,y0),(x1-r,y0)],[(x1,y0+r),(x1,y1)]):
        assert board.boundary.buffer(.00002).covers(LineString(line))
    print('Antenna FR-4 intersection mm²',board.intersection(ant).area)
    print('Antenna minimum distance to FR-4 mm',round(ant.distance(board),6))
    print('Antenna tip beyond carrier envelope mm',round(ant.bounds[3]-board.bounds[3],6))
    assert ant.disjoint(board)
    with ZipFile('../pcb1-phase5.5-resume-20270102/Gerber_PCB1.zip') as z:
        before,_=outline(z)
    removed=before.difference(board)
    print('Before FR-4 intersection mm²',before.intersection(ant).area)
    print('Removed area mm²',round(removed.area,5),'bounds mm',removed.bounds)
    assert board.difference(before).area<1e-8 and removed.difference(box(x0,y0,x1,y1+.0002)).area<1e-8

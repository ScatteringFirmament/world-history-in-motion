import sys; sys.path.insert(0,__import__('os').environ.get('WHM_WORK','work')+'/ter')
from dl import *
import shapefile,shapely.geometry as g,shapely
from shapely.strtree import STRtree
P=[]
for n in('ne_10m_land','ne_10m_minor_islands'):
    for s in shapefile.Reader(__import__('os').environ.get('WHM_WORK','work')+f'/ter/ne/{n}/{n}.shp').shapes():
        q=g.shape(s.__geo_interface__); P+=list(q.geoms) if q.geom_type=='MultiPolygon' else [q]
P=[p if p.is_valid else p.buffer(0) for p in P]; T=STRtree(P)
def lat(y,z): return math.degrees(math.atan(math.sinh(math.pi*(1-2*y/2**z))))
def land(z):
    o=[]
    for x in range(2**z):
        for y in range(2**z):
            b=g.box(x/2**z*360-180,lat(y+1,z),(x+1)/2**z*360-180,lat(y,z))
            if -58<b.centroid.y<78 and len(T.query(b,predicate='intersects')): o.append((z,x,y))
    return o
if __name__=='__main__':
    J=land(6); print('z6 land',len(J)); k=set(J)
    J+= [(6,x+dx,y+dy) for _,x,y in J for dx in(-1,0,1) for dy in(-1,0,1) if 0<=x+dx<64 and 0<=y+dy<64]
    run(J)
    E=[j for j in land(7) if j in set(box(7,-13,27,52,63))]; print('z7',len(E)); run(E)

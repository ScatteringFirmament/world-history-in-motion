import pickle,shapely,json,shapefile
from shapely import wkb
import shapely.geometry as g
D=__import__('os').environ.get('WHM_WORK','work')+'/ter/'
L=[(a,wkb.loads(b)) for a,b in pickle.load(open(D+'gs/sg.pkl','rb'))]
def polys(u): return list(u.geoms) if hasattr(u,'geoms') else [u]
P=[p for a,u in L if a==1 for p in polys(u) if p.geom_type=='Polygon']
isl=max((p for p in P if p.contains(g.Point(103.8,1.36))),key=lambda p:p.area)
ub=[p for p in P if p.contains(g.Point(103.96,1.41))][:1]
R=lambda r,n:[[round(x,n),round(y,n)] for x,y in r.coords]
sm=lambda p,t:p.buffer(t).buffer(-2*t).buffer(t).simplify(t/5)
isl=sm(isl,.0012); 
U=[]
for s in shapefile.Reader(D+'ne/ne_10m_admin_1_states_provinces/ne_10m_admin_1_states_provinces.shp',encoding='utf-8').iterShapeRecords():
    r=s.record.as_dict()
    if r.get('adm0_a3') not in('MYS','SGP'): continue
    q=g.shape(s.shape.__geo_interface__).buffer(0)
    if q.centroid.x>105: continue
    U.append(q.buffer(.004))
m=shapely.unary_union(U).buffer(-.004).simplify(.008); M=sorted(polys(m),key=lambda p:-p.area); M=[p for p in M if p.area>.02]
o={'island':[R(isl.exterior,5)]+[R(p.exterior,5) for p in ub],'malaya':[R(p.exterior,3) for p in M]}
open(__import__('os').environ.get('WHM_WORK','work')+'/app/data/areas.js','w').write('// 控制区底图：island=新加坡岛（填海前，GSHHG），malaya=英属马来亚（Natural Earth）\nwindow.AREAS='+json.dumps(o,separators=(',',':'))+';\n'); print({k:[len(r) for r in v] for k,v in o.items()}, [round(p.area,2) for p in M])

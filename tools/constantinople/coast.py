# 1453 年前后的海岸：现代海岸去掉填海和码头
import pickle,shapely,shapely.geometry as g,json,numpy as np
from shapely.ops import unary_union
W=pickle.load(open('water.pkl','rb')); I=pickle.load(open('infra.pkl','rb'))
sea=unary_union([q for s,c,n,q in W if c=='ocean' and q.geom_type.endswith('Polygon')])
box=g.box(28.70,40.86,29.30,41.24); K=1/np.cos(np.radians(41.03))
A=lambda q,f:shapely.affinity.scale(q,f,1,origin=(28.97,41.03)); import shapely.affinity
seawall=[(28.9212,40.9886),(28.9253,40.9908),(28.9285,40.9945),(28.9318,40.9966),(28.9326,40.9992),(28.9352,41.0006),(28.9385,41.0019),(28.9398,41.0028),(28.9440,41.0040),(28.9500,41.0042),(28.9560,41.0036),(28.9640,41.0030),(28.9700,41.0022),(28.9758,41.0021),(28.9800,41.0022),(28.9830,41.0040),(28.9848,41.0054),(28.9867,41.0085),(28.9879,41.0125),(28.9880,41.0155),(28.9868,41.0178)]
cut=g.Polygon(seawall+[(28.995,41.018),(28.995,40.975),(28.9212,40.975)])          # 城南海墙以外都是海
asia=g.Polygon([(29.000,41.0205),(29.0077,41.0200),(29.0097,41.0170),(29.0108,41.0120),(29.0125,41.0060),(29.0150,41.0010),(29.0178,40.9975),(29.012,40.990),(28.995,40.990),(28.995,41.0205)])
fill=g.Polygon([(28.845,40.985),(28.86,40.9735),(28.868,40.9728),(28.876,40.9722),(28.886,40.9775),(28.892,40.983)])
s=unary_union([sea.difference(fill),cut,asia]); s=s.difference(g.Polygon([(28.9860,41.0178)]+seawall[::-1][1:]+[(28.93,41.01),(28.96,41.015)]).buffer(0)) if 0 else s
land=box.difference(s); L=A(land,1/K); r=.0011; L=L.buffer(-r*.55).buffer(r*1.2).buffer(-r*.65); land=A(L,K).intersection(box)
w=box.difference(land); w=max(w.geoms,key=lambda p:p.area) if hasattr(w,'geoms') else w; land=box.difference(w)   # 只留连通的大海
land=g.MultiPolygon([p for p in (land.geoms if hasattr(land,'geoms') else [land]) if p.area>2e-6])
land=g.MultiPolygon([g.Polygon(p.exterior,[h for h in p.interiors if g.Polygon(h).area>3e-6]) for p in land.geoms]).simplify(.00006)
wall=[(28.9209,40.9886),(28.9204,40.9896),(28.9219,40.9915),(28.9227,40.9925),(28.9221,40.9942),(28.9213,40.9970),(28.9205,41.0000),(28.9212,41.0030),(28.9218,41.0062),(28.9227,41.0085),(28.9225,41.0110),(28.9222,41.0141),(28.9230,41.0166),(28.9246,41.0195),(28.9265,41.0218),(28.9292,41.0243),(28.9315,41.0265),(28.9342,41.0288),(28.9356,41.0306),(28.9363,41.0314),(28.9396,41.0331),(28.9402,41.0341),(28.9391,41.0347),(28.9393,41.0375),(28.9408,41.0388),(28.9414,41.0398),(28.9430,41.0399)]
city=g.Polygon(wall+[(28.952,41.040),(28.99,41.020),(28.995,41.0),(28.95,40.985)]).intersection(land)
city=max(city.geoms,key=lambda p:p.area) if hasattr(city,'geoms') else city
rd=lambda c:[[round(x,5),round(y,5)] for x,y in c]
json.dump(dict(land=[[rd(p.exterior.coords)]+[rd(h.coords) for h in p.interiors] for p in land.geoms],city=rd(city.exterior.coords),wall=rd(wall),seawall=rd(seawall)),open('con.json','w'),separators=(',',':'))
print(len(land.geoms),sum(len(p.exterior.coords) for p in land.geoms),city.area)

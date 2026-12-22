import shapefile,json,math,shapely.geometry as g,shapely
D=__import__('os').environ.get('WHM_WORK','work')+'/ter/ne/'; O=__import__('os').environ.get('WHM_WORK','work')+'/app/data/'
R=lambda c,n=3:[[round(x,n),round(y,n)] for x,y in c]
F=[]
for s in shapefile.Reader(D+'ne_10m_rivers_lake_centerlines/ne_10m_rivers_lake_centerlines.shp',encoding='utf-8').iterShapeRecords():
    r=s.record
    if r['scalerank']>7 or 'Lake' in str(r['featurecla']) : continue
    q=g.shape(s.shape.__geo_interface__).simplify(.012)
    for l in (q.geoms if hasattr(q,'geoms') else [q]): F.append({'type':'Feature','properties':{'r':int(r['scalerank'])},'geometry':{'type':'LineString','coordinates':R(l.coords)}})
json.dump({'type':'FeatureCollection','features':F},open(O+'rivers.json','w'),separators=(',',':')); print('rivers',len(F))
import os
A=[];
for s in shapefile.Reader(D+'ne_10m_admin_1_states_provinces/ne_10m_admin_1_states_provinces.shp',encoding='utf-8').iterShapeRecords():
    r=s.record.as_dict(); 
    if s.shape.shapeType==0 or not s.shape.points: continue
    q=g.shape(s.shape.__geo_interface__); q=q if q.is_valid else q.buffer(0); A.append((q,r))
fs=[{'type':'Feature','properties':{'z':(r.get('name_zh') or '')[:14],'e':(r.get('name_en') or r.get('name') or '')[:26]},'geometry':q.__geo_interface__} for q,r in A]
json.dump({'type':'FeatureCollection','features':fs},open(__import__('os').environ.get('WHM_WORK','work')+'/bld/adm.geojson','w')); print('adm',len(fs), [k for k in A[0][1] if 'zh' in k or k=='name_en'])

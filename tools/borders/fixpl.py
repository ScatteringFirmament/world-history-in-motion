ROOT=__import__('os').environ.get('WHM_WORK','work')+'/'
# 1946–1952 年：Cliopatria 把波兰算进苏联。用 1953 年的波兰国界补回去，并从苏联里挖掉
import json
from shapely.geometry import shape,mapping
from shapely.validation import make_valid
P=(ROOT+'bld/pol.geojson')
L=open(P).read().split('\n'); pl=None
for l in L:
    if '"n":"Republic of Poland"' in l[:200]: f=json.loads(l.rstrip(',')); pl=f; print('波兰',f['properties'])
assert pl; G=make_valid(shape(pl['geometry'])); n=0; out=[]
for l in L:
    if '"n":"Union of Soviet Socialist Republics"' in l[:200]:
        f=json.loads(l.rstrip(',')); p=f['properties']
        if p['f']>=1945 and p['t']<=1952:
            g=make_valid(shape(f['geometry'])); a=g.intersection(G).area/G.area; print(p['f'],p['t'],'含波兰 %.0f%%'%(a*100))
            if a>.5:
                d=g.difference(G.buffer(0.02)); d=d if d.geom_type in('Polygon','MultiPolygon') else __import__('shapely').union_all([x for x in d.geoms if 'Polygon' in x.geom_type])
                f['geometry']=mapping(d); n+=1; l=json.dumps(f,ensure_ascii=False,separators=(',',':'))+(',' if l.endswith(',') else '')
    elif '"n":"Republic of Poland"' in l[:200]:
        f=json.loads(l.rstrip(',')); f['properties']['f']=min(f['properties']['f'],1946) if f['properties']['f']==pl['properties']['f'] else f['properties']['f']; l=json.dumps(f,ensure_ascii=False,separators=(',',':'))+(',' if l.endswith(',') else '')
    out.append(l)
open(P,'w').write('\n'.join(out)); print('改了',n)

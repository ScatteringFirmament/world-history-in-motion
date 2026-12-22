exec(open('fetch_index.py').read().split("t=time.time()")[0])
import shapely,shapely.wkb,pickle
R=json.load(open('hits.json')); box=shapely.box(*BB); out=[]
def rd(j):
    a,g=j; f=pq.ParquetFile(H(*a)); T=f.read_row_group(g,columns=['geometry','subtype','class','names','bbox']).to_pylist(); o=[]
    for r in T:
        b=r['bbox']
        if b['xmin']<=BB[2] and b['xmax']>=BB[0] and b['ymin']<=BB[3] and b['ymax']>=BB[1]:
            q=shapely.wkb.loads(r['geometry'])
            if q.intersects(box): o.append((r['subtype'],r['class'],(r['names'] or {}).get('primary'),shapely.make_valid(q).intersection(box)))
    return o
with ThreadPoolExecutor(6) as p:
    for o in p.map(rd,[(a,g) for a,h in R for g,_,_ in h]): out+=o
pickle.dump(out,open('water.pkl','wb')); from collections import Counter
print(Counter((s,c,q.geom_type) for s,c,n,q in out).most_common(25))

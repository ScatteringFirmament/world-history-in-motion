import sys,io,urllib.request,time,pyarrow.parquet as pq,pyarrow as pa,re,json
from concurrent.futures import ThreadPoolExecutor
B='https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/'; BB=(28.70,40.86,29.30,41.24)
keys=[l.split() for l in open('keys.txt')]
class H(io.RawIOBase):
    def __init__(s,k,n): s.u=B+k; s.n=int(n); s.p=0
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s,o,w=0): s.p=o if w==0 else s.p+o if w==1 else s.n+o; return s.p
    def read(s,k=-1):
        if k<0: k=s.n-s.p
        if k==0: return b''
        for t in range(4):
            try: d=urllib.request.urlopen(urllib.request.Request(s.u,headers={'Range':f'bytes={s.p}-{min(s.n,s.p+k)-1}'}),timeout=40).read(); break
            except Exception as e:
                if t==3: raise
                time.sleep(1)
        s.p+=len(d); return d
    def readinto(s,b): d=s.read(len(b)); b[:len(d)]=d; return len(d)
def meta(a):
    f=pq.ParquetFile(H(*a)); m=f.metadata; hit=[]
    n={m.schema.column(i).path:i for i in range(m.num_columns)}
    for g in range(m.num_row_groups):
        r=m.row_group(g); s=lambda c:r.column(n['bbox.'+c]).statistics
        if s('xmin').min<=BB[2] and s('xmax').max>=BB[0] and s('ymin').min<=BB[3] and s('ymax').max>=BB[1]: hit.append((g,r.num_rows,r.total_byte_size))
    return a,hit
t=time.time()
with ThreadPoolExecutor(12) as p: R=[x for x in p.map(meta,keys) if x[1]]
for a,h in R: print(a[0][-60:-20],h[:6],len(h))
json.dump(R,open('hits.json','w')); print(round(time.time()-t),'s')

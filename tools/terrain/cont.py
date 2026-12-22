import sys; sys.path.insert(0,__import__('os').environ.get('WHM_WORK','work')+'/ter')
from rl import *; from patch import V,geom,bbox,D as _D; import json
from skimage.measure import find_contours,approximate_polygon
from multiprocessing import Pool
O=__import__('os').environ.get('WHM_WORK','work')+'/app/data/con/'
def cont(E,S,x0,y0,st,levels,major,tol,mn,m=None,nd=4):
    F=[]
    for lv in levels:
        for c in find_contours(E,lv):
            if len(c)<mn: continue
            if m is not None:
                q=m[np.clip(c[:,0].astype(int),0,m.shape[0]-1),np.clip(c[:,1].astype(int),0,m.shape[1]-1)]
                if q.mean()<.6: continue
            c=approximate_polygon(c,tol); 
            if len(c)<3: continue
            X=(c[:,1]+.5)*st+x0; Y=(c[:,0]+.5)*st+y0; lo=X/S*360-180; la=np.degrees(np.arctan(np.sinh(np.pi*(1-2*Y/S))))
            F.append({'type':'Feature','properties':{'m':int(round(lv/major)*major==lv)},'geometry':{'type':'LineString','coordinates':[[round(float(a),nd),round(float(b),nd)] for a,b in zip(lo,la)]}})
    return F
def one(k):
    S,x0,y0,w,h=geom(k); Z=math.log2(S/512); d=min(14,max(1,int(round(Z+.9)))); st=4; E=dem(S/st,x0/st,y0/st,w//st,h//st,max(1,d-2)); E=G(E,1.1)
    hi=np.percentile(E[E>0],98.5) if (E>0).any() else 10; lo=max(0,np.percentile(E[E>0],2)) if (E>0).any() else 0; r=max(hi-lo,20); iv=next(q for q in(5,10,20,25,50,100,200,250,500,1000) if r/q<=17); lv=[q*iv for q in range(max(1,int(lo//iv)),int(E.max()//iv)+1)][:40]
    F=cont(E,S,x0,y0,st,lv,iv*5,.35,14,None,5 if Z>9 else 4); p=O+k+'.json'; json.dump({'type':'FeatureCollection','features':F},open(p,'w'),separators=(',',':')); return k,iv,len(F),os.path.getsize(p)>>10
def world():
    S=8192; E=dem(S,0,1400,8192,4400,5); F=cont(G(E,1),S,0,1400,1,[500,1000,2000,3000,4000,5000],1000,.6,26,None,2); p=O+'world.json'; json.dump({'type':'FeatureCollection','features':F},open(p,'w'),separators=(',',':')); return 'world',0,len(F),os.path.getsize(p)>>10
def run(k): return world() if k=='world' else one(k)
if __name__=='__main__':
    with Pool(4) as p: R=p.map(run,['world']+list(V),chunksize=1)
    print(R[0],'合计',sum(r[3] for r in R)>>10,'MB'); print(*[f'{r[0]}:{r[1]}m/{r[3]}K' for r in R[1:]])

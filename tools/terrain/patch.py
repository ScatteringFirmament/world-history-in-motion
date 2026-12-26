ROOT=__import__('os').environ.get('WHM_WORK','work')+'/'
import sys; sys.path.insert(0,(ROOT+'ter'))
from rl import *; import json,time,pickle,shapely,shapely.wkb
from concurrent.futures import ThreadPoolExecutor
from dl import run,box
C=(ROOT+'con/'); O=(ROOT+'app/ter/p/'); os.makedirs(O,exist_ok=True)
V=json.load(open(D+'views.json')); FW,FH=760.,700.; Q=1.75; OUT=(1640,1060)      # 适配框、每 CSS 像素的取样、铺满窗口的范围
def geom(k):
    w,s,e,n=V[k]; a=px(np.array([[w,n],[e,s]],float),1.); sx=(a[1,0]-a[0,0]); sy=a[1,1]-a[0,1]; S=min(FW/sx,FH/sy); cx,cy=a.mean(0)*S
    x0,y0=cx-(290+383)-20,cy-(136+357)-0; S2=S*Q; return S2,int(x0*Q),int(y0*Q),int(OUT[0]*Q),int(OUT[1]*Q)
def bbox(k): S,x0,y0,w,h=geom(k); lon,lat=ll(S,x0,y0,w,h); return lon[0],lat[-1],lon[-1],lat[0]
def idx():
    f=C+'idx.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    src=open(C+'ov.py').read().split("t=time.time()")[0].replace("open('keys.txt')",f"open('{C}keys.txt')"); ns={}; exec(src,ns); pq=ns['pq']
    def m(a):
        md=pq.ParquetFile(ns['H'](*a)).metadata; n={md.schema.column(i).path:i for i in range(md.num_columns)}; o=[]
        for g in range(md.num_row_groups):
            s=lambda c:md.row_group(g).column(n['bbox.'+c]).statistics
            o.append((a,g,s('xmin').min,s('ymin').min,s('xmax').max,s('ymax').max))
        return o
    with ThreadPoolExecutor(12) as p: R=[x for r in p.map(m,ns['keys']) for x in r]
    pickle.dump(R,open(f,'wb')); return R
def water(k):
    f=D+f'w_{k}.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    src=open(C+'ov.py').read().split("t=time.time()")[0].replace("open('keys.txt')",f"open('{C}keys.txt')"); ns={}; exec(src,ns); pq=ns['pq']; B=bbox(k); bx=shapely.box(*B)
    J=[(a,g) for a,g,x0,y0,x1,y1 in idx() if x0<=B[2] and x1>=B[0] and y0<=B[3] and y1>=B[1]]
    def rd(j):
        a,g=j; T=pq.ParquetFile(ns['H'](*a)).read_row_group(g,columns=['geometry','subtype','class','bbox']); st=T['subtype'].to_pylist(); bb=T['bbox'].to_pylist(); cl=T['class'].to_pylist(); o=[]
        for i,b in enumerate(bb):
            if st[i] in('ocean','river','lake','stream') and b['xmin']<=B[2] and b['xmax']>=B[0] and b['ymin']<=B[3] and b['ymax']>=B[1]: o.append((st[i],cl[i],shapely.wkb.loads(T['geometry'][i].as_py())))
        return o
    with ThreadPoolExecutor(8) as p: R=[x for r in p.map(rd,J) for x in r]
    pickle.dump(R,open(f,'wb')); return R
def draw(k,S,x0,y0,w,h,R):
    BIG=S/512>2**9; m=np.full((h,w),255,np.uint8); ln=np.zeros((h,w),np.uint8); A=S/360*S/360
    def P(c): return np.clip(np.round((px(np.asarray(c)[:,:2],S)-[x0,y0]-.5)*16),-4e6,4e6).astype(np.int32)
    for st,cl,g in R:
        for q in (g.geoms if hasattr(g,'geoms') else [g]):
            if q.geom_type=='Polygon':
                if st=='lake' and q.area*A<60: continue
                t=np.zeros((h,w),np.uint8) if len(q.interiors) else None
                if t is None: cv2.fillPoly(m,[P(q.exterior.coords)],0,cv2.LINE_AA,4)
                else:
                    cv2.fillPoly(t,[P(q.exterior.coords)],255,cv2.LINE_AA,4)
                    for i in q.interiors: cv2.fillPoly(t,[P(i.coords)],0,cv2.LINE_AA,4)
                    m=np.minimum(m,255-t)
            elif q.geom_type=='LineString':
                L=q.length*S/360
                if st=='river' and (L>4 if BIG else L>95): cv2.polylines(ln,[P(q.coords)],False,235 if BIG else 200,3 if BIG else 2,cv2.LINE_AA,4)
                elif st=='stream' and BIG and L>30: cv2.polylines(ln,[P(q.coords)],False,120,1,cv2.LINE_AA,4)
    return m,ln
def make(k):
    t=time.time(); S,x0,y0,w,h=geom(k); Z=math.log2(S/512); d=min(14,max(1,int(round(Z+.9)))); B=bbox(k); mpp=40075016/S*math.cos(math.radians((B[1]+B[3])/2))
    J=box(d,B[0]-360/2**d,max(-85,B[1]-200/2**d),min(180,B[2]+360/2**d),min(85,B[3]+200/2**d)); run(J,lim=40)
    if B[2]>180: run([(d,x%2**d,y) for _,x,y in box(d,B[0],B[1],179.9,B[3])]+box(d,-180,B[1],B[2]-360+1,B[3]),lim=40)
    E=dem(S,x0-24,y0-24,w+48,h+48,d); fine=Z>7.2
    if k=='constantinople':
        J=json.load(open(C+'con.json')); m=np.zeros((h,w),np.uint8); q=lambda c:np.round((px(np.array(c),S)-[x0,y0]-.5)*16).astype(np.int32); ln=None
        for p in J['land']: cv2.fillPoly(m,[q(p[0])],255,cv2.LINE_AA,4); [cv2.fillPoly(m,[q(i)],0,cv2.LINE_AA,4) for i in p[1:]]
    elif k=='singapore':      # 填海以前的海岸（GSHHG，约 1:25 万），柔佛海峡西段按河口补细
        m=np.zeros((h,w),np.uint8); q=lambda c:np.round((px(np.asarray(c)[:,:2],S)-[x0,y0]-.5)*16).astype(np.int32)
        for lev,b in sorted(pickle.load(open(D+'gs/sg.pkl','rb')),key=lambda a:a[0]):
            u=shapely.wkb.loads(b)
            for v in (u.geoms if hasattr(u,'geoms') else [u]):
                if v.geom_type=='Polygon': cv2.fillPoly(m,[q(v.exterior.coords)],255 if lev%2 else 0,cv2.LINE_AA,4)
        m=cv2.GaussianBlur(m,(0,0),5); m=np.clip((m.astype(np.float32)-128)*3+128,0,255).astype(np.uint8); R=water(k); ln=np.zeros((h,w),np.uint8)
        for st,cl,g in R:
            c=g.centroid
            if st=='lake' and ((103.808<c.x<103.838 and 1.338<c.y<1.356) or (103.812<c.x<103.836 and 1.363<c.y<1.378) or (103.788<c.x<103.815 and 1.392<c.y<1.412)) and g.area*(S/360)**2>300:
                for v in (g.geoms if hasattr(g,'geoms') else [g]): cv2.fillPoly(ln,[q(v.exterior.coords)],255,cv2.LINE_AA,4)
    elif fine: m,ln=draw(k,S,x0,y0,w,h,water(k))
    else: m,ln=mask(S,x0,y0,w,h),None
    # 夸张系数：按起伏自适应
    L=np.maximum(E[24:-24,24:-24],-5); gy,gx=np.gradient(G(L,2)); sl=np.sqrt(gx*gx+gy*gy)/mpp; sl=np.percentile(sl[m>128],80) if (m>128).any() else .05; ex=float(np.clip((.50 if Z>9 else .36)/max(sl,1e-4),1.1,26)); ex=1.1+(ex-1.1)*.33 if Z>10.4 and ex>4 else ex   # 平原战场别画成山地
    if k=='berlin2': ex=min(ex,1.6); E=G(E,6)
    if k=='stalcity': ex*=.45
    if k in('mayo1810','caseros1852','montesquieu1748','douglass1852'): ex*=.3; E=G(E,5)   # 平原：潘帕斯草原、波尔多、罗切斯特一带
    if k=='lascasas1550': ex*=.5; E=G(E,2)
    if k=='leningrad1943': ex*=.3; E=G(E,5)   # 涅瓦河口以东是沼泽，锡尼亚维诺高地只有五十米
    if k=='leningrad1941': ex*=.6; E=G(E,2)
    if k=='purge1937': ex*=.1; E=G(E,14)
    if k=='winterpalace': ex*=.4; E=G(E,6)   # 涅瓦河口的沼泽地
    if k=='chapul2': ex=1.0; E=G(E,9)   # 墨西哥城市区的高程噪声大
    if m.min()<128 and fine:      # 近海没有水深数据，按离岸远近给深浅
        dist=cv2.distanceTransform((m<128).astype(np.uint8),cv2.DIST_L2,5); dist=np.pad(dist,24,mode='edge'); E=np.where(np.pad(m,24,mode='edge')<128,np.minimum(np.minimum(E,-1),-2-1500*(1-np.exp(-dist/520))),np.maximum(E,0 if B[1]<30 else -6))
    l,s,_=render(S,x0,y0,w,h,d,ex,m=m,E=E,detail=1.0 if mpp<60 else .9,flat=fine)
    if ln is not None: a=(ln/255.*.85)[...,None]; l=(l*(1-a)+np.array([104,152,170])*a).astype(np.uint8)
    # 四边羽化
    e=int(60*Q); r=np.minimum(np.arange(w),np.arange(w)[::-1])/e; c=np.minimum(np.arange(h),np.arange(h)[::-1])/e; f=np.clip(np.minimum(r[None],c[:,None]),0,1); f=f*f*(3-2*f)
    cv2.imwrite(O+k+'_l.webp',np.dstack([l[...,::-1],(f*255).astype(np.uint8)]),[cv2.IMWRITE_WEBP_QUALITY,76]); sz=os.path.getsize(O+k+'_l.webp')
    if m.min()<128: cv2.imwrite(O+k+'_s.webp',np.dstack([s[...,::-1],(f*(255-m)).astype(np.uint8)]),[cv2.IMWRITE_WEBP_QUALITY,74]); sz+=os.path.getsize(O+k+'_s.webp')
    elif os.path.exists(O+k+'_s.webp'): os.remove(O+k+'_s.webp')
    json.dump(dict(b=[round(v,5) for v in B],z=round(Z-math.log2(Q),3),s=int(m.min()<128)),open(D+f'm_{k}.json','w'))
    return k,w,h,'Z%.1f d%d ex%.1f mpp%.0f'%(Z,d,ex,mpp),sz>>10,'KB',round(time.time()-t,1),'s'
if __name__=='__main__':
    from multiprocessing import Pool
    K=sys.argv[1:]; idx()
    with Pool(3) as p:
        for r in p.imap_unordered(make,K): print(*r,flush=True)

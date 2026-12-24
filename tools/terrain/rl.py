ROOT=__import__('os').environ.get('WHM_WORK','work')+'/'
# 地形渲染：墨卡托像素空间，任意缩放级。底色取 Natural Earth II（无人类影响的自然植被），明暗由高程算
import math,os,glob,numpy as np,cv2,functools,shapefile
import tifffile
D=(ROOT+'ter/')
TIF=D+'ne/NE2_HR_LC/NE2_HR_LC.tif'; W0=21600
if os.path.exists(TIF): LC=tifffile.memmap(TIF)
else:   # 没有原始大图时，用随仓库带的半尺寸底色图
    from PIL import Image; Image.MAX_IMAGE_PIXELS=None; LC=None
    if not os.path.exists(D+'lc2.npy'): np.save(D+'lc2.npy',np.asarray(Image.open(D+'lc2.webp').convert('RGB')))
cv2.setNumThreads(1)
LV=[LC if LC is not None else np.load(D+'lc2.npy',mmap_mode='r')]
for q in(2,4,8,16):
    f=D+f'lc{q}.npy'
    if not os.path.exists(f): _b=np.asarray(LV[0]); np.save(f,cv2.resize(_b,(W0//q,W0//2//q),interpolation=cv2.INTER_AREA))
    LV.append(np.load(f,mmap_mode='r'))
@functools.lru_cache(maxsize=900)
def tile(z,x,y):
    p=f'{D}t/{z}_{x}_{y}.png'
    if not os.path.exists(p): return None
    a=cv2.imread(p)
    return None if a is None else (a[...,2]*256.+a[...,1]+a[...,0]/256.-32768).astype(np.float32)
def mosaic(z,x0,y0,x1,y1):
    """瓦片号范围（含）；缺的用上一级放大"""
    n=2**z; M=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):
            yy=min(n-1,max(0,y)); xx=x%n; t=tile(z,xx,yy); k=0
            if t is None:
                zz,ax,ay=z,xx,yy; ox=oy=0
                while t is None and zz>0:
                    zz-=1; k+=1; t=tile(zz,ax>>k,ay>>k)
                m=2**k; s=256//m; ox=(ax%m)*s; oy=(ay%m)*s
                if s>=4:
                    pad=t[max(0,oy-1):oy+s+1,max(0,ox-1):ox+s+1]; t=cv2.resize(t[oy:oy+s,ox:ox+s],(256,256),interpolation=cv2.INTER_CUBIC)
                else: t=np.full((256,256),t[oy,ox],np.float32)
            M[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=t
    return M
def dem(S,x0,y0,w,h,d):
    """S=世界边长（像素）。返回 (h,w) 高程"""
    k=256*2**d/S; ax,ay=x0*k,y0*k; bx,by=(x0+w)*k,(y0+h)*k; tx0,ty0,tx1,ty1=int(ax//256)-1,int(ay//256)-1,int(bx//256)+1,int(by//256)+1
    M=mosaic(d,tx0,ty0,tx1,ty1); X=((np.arange(w)+.5+x0)*k-.5-tx0*256).astype(np.float32); Y=((np.arange(h)+.5+y0)*k-.5-ty0*256).astype(np.float32)
    if k>1.5: M=cv2.GaussianBlur(M,(0,0),k*.45)
    return cv2.remap(M,*np.meshgrid(X,Y),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def ll(S,x0,y0,w,h):
    lon=(np.arange(w)+.5+x0)/S*360-180; lat=np.degrees(np.arctan(np.sinh(np.pi*(1-2*(np.arange(h)+.5+y0)/S)))); return lon,lat
def cover(lon,lat):
    f=abs(lon[1]-lon[0])/360*W0; LC_=LV[min(4,max(0,int(math.log2(max(1,f)))))]; H,W=LC_.shape[:2]; u=(lon+180)/360*W-.5; v=(90-lat)/180*H-.5; a,b=int(math.floor(v.min()))-3,int(math.ceil(v.max()))+4; c0,c1=int(math.floor(u.min()))-3,int(math.ceil(u.max()))+4
    a_,b_=max(0,a),min(H,b); cols=np.arange(c0,c1)%W; q=np.asarray(LC_[a_:b_])[:,cols].astype(np.float32); f=(u[1]-u[0])
    if f>1.3: q=cv2.GaussianBlur(q,(0,0),f*.5)
    return cv2.remap(q,*np.meshgrid((u-c0).astype(np.float32),(v-a_).astype(np.float32)),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def shade(e,k,az=((315,.6),(270,.2),(0,.2)),alt=.69):
    gy,gx=np.gradient(e*k); s=1/np.sqrt(1+gx*gx+gy*gy); o=0
    for a,w in az: a=math.radians(a); o=o+w*np.clip((-gx*math.sin(a)*.72+gy*math.cos(a)*.72+alt)*s,0,1)
    return o/alt
def ramp(v,st):
    p=[q[0] for q in st]; return np.stack([np.interp(v,p,[q[1][i] for q in st]) for i in range(3)],-1).astype(np.float32)
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s) if s>0 else a
_P={}
def polys(name):
    if name not in _P:
        o=[]
        for sr in shapefile.Reader(D+f'ne/{name}/{name}.shp',encoding='utf-8').iterShapeRecords():
            s=sr.shape
            if 'lakes' in name and 'reservoir' in str(sr.record['featurecla']).lower(): continue   # 水库是现代的
            pts=np.array(s.points); pr=list(s.parts)+[len(pts)]
            for i in range(len(pr)-1):
                r=pts[pr[i]:pr[i+1]]; ar=np.sum((np.roll(r[:,0],-1)-r[:,0])*(np.roll(r[:,1],-1)+r[:,1])); o.append((r.min(0),r.max(0),r,ar>0))
        _P[name]=o
    return _P[name]
def px(r,S): la=np.clip(r[:,1],-85.05,85.05); return np.column_stack([(r[:,0]+180)/360*S,(1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*S])
def mask(S,x0,y0,w,h):
    lon,lat=ll(S,x0-2,y0-2,w+4,h+4); lo=np.array([lon[0],lat[-1]]); hi=np.array([lon[-1],lat[0]]); m=np.zeros((h,w),np.uint8)
    def fill(name,v,hole):
        R=[(r,o) for a,b,r,o in polys(name) if (a<=hi).all() and (b>=lo).all()]
        for want in(True,False):
            for r,o in R:
                if o!=want: continue
                q=np.round((px(r,S)-[x0,y0]-.5)*16).astype(np.int64); q=np.clip(q,-3000000,3000000).astype(np.int32); cv2.fillPoly(m,[q],v if o else hole,cv2.LINE_AA,4)
    fill('ne_10m_land',255,0); fill('ne_10m_minor_islands',255,0); fill('ne_10m_lakes',0,255); return m
SEA=[(-9000,(20,46,70)),(-6000,(28,64,92)),(-4500,(38,82,110)),(-3000,(52,102,128)),(-1500,(72,126,148)),(-400,(96,150,168)),(-120,(122,172,184)),(0,(148,192,198))]
def render(S,x0,y0,w,h,d,ex,m=None,detail=1.,E=None,flat=False):
    P=24; mpp=40075016/S; own=E is None; E=dem(S,x0-P,y0-P,w+2*P,h+2*P,d) if own else E; lon,lat=ll(S,x0-P,y0-P,w+2*P,h+2*P)
    if own and lon[0]<56 and lon[-1]>46 and lat[0]>36 and lat[-1]<48:      # 里海的水深数据是大方块，抹平
        q=((lon[None]>46)&(lon[None]<55.5)&(lat[:,None]>36)&(lat[:,None]<47.8)&(E<-20)); sg=max(2.,.28/(360/S)); B_=G(np.where(q,E,-28).astype(np.float32),min(sg,60)); E=np.where(q,B_,E).astype(np.float32)
    mp=mpp*np.cos(np.radians(lat))[:,None].astype(np.float32)
    L=np.maximum(E,-5 if True else 0); k=ex/mp
    s1=shade(L,k); s2=shade(G(L,2.2),k*1.25); s3=shade(G(L,7),k*1.7); sh=(.42*detail*s1+(.36+.0)*s2+(.22)*s3)/(.42*detail+.58)
    sh=sh+ .55*detail*(sh-G(sh,1.6))           # 锐化脊线与谷线
    c=cover(lon,lat); g=c.mean(-1,keepdims=True); c=g+(c-g)*1.12; c=np.clip(c,0,255)
    hy=ramp(E,[(-20,(150,166,118)),(60,(162,174,122)),(250,(176,174,124)),(600,(176,158,112)),(1200,(158,136,104)),(2200,(164,148,132)),(3200,(206,200,194)),(4500,(240,240,240)),(6500,(252,252,252))])
    base=c*.72+hy*.28; base=255*(base/255)**1.32
    land=base*(.22+.80*np.clip(sh,0,1.45))[...,None]
    b=np.minimum(E,0); ss=.5*shade(b,k*.55)+.5*shade(G(b,3),k*.8); 
    if flat: ss=np.full_like(E,1.)
    sea=ramp(np.minimum(E,-1),SEA)*(.62+.38*np.clip(ss,0,1.4))[...,None]
    cut=lambda a:np.clip(a[P:-P,P:-P],0,255).astype(np.uint8)
    return cut(land),cut(sea),(mask(S,x0,y0,w,h) if m is None else m)
def comp(l,s,m): a=(m/255.)[...,None]; return (l*a+s*(1-a)).astype(np.uint8)

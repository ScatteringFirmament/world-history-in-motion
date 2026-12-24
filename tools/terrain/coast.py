ROOT=__import__('os').environ.get('WHM_WORK','work')+'/'
# 每场战役的陆地轮廓：给控制区和占领区裁边用。只收有大片水面的图；河不挖空
import sys,json
sys.argv=[sys.argv[0]]+sys.argv[1:]
src=open((ROOT+'ter/patch.py')).read(); i=src.index('def make('); exec(src[:i])
import cv2
def one(k):
    if k in ALIAS_: return None
    S,x0,y0,w,h=geom(k); Z=math.log2(S/512); f=2; 
    m=draw(k,S,x0,y0,w,h,water(k))[0] if Z>7.2 else mask(S,x0,y0,w,h)
    m=cv2.resize(m,(w//f,h//f),interpolation=cv2.INTER_AREA); b=(m>127).astype(np.uint8); H,W=b.shape
    kz=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)); c=cv2.copyMakeBorder(b,20,20,20,20,cv2.BORDER_REPLICATE); c=cv2.morphologyEx(c,cv2.MORPH_CLOSE,kz)[20:-20,20:-20]
    n,lb,st,_=cv2.connectedComponentsWithStats(1-c,connectivity=4)
    for j in range(1,n):
        if st[j,4]<1500: c[lb==j]=1                     # 小水面不算
    n,lb,st,_=cv2.connectedComponentsWithStats(c,connectivity=8)
    for j in range(1,n):
        if st[j,4]<60: c[lb==j]=0
    if (1-c).mean()<.004: return None
    b2=np.where(c>0,np.maximum(b,cv2.erode(c,np.ones((3,3),np.uint8))),0).astype(np.uint8)
    C,_=cv2.findContours(b2,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); out=[]
    for r in C:
        if cv2.contourArea(r)<60: continue
        a=cv2.approxPolyDP(r,1.1,True)[:,0].astype(float)
        if len(a)<3: continue
        for q in a:                                       # 贴着图边的点往外推，缩小地图时不露直边
            if q[0]<=1: q[0]-=W*2
            if q[0]>=W-2: q[0]+=W*2
            if q[1]<=1: q[1]-=H*2
            if q[1]>=H-2: q[1]+=H*2
        lon=(a[:,0]*f+x0+f/2)/S*360-180; la=np.degrees(np.arctan(np.sinh(np.pi*(1-2*np.clip((a[:,1]*f+y0+f/2)/S,.02,.98))))); d=max(2,min(5,int(round(math.log10(S/360)))+1)); out.append([[round(float(u),d),round(float(v),d)] for u,v in zip(lon,la)])
    return out
ALIAS_=set()
if __name__=='__main__':
    for k in sys.argv[1:]:
        r=one(k); json.dump(r,open(D+f'coast_{k}.json','w'),separators=(',',':')); print(k,None if r is None else (len(r),sum(map(len,r))),flush=True)

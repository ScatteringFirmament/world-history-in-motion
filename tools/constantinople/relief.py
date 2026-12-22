import json,math,glob,os,numpy as np,cv2
from PIL import Image
R=__import__('os').environ.get('WHM_WORK','work/'); g=np.array(json.load(open(R+'grid.json'))); W,H=3200,2160; z=13;n=2**z
lon=np.interp(np.arange(W)/2,np.arange(g.shape[1])*20,g[0,:,0])[None].repeat(H,0); lat=np.interp(np.arange(H)/2,np.arange(g.shape[0])*20,g[:,0,1])[:,None].repeat(W,1)
T={tuple(map(int,os.path.basename(f)[:-4].split('_'))):np.asarray(Image.open(f).convert('RGB')).astype(np.float32) for f in glob.glob(R+'tiles/*.png')}
X0=min(k[0] for k in T);Y0=min(k[1] for k in T);X1=max(k[0] for k in T);Y1=max(k[1] for k in T); M=np.zeros(((Y1-Y0+1)*256,(X1-X0+1)*256),np.float32)
for (x,y),a in T.items(): M[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
M=cv2.GaussianBlur(cv2.medianBlur(M,5),(0,0),3.2)     # 压掉现代楼房的噪声
px=((lon+180)/360*n*256-X0*256-.5).astype(np.float32); py=((1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n*256-Y0*256-.5).astype(np.float32)
E=cv2.remap(M,px,py,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); mpp=abs(lat[1,0]-lat[0,0])*111320; print('m/px',mpp,E.min(),E.max())
def shade(e,k):
    gy,gx=np.gradient(e*k/mpp); s=1/np.sqrt(1+gx*gx+gy*gy); o=0
    for az,w in((315,.6),(270,.2),(0,.2)): a=math.radians(az); o=o+w*np.clip((-gx*math.sin(a)*.72+gy*math.cos(a)*.72+.69)*s,0,1)
    return o/.69
B=lambda a,s:cv2.GaussianBlur(a,(0,0),s); sh=.55*shade(B(E,4),4.2)+.45*shade(B(E,16),6.5)
def ramp(v,st):
    p=[q[0] for q in st];return np.stack([np.interp(v,p,[q[1][i] for q in st]) for i in range(3)],-1)
rng=np.random.default_rng(7); nz=sum(w*cv2.resize(rng.normal(size=(H//s+2,W//s+2)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC) for s,w in((220,.5),(80,.35),(26,.2),(6,.10)))
land=ramp(E+nz*9,[(0,(178,182,128)),(40,(172,178,118)),(80,(158,166,106)),(130,(140,150,94)),(190,(120,134,84)),(260,(106,122,80))])*(1+.045*nz)[...,None]
land*=(.24+.78*sh)[...,None]
J=json.load(open(R+'con.json')); L=np.zeros((H,W),np.uint8)
def P(c): c=np.array(c); return np.round(np.column_stack([np.interp(c[:,0],lon[0],np.arange(W)),(H-1)-np.interp(c[:,1],lat[::-1,0],np.arange(H))])*8).astype(np.int32)
for p in J['land']:
    cv2.fillPoly(L,[P(p[0])],255,cv2.LINE_AA,3)
    for h in p[1:]: cv2.fillPoly(L,[P(h)],0,cv2.LINE_AA,3)
m=(L/255.)[...,None]; d=cv2.distanceTransform((L<128).astype(np.uint8),cv2.DIST_L2,5)
sea=ramp(d+nz*8,[(0,(158,194,196)),(24,(132,176,184)),(80,(104,152,166)),(220,(78,126,146)),(600,(60,106,130))])*(1+.012*nz)[...,None]
ed=np.exp(-((d-3)/5)**2)[...,None]*.0; out=sea*(1-m)+land*m; e2=cv2.morphologyEx(L,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8)); out=out*(1-(cv2.GaussianBlur(e2,(0,0),.9)/255.*.55)[...,None])
Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(R+'con.jpg',quality=86); print(os.path.getsize(R+'con.jpg')//1024,'KB')

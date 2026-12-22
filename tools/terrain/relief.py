import json,sys,math,glob,os,numpy as np
from PIL import Image
name,z,S=sys.argv[1],int(sys.argv[2]),2
g=np.array(json.load(open(f'dem/{name}.json')),float); lon=g[...,0];lat=g[...,1]
if name=='midway': lon=np.where(lon<0,lon+360,lon)
W,H=1600*S,1080*S
def up(a):
    ys=np.linspace(0,a.shape[0]-1,H);xs=np.linspace(0,a.shape[1]-1,W)
    y0=np.minimum(ys.astype(int),a.shape[0]-2);x0=np.minimum(xs.astype(int),a.shape[1]-2);fy=(ys-y0)[:,None];fx=(xs-x0)[None]
    r0=a[y0];r1=a[y0+1];A=r0[:,x0]*(1-fx)+r0[:,x0+1]*fx;B=r1[:,x0]*(1-fx)+r1[:,x0+1]*fx
    return (A*(1-fy)+B*fy).astype(np.float32)
lon,lat=up(lon),up(lat)
n=2**z;fs=glob.glob(f'dem/z{z}/*.png');T={}
for f in fs:
    x,y=map(int,os.path.basename(f)[:-4].split('_'))
    if name=='midway' and x<8:x+=n
    try:a=np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
    except Exception:continue
    T[x,y]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
xs=[k[0] for k in T];ys=[k[1] for k in T];X0,Y0=min(xs),min(ys)
M=np.zeros(((max(ys)-Y0+1)*256,(max(xs)-X0+1)*256),np.float32)
for (x,y),a in T.items():M[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=a
px=(lon+180)/360*n*256-X0*256-.5;py=(1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n*256-Y0*256-.5
px=np.clip(px,0,M.shape[1]-2);py=np.clip(py,0,M.shape[0]-2);ix=px.astype(int);iy=py.astype(int);fx=px-ix;fy=py-iy
E=(M[iy,ix]*(1-fx)+M[iy,ix+1]*fx)*(1-fy)+(M[iy+1,ix]*(1-fx)+M[iy+1,ix+1]*fx)*fy
def blur(a,r):
    k=2*r+1
    for ax in(0,1):
        p=np.pad(a,[(r+1,r) if i==ax else(0,0) for i in(0,1)],mode='edge');c=np.cumsum(p,axis=ax,dtype=np.float64)
        a=((np.take(c,range(k,c.shape[ax]),ax)-np.take(c,range(0,c.shape[ax]-k),ax))/k).astype(np.float32)
    return a
Es=blur(blur(E,1),1)
ex={'kursk':36,'thermopylae':1.1,'midway':14}[name]
mpp=np.abs(np.diff(lat,axis=0)).mean()*111320  # 米/像素
def shade(e,k):
    gy,gx=np.gradient(e*k/mpp);s=1/np.sqrt(1+gx*gx+gy*gy)
    out=0
    for az,w in((315,.6),(270,.2),(0,.2)):
        a=math.radians(az);lx,ly,lz=math.sin(a)*.72,-math.cos(a)*.72,.69;out=out+w*np.clip((-gx*lx-gy*ly+lz)*s,0,1)
    return out/.69
sh=.55*shade(Es,ex)+.45*shade(blur(blur(Es,6),6),ex*1.6)
def ramp(v,st):
    p=[q[0] for q in st];return np.stack([np.interp(v,p,[q[1][i] for q in st]) for i in range(3)],-1)
if name=='kursk':
    bm=np.asarray(Image.open('npm/node_modules/three-globe/example/img/earth-blue-marble.jpg').convert('RGB')).astype(np.float32);h,w,_=bm.shape
    u=np.clip((lon+180)/360*w-.5,0,w-2);v=np.clip((90-lat)/180*h-.5,0,h-2);iu=u.astype(int);iv=v.astype(int);fu=(u-iu)[...,None];fv=(v-iv)[...,None]
    c=(bm[iv,iu]*(1-fu)+bm[iv,iu+1]*fu)*(1-fv)+(bm[iv+1,iu]*(1-fu)+bm[iv+1,iu+1]*fu)*fv
    c=np.stack([blur(c[...,i],5) for i in range(3)],-1);base=np.clip(255*(np.clip(c,0,255)/255)**.62*np.array([1.06,1.02,.9]),0,255)
    base=base*.72+ramp(Es,[(0,(148,160,104)),(150,(172,176,118)),(400,(196,176,124)),(900,(176,142,102)),(2000,(150,124,104)),(3500,(240,240,240))])*.28
elif name=='thermopylae':
    base=ramp(Es,[(0,(176,186,128)),(40,(166,180,118)),(150,(140,156,92)),(500,(112,134,78)),(1000,(98,120,74)),(1500,(150,138,108)),(2100,(206,198,184))])
else: base=ramp(Es,[(0,(120,140,88)),(1000,(110,120,80)),(3000,(170,150,120))])
sea=ramp(Es,[(-7000,(24,58,84)),(-5500,(38,84,112)),(-4000,(58,112,138)),(-2000,(92,148,166)),(-200,(130,178,186)),(0,(150,192,196))])
if name=='midway': land=Es>0
else: land=Es>.5
if name=='kursk':
    box=(lon>46.4)&(lon<55)&(lat>36)&(lat<47.3); land=np.where(box,Es>-26.6,land|((lon>40)&(Es>-40)))
m=blur(land.astype(np.float32),1)[...,None]
out=base*m+sea*(1-m)
if name=='thermopylae':
    ln=np.interp(lon,[22.0,22.35,22.45,22.532,22.60,22.72,22.83,22.96,23.1,23.3],[38.72,38.742,38.775,38.797,38.825,38.85,38.862,38.93,39.04,39.1])
    pc=np.where((lat>ln)[...,None],np.array([150,50,130.]),np.array([40,100,170.]));out=out*(1-.25*m)+pc*.25*m
    old=((Es<11)&(Es>.5)&(lon>22.44)&(lon<22.70)&(lat>38.785)&(lat<38.915)).astype(np.float32);old=blur(old,5)[...,None]*m;out=out*(1-.62*old)+np.array([140,186,194.])*.62*old
f=np.where(m[...,0]>.5,.18+.82*sh,.5+.5*sh)[...,None]
im=np.clip(out*f,0,255).astype(np.uint8);Image.fromarray(im).save(f'v2/{name}.jpg',quality=88)
if name=='thermopylae': np.save('dem/th.npy',Es)
    
if name=='thermopylae':
    q=blur(Es,4)[::8,::8];json.dump({'w':q.shape[1],'h':q.shape[0],'v':[round(float(t),1) for t in q.ravel()]},open('dem/th.json','w'))
print(name,Es.min(),Es.max(),mpp)

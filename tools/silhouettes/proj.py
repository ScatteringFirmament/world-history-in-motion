# 三维模型 -> 正侧视图（深度图 + 法线图）-> 轮廓与结构线
import sys,struct,numpy as np,cv2,re
R=__import__('os').environ.get('WHM_WORK','work')+'/'
def load_ac(f):
    L=open(f,'rb').read().decode('latin1').split('\n'); i=0; tris=[]
    mats=[]
    def obj(i,M,O,path):
        # L[i] starts with OBJECT
        rot=np.eye(3);loc=np.zeros(3);name='';V=None
        i+=1
        while i<len(L):
            t=L[i].split()
            if not t: i+=1;continue
            k=t[0]
            if k=='name': name=L[i][5:].strip().strip('"')
            elif k=='data':
                i+=2; continue
            elif k=='rot': rot=np.array(list(map(float,t[1:10]))).reshape(3,3).T
            elif k=='loc': loc=np.array(list(map(float,t[1:4])))
            elif k=='numvert':
                n=int(t[1]); V=np.array([list(map(float,L[i+1+j].split()[:3])) for j in range(n)]).reshape(-1,3)
                i+=n+1; continue
            elif k=='numsurf':
                pass
            elif k=='SURF':
                fl=int(t[1],16); mat=0
                i+=1
                while not L[i].startswith('refs'):
                    if L[i].startswith('mat'): mat=int(L[i].split()[1])
                    i+=1
                n=int(L[i].split()[1]); r=[int(L[i+1+j].split()[0]) for j in range(n)]
                i+=n+1
                if (fl&15)==0 and n>=3:
                    M2=M@rot; W=(M2@V[r].T).T+O+M@loc
                    for j in range(1,n-1): tris.append((path+[name],mat,W[[0,j,j+1]]))
                continue
            elif k=='kids':
                n=int(t[1]); i+=1
                for _ in range(n): i=obj(i,M@rot,O+M@loc,path+[name])
                return i
            i+=1
        return i
    j=[k for k,l in enumerate(L) if l.startswith('OBJECT')][0]
    obj(j,np.eye(3),np.zeros(3),[]); return tris
def load_s3o(f):
    b=open(f,'rb').read(); tris=[]
    root=struct.unpack_from('<I',b,12+4+4+4+12)[0]
    def cs(o): return b[o:b.index(b'\0',o)].decode('latin1')
    def pc(o,off,path):
        nm,nc,ch,nv,vo,vt,pt,ns,vt2,cd,x,y,z=struct.unpack_from('<10I3f',b,o)
        n=cs(nm); off=off+np.array([x,y,z])
        V=np.frombuffer(b,'<f4',nv*8,vo).reshape(-1,8)[:,:3].astype(float)+off if nv else np.zeros((0,3))
        I=np.frombuffer(b,'<u4',ns,vt2) if ns else np.zeros(0,int)
        T=[]
        if pt==0: T=[I[k:k+3] for k in range(0,len(I)-2,3)]
        elif pt==1:
            T=[I[k:k+3] for k in range(len(I)-2)]
        elif pt==2:
            for k in range(0,len(I)-3,4): T+= [I[[k,k+1,k+2]],I[[k,k+2,k+3]]]
        for t in T:
            if max(t)<nv: tris.append((path+[n],0,V[t]))
        for k in range(nc): pc(struct.unpack_from('<I',b,ch+4*k)[0],off,path+[n])
    pc(root,np.zeros(3),[]); return tris
def names(tr):
    d={}
    for p,m,w in tr:
        k='/'.join(p); a=d.setdefault(k,[0,w.min(0),w.max(0)]); a[0]+=1; a[1]=np.minimum(a[1],w.min(0)); a[2]=np.maximum(a[2],w.max(0))
    return d
def render(tr,ax,up,side,flip,W=2400,skip=None,pad=20,skipmat=()):
    """ax: 前后轴; up: 上; side: 朝镜头的轴(带符号)"""
    T=np.array([w for p,m,w in tr if not(skip and re.search(skip,'/'.join(p))) and m not in skipmat])
    P=np.stack([T[:,:,ax]*(-1 if flip else 1),T[:,:,up]],-1); D=T[:,:,abs(side)-1]*np.sign(side)
    lo=P.reshape(-1,2).min(0);hi=P.reshape(-1,2).max(0); s=(W-2*pad)/(hi[0]-lo[0]); H=int((hi[1]-lo[1])*s)+2*pad
    Q=np.stack([(P[...,0]-lo[0])*s+pad,(hi[1]-P[...,1])*s+pad],-1)
    Z=np.full((H,W),-1e9); N=np.zeros((H,W,3)); mask=np.zeros((H,W),np.uint8)
    nr=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ln=np.linalg.norm(nr,axis=1); ok=ln>1e-12; nr[ok]/=ln[ok][:,None]
    sg=np.sign(nr[:,abs(side)-1]*np.sign(side)); sg[sg==0]=1; nr*=sg[:,None]
    for q,d,n in zip(Q,D,nr):
        x0,y0=np.floor(q.min(0)).astype(int);x1,y1=np.ceil(q.max(0)).astype(int)
        x0=max(x0,0);y0=max(y0,0);x1=min(x1,W-1);y1=min(y1,H-1)
        cv2.fillConvexPoly(mask,np.round(q*16).astype(np.int32),255,lineType=8,shift=4)
        a=(q[1,0]-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(q[1,1]-q[0,1])
        if abs(a)<1e-9: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.0,np.arange(y0,y1+1)+.0)
        u=((X-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(Y-q[0,1]))/a; v=((q[1,0]-q[0,0])*(Y-q[0,1])-(X-q[0,0])*(q[1,1]-q[0,1]))/a
        ins=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)
        z=d[0]+u*(d[1]-d[0])+v*(d[2]-d[0]); zz=Z[y0:y1+1,x0:x1+1]; m=ins&(z>zz); zz[m]=z[m]; N[y0:y1+1,x0:x1+1][m]=n
    return mask,Z*1.0,N,s
def edges(mask,Z,N,s,dz=.04,dn=.5):
    zz=np.where(Z<-1e8,np.nan,Z); e=np.zeros(mask.shape,bool)
    for a in(0,1):
        d=np.abs(np.diff(zz,axis=a)); n=(N*np.roll(N,-1,a)).sum(-1); n=n[:-1] if a==0 else n[:,:-1]
        k=(d>dz)|((n<dn)&~np.isnan(d)); 
        if a==0: e[:-1]|=k
        else: e[:,:-1]|=k
    return e
import json
def load_glb(f):
    a=np.fromfile(f.replace('.glb','.f32'),'<f4').reshape(-1,3,4); n=json.load(open(f.replace('.glb','.names.json')))
    return [([n[int(t[0,3])]],0,t[:,:3].astype(float)) for t in a]
import ctypes
_l=ctypes.CDLL(R+'mdl/ras.so')
def rast(T,ax,up,side,flip=False,W=2400,pad=24,box=None):
    """T (n,3,3) 世界坐标 -> mask, Z(米), N, 比例"""
    x=T[:,:,ax]*(-1 if flip else 1); y=T[:,:,up]; d=T[:,:,abs(side)-1]*np.sign(side)
    x0,x1,y0,y1=box or (x.min(),x.max(),y.min(),y.max()); s=(W-2*pad)/(x1-x0); H=int(round((y1-y0)*s))+2*pad
    q=np.ascontiguousarray(np.stack([(x-x0)*s+pad,(y1-y)*s+pad,d],-1).astype('f4'))
    Z=np.full((H,W),-1e9,'f4'); I=np.full((H,W),-1,'i4')
    _l.ras(q.ctypes.data_as(ctypes.c_void_p),len(q),W,H,Z.ctypes.data_as(ctypes.c_void_p),I.ctypes.data_as(ctypes.c_void_p))
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); l=np.linalg.norm(n,axis=1); l[l<1e-12]=1; n/=l[:,None]
    g=np.sign(n[:,abs(side)-1]*np.sign(side)); g[g==0]=1; n=n*g[:,None]; N=np.where((I>=0)[...,None],n[I],0)
    return (I>=0),Z,N,I,s

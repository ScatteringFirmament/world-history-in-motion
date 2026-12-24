ROOT=__import__('os').environ.get('WHM_WORK','work')+'/'
# 0 A.D. / Millennium A.D. 模型（COLLADA）-> 摆好姿势的三角形 -> 剪影
import sys,os,re,random,functools,xml.etree.ElementTree as ET
sys.path.insert(0,(ROOT+'mdl'))
from style import *
N='{http://www.collada.org/2005/11/COLLADASchema}'
BASE=R+'dl/0ad/base/binaries/data/mods/public/art/'; MILL=R+'dl/0ad/mill/art/'
def find(p,sub):
    for r in (MILL,BASE):
        f=r+sub+'/'+p
        if os.path.exists(f): return f
    return None
M=lambda s:np.array(s.split(),float).reshape(4,4)
nm=lambda s:re.sub(r'^(Biped|Armature|Horse|horse|Elephant|elephant)_(?=.)','',s or '')
@functools.lru_cache(None)
def dae(f):
    r=ET.parse(f).getroot(); u=r.find('.//'+N+'up_axis'); return r,(u.text if u is not None else 'Z_UP')
def srcs(el):
    o={}
    for s in el.findall(N+'source'):
        a=s.find(N+'float_array'); n=s.find(N+'Name_array'); n=n if n is not None else s.find(N+'IDREF_array')
        st=s.find('.//'+N+'accessor'); k=int(st.get('stride','1')) if st is not None else 1
        o[s.get('id')]=np.array(a.text.split(),float).reshape(-1,k) if a is not None and a.text else (n.text.split() if n is not None and n.text else None)
    return o
def local(n):
    m=np.eye(4)
    for c in n:
        t=c.tag.replace(N,'')
        if t=='matrix': m=m@M(c.text)
        elif t=='translate': q=np.eye(4); q[:3,3]=np.array(c.text.split(),float); m=m@q
        elif t=='rotate':
            x,y,z,a=map(float,c.text.split()); a=np.radians(a); k=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]); q=np.eye(4); q[:3,:3]=np.eye(3)+np.sin(a)*k+(1-np.cos(a))*k@k; m=m@q
        elif t=='scale': q=np.diag([*map(float,c.text.split()),1.]); m=m@q
    return m
def anim(f,t):
    """动画文件：每根骨头在 t(0..1) 时刻的世界矩阵"""
    r,_=dae(f); ch={}
    for a in r.iter(N+'animation'):
        S=None
        for c in a.findall(N+'channel'):
            tg=c.get('target'); 
            if not re.search(r'/(transform|matrix)$',tg): continue
            S=S or srcs(a); sm={s.get('id'):{i.get('semantic'):i.get('source')[1:] for i in s.findall(N+'input')} for s in a.findall(N+'sampler')}
            o=S[sm[c.get('source')[1:]]['OUTPUT']]
            if o is not None and o.size>=16: o=o.reshape(-1,4,4); ch[tg.split('/')[0]]=o[min(len(o)-1,int(round(t*(len(o)-1))))]
    W={}
    def w(n,P):
        m=ch.get(n.get('id'),None); m=local(n) if m is None else m; Q=P@m
        for k in(n.get('sid'),n.get('name'),nm(n.get('id'))):
            if k: W.setdefault(nm(k),Q)
        for c in n.findall(N+'node'): w(c,Q)
    for v in r.iter(N+'visual_scene'):
        for c in v.findall(N+'node'): w(c,np.eye(4))
    return W
def geo(r,gid):
    g=next(x for x in r.iter(N+'geometry') if x.get('id')==gid); me=g.find(N+'mesh'); S=srcs(me); vs={v.get('id'):next(i.get('source')[1:] for i in v.findall(N+'input') if i.get('semantic')=='POSITION') for v in me.findall(N+'vertices')}
    T=[];P=None
    for e in list(me.findall(N+'triangles'))+list(me.findall(N+'polylist'))+list(me.findall(N+'polygons')):
        I=e.findall(N+'input'); k=max(int(i.get('offset')) for i in I)+1; o=next(i for i in I if i.get('semantic')=='VERTEX'); P=S[vs[o.get('source')[1:]]]; o=int(o.get('offset'))
        if e.tag==N+'polygons': fs=[np.array(p.text.split(),int).reshape(-1,k)[:,o] for p in e.findall(N+'p')]
        else:
            q=e.find(N+'p'); 
            if q is None or not q.text: continue
            q=np.array(q.text.split(),int).reshape(-1,k)[:,o]
            if e.tag==N+'triangles': T.append(q.reshape(-1,3)); continue
            c=np.array(e.find(N+'vcount').text.split(),int); fs=np.split(q,np.cumsum(c)[:-1])
        T.append(np.array([[f[0],f[i],f[i+1]] for f in fs for i in range(1,len(f)-1)],int).reshape(-1,3))
    return P[:,:3],np.concatenate(T) if T else np.zeros((0,3),int)
def mesh(f,W):
    """返回 (三角形, 挂点{名:世界矩阵})；W=动画骨骼世界矩阵或 None"""
    r,up=dae(f); fix=np.eye(4)
    if up=='Y_UP': fix=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1.]])
    rest={}; par={}; out=[]
    def w(n,P,pk):
        Q=P@local(n); k=nm(n.get('sid') or n.get('name') or n.get('id')); k2=nm(n.get('name') or ''); rest.setdefault(k,Q); par.setdefault(k,pk)
        if k2 and k2 not in rest: rest[k2]=Q; par[k2]=pk
        for c in n.findall(N+'instance_geometry'): p,t=geo(r,c.get('url')[1:]); out.append((np.c_[p,np.ones(len(p))]@(fix@Q).T)[:,:3][t])
        for c in n.findall(N+'instance_controller'):
            C=next(x for x in r.iter(N+'controller') if x.get('id')==c.get('url')[1:]); s=C.find(N+'skin'); p,t=geo(r,s.get('source')[1:]); S=srcs(s); b=s.find(N+'bind_shape_matrix'); B=M(b.text) if b is not None else np.eye(4)
            J={i.get('semantic'):i.get('source')[1:] for i in s.find(N+'joints').findall(N+'input')}; jn=[nm(x) for x in S[J['JOINT']]]; ib=S[J['INV_BIND_MATRIX']].reshape(-1,4,4)
            vw=s.find(N+'vertex_weights'); In={i.get('semantic'):(i.get('source')[1:],int(i.get('offset'))) for i in vw.findall(N+'input')}; wt=S[In['WEIGHT'][0]].ravel(); vc=np.array(vw.find(N+'vcount').text.split(),int); v=np.array(vw.find(N+'v').text.split(),int).reshape(-1,len(In))
            A=[]
            for j,k in enumerate(jn):
                q=None
                if W is not None: q=W.get(k)
                if q is None: q=fix@rest.get(k,np.eye(4)) if W is None else None
                A.append((q if q is not None else np.linalg.inv(ib[j]))@ib[j])
            A=np.array(A); H=np.c_[p,np.ones(len(p))]@B.T; vi=np.repeat(np.arange(len(vc)),vc); ji=v[:,In['JOINT'][1]]; wv=wt[v[:,In['WEIGHT'][1]]]; ok=ji>=0
            q=np.einsum('nij,nj->ni',A[ji[ok]],H[vi[ok]])*wv[ok][:,None]; o=np.zeros((len(p),4)); np.add.at(o,vi[ok],q); s_=np.bincount(vi[ok],wv[ok],len(p)); o=o[:,:3]/np.maximum(s_,1e-6)[:,None]; out.append(o[t])
        for c in n.findall(N+'node'): w(c,Q,k)
    for v in r.iter(N+'visual_scene'):
        for c in v.findall(N+'node'): w(c,np.eye(4),None)
    def pt(name):
        for k in ('prop-'+name,'prop_'+name,name):
            if k in rest:
                if W is None: return fix@rest[k]
                a=k; rel=np.eye(4)
                if name in('helmet','head') and 'head' in rest and 'head' in W and k!='head': return W['head']@np.linalg.inv(rest['head'])@rest[k]
                while a is not None and a not in W: 
                    p=par.get(a); rel=(np.linalg.inv(rest[p])@rest[a] if p else rest[a])@rel; a=p
                return (W[a] if a else np.eye(4))@rel
        return np.eye(4) if name=='root' else None
    return (np.concatenate(out) if out else np.zeros((0,3,3))),pt
@functools.lru_cache(None)
def root_skin(path):
    # 挂在 root 上、自带骨骼蒙皮的附件（缰绳、马衣）跟着同一套动作走
    f=find(path,'actors')
    if not f: return False
    m=ET.parse(f).getroot().find('.//mesh'); g=m is not None and find(m.text.strip(),'meshes')
    return bool(g) and dae(g)[0].find('.//'+N+'skin') is not None
def actor(path,W=None,anims=None,ov=None,seed=1,depth=0,skip=None,add=None,t=.3,root=False):
    """按演员文件拼装。anims: {演员路径片段: (动画文件, 时刻)}；ov: {挂点: 演员或 None}"""
    f=find(path,'actors'); 
    if not f or depth>7: return np.zeros((0,3,3))
    r=ET.parse(f).getroot(); rn=random.Random(seed); me=None; props={}
    if r.tag=='qualityactors': r=ET.parse(find(r.find('actor').get('file'),'actors')).getroot() if r.find('actor').get('file') else r.find('.//actor[last()]')
    for g in r.findall('.//group'):
        v=g.findall('variant'); 
        if not v: continue
        fr=[max(0,float(x.get('frequency','0') or 0)) for x in v]; c=v[0] if sum(fr)==0 else rn.choices(v,fr)[0]
        L=[c]
        if c.get('file'):
            q=find(c.get('file'),'variants'); 
            if q: L=[ET.parse(q).getroot(),c]
        for x in L:
            m=x.find('mesh'); 
            if m is not None: me=m.text.strip()
            for p in x.findall('.//prop'): props[p.get('attachpoint')]=p.get('actor')
    if depth==0 and ov: props.update(ov)
    if anims:
        for k,(a,tt) in anims.items():
            if k in path: W=anim(find(a,'animation'),tt)
    T=[]; pt=lambda n:np.eye(4) if n=='root' else None
    if me:
        mf=find(me,'meshes')
        if mf:
            if depth>0 and not (anims and any(k in path for k in anims)) and not (root and root_skin(path)): W=None
            q,pt=mesh(mf,W); T.append(q)
    for k,a in props.items():
        if not a or (skip and re.search(skip,a+' '+k)): continue
        m=pt(k)
        if m is None: continue
        q=actor(a,W=W if k=='root' else None,anims=anims,seed=seed,depth=depth+1,skip=skip,root=k=='root')
        if k=='root' and W is not None and root_skin(a): m=np.eye(4)
        if len(q): T.append((np.concatenate([q,np.ones((*q.shape[:2],1))],2)@m.T)[...,:3])
    return np.concatenate(T) if T else np.zeros((0,3,3))
def view(T,yaw=0,pitch=0):
    """yaw=0：面朝右的侧视"""
    a=np.radians(yaw); c,s=np.cos(a),np.sin(a); x,y,z=T[...,0],T[...,1],T[...,2]; X=x*c-y*s; Y=x*s+y*c; b=np.radians(pitch); return np.stack([X,z*np.cos(b)+Y*np.sin(b),-Y*np.cos(b)+z*np.sin(b)],-1)
def quick(L,out,h=300):
    """快速看图：深度+法线"""
    from PIL import Image
    ims=[]
    for T in L:
        T=T[np.isfinite(T).all((1,2))]; T=T if len(T) else np.eye(3)[None]*1.
        m,Z,Nn,I,s=rast(T.copy(),0,1,3,W=500,pad=10); g=np.where(m[...,None]>0,(Nn*.5+.5)*255,200).astype(np.uint8); im=Image.fromarray(g); im.thumbnail((360,h)); ims.append(im)
    S=Image.new('RGB',(sum(i.width+8 for i in ims),h),(200,200,200)); x=0
    for i in ims: S.paste(i,(x,h-i.height)); x+=i.width+8
    S.save(out)
if __name__=='__main__':
    T=actor('units/athenians/infantry_spearman_b.xml',W=anim(find('biped/infantry/hoplite/idle_ready_front.dae','animation'),.2))
    print(T.shape,T.reshape(-1,3).min(0),T.reshape(-1,3).max(0)); quick([view(T,y) for y in(0,45,90,135,180,270)],R+'mdl/q.png')

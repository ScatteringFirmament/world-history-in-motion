# 模型 -> 剪影(SVG path)。小图与大图各一套线条
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from proj import *
from multiprocessing import Pool
from skimage.morphology import skeletonize,remove_small_objects,disk
from skimage.measure import find_contours,approximate_polygon,label,regionprops
G=R+'dl/fleet/glb/'; A=R+'dl/ac/'; M=R+'dl/s44/m/'
W=2000; PAD=30
def tri(f,skip=None,keep=None):
    t={'glb':load_glb,'.ac':load_ac,'S3O':load_s3o}[f[-3:]](f)
    ok=[w for p,_,w in t if not(skip and re.search(skip,'/'.join(p))) and (not keep or re.search(keep,'/'.join(p)))]
    return np.array(ok)
def ext(poly,z,ax=(0,1)):
    """二维多边形(米) -> 放在深度 z 上的三角形"""
    import shapely.geometry as g, shapely
    P=g.Polygon(poly).buffer(0); T=[]
    for t in shapely.constrained_delaunay_triangles(P).geoms if hasattr(shapely,'constrained_delaunay_triangles') else []:
        c=np.array(t.exterior.coords)[:3,:2]; T.append(np.column_stack([c,np.full(3,z)]))
    return np.array(T).reshape(-1,3,3)
def disc(x,y,r,z,n=48): a=np.linspace(0,2*np.pi,n,endpoint=False); return ext(np.column_stack([x+r*np.cos(a),y+r*np.sin(a)]),z)
def bar(x0,y0,x1,y1,w0,w1,z):
    d=np.array([x1-x0,y1-y0]);d=d/np.hypot(*d);n=np.array([-d[1],d[0]]); a,b=np.array([x0,y0]),np.array([x1,y1]); return ext([a+n*w0/2,b+n*w1/2,b-n*w1/2,a-n*w0/2],z)
def curve(P,k=14):
    """Catmull-Rom 闭合平滑；点第三项=1 表示尖角"""
    P=[tuple(p)+(0,)*(3-len(p)) for p in P]; o=[];n=len(P)
    for i in range(n):
        p0,p1,p2,p3=[np.array(P[(i+j)%n][:2],float) for j in(-1,0,1,2)]
        if P[i][2]: p0=p1-(p2-p1)
        if P[(i+1)%n][2]: p3=p2+(p2-p1)
        if P[i][2] and P[(i+1)%n][2]: o.append(p1); continue
        for t in np.linspace(0,1,k,endpoint=False): o.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    return np.array(o)
def path(img,tol,w):
    im=cv2.GaussianBlur(img.astype('f4')*1.,(0,0),1.3); im=np.pad(im,2); d=''
    for c in find_contours(im,.5):
        if len(c)<8: continue
        a=approximate_polygon(c-2,tol)
        if len(a)<4: continue
        q=np.round(a[:-1,::-1]*(1000/w),1); d+='M'+'L'.join(f'{x:g} {y:g}' for x,y in q)+'z'
    return d
def style(k,T,ax=0,up=1,side=3,dz=(.12,.035),dn=(.35,.7),lw=(5.5,2.4),ml=(70,28),fat=(2,0),opn=0,box=None,glass=None,strokes=None):
    if glass is not None and box is None: q=np.concatenate([T,glass]).reshape(-1,3); box=(q[:,ax].min(),q[:,ax].max(),q[:,up].min(),q[:,up].max())
    m,Z,N,I,s=rast(T,ax,up,side,W=W,pad=PAD,box=box)
    m=m.astype(np.uint8); gl=None
    if glass is not None:
        g0=rast(glass,ax,up,side,W=W,pad=PAD,box=box)[0].astype(np.uint8); g0=cv2.morphologyEx(g0,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); gl=g0
    if opn: m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(opn,opn)))
    out={}
    for j,nm in enumerate(('s','l')):
        b=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*fat[j]+1,)*2)) if fat[j] else m
        if gl is not None: b=b|(gl&~cv2.erode(gl,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,((9,5)[j],)*2)))
        e=edges(m,cv2.GaussianBlur(Z,(3,3),0) if 0 else Z,N,s,dz=dz[j],dn=dn[j])&(m>0)
        e=cv2.morphologyEx(e.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
        inner=cv2.erode(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(lw[j]*2.2)|1,)*2)); sk=skeletonize(e>0)&(inner>0)
        L=label(sk,connectivity=2); 
        cnt=np.bincount(L.ravel()); keep=cnt>=ml[j]; keep[0]=False; sk=keep[L]
        g=cv2.distanceTransform((~sk).astype(np.uint8),cv2.DIST_L2,5) if sk.any() else np.full(m.shape,99.)
        ln=g<lw[j]/2
        r=(b>0)&~ln
        if strokes:
            q0=np.zeros(m.shape,np.uint8); (x0,x1,y0,y1)=box if box else (T[:,:,ax].min(),T[:,:,ax].max(),T[:,:,up].min(),T[:,:,up].max())
            for f,pl,zs in strokes:
                if j==0 and f<.9: continue
                if len(pl)>2:
                    P_=np.array(pl,float); P_=np.vstack([2*P_[0]-P_[1],P_,2*P_[-1]-P_[-2]]); o_=[]
                    for i_ in range(1,len(P_)-2):
                        p0,p1,p2,p3=P_[i_-1:i_+3]
                        for t in np.linspace(0,1,10,endpoint=i_==len(P_)-3): o_.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
                    pl=o_
                q=np.zeros(m.shape,np.uint8)
                a=np.round((np.array([[(x-x0)*s+PAD,(y1-y)*s+PAD] for x,y in pl]))*16).astype(np.int32); cv2.polylines(q,[a],False,255,max(2,int(round(lw[j]*f*1.15))),cv2.LINE_AA,4); q[Z>zs+.05]=0; q0=np.maximum(q0,q)
            r&=q0<128
        r=remove_small_objects(r,max_size=60*(1 if j else 3)); out[nm]=r
    return k,out,m.shape,s
def save(res):
    k,o,sh,s=res; r={'w':1000,'h':round(sh[0]*1000/sh[1],1),'s':path(o['s'],.55,sh[1]),'l':path(o['l'],.4,sh[1]),'m':round((sh[1]-2*PAD)/s,2)}
    json.dump(r,open(R+f'mdl/out/{k}.json','w')); 
    cv2.imwrite(R+f'mdl/out/{k}_s.png',np.where(o['s'],20,255).astype(np.uint8)); cv2.imwrite(R+f'mdl/out/{k}_l.png',np.where(o['l'],20,255).astype(np.uint8)); return k,r['h'],r['m'],len(r['s'])//1000,len(r['l'])//1000
def crop(T,ymin): return T[T[:,:,1].max(1)>ymin]
NAV='Stanchion|Cable|flax line|marline|deck aircraft|Signal|Hinomaru|US stencil|Insignia|Flag white|Drill|Linen screen|Canvas •|Fleet \\| (skin|chambray|dungarees|kapok)|jackstay|Rigging|Antifouling|bottom|Propeller'
SH=dict(dz=(3.2,1.1),dn=(-1,-1),lw=(5,2.2),ml=(90,45),fat=(2,0),opn=3)
def ship(k,f,wl=-1.2,**kw):
    T=tri(G+f+'.glb',NAV); T=crop(T,wl); T=T.copy(); T[:,:,1]=np.maximum(T[:,:,1],wl); return style(k,T,**{**SH,**kw})
AIR=dict(dz=(.09,.05),dn=(-1,-1),lw=(5.5,2.4),ml=(110,45),fat=(2,0),opn=5)
def fg(f,skip,keep=None): T=tri(A+f,skip,keep).copy(); T[:,:,0]*=-1; T[:,:,2]*=-1; return T
J={}
J['jp_cv']=lambda:ship('jp_cv','ship',ml=(130,45)); J['us_cv']=lambda:ship('us_cv','yorktown',ml=(130,45)); J['us_ca']=lambda:ship('us_ca','northampton',dz=(2.2,.9)); J['jp_bb']=lambda:ship('jp_bb','haruna'); J['jp_dd']=lambda:ship('jp_dd','arashi',dz=(1.2,.5)); J['us_dd']=lambda:ship('us_dd','hammann',dz=(1.2,.5))
J['sbd']=lambda:style('sbd',tri(G+'dauntless.glb','canopy|pilot|observer'),glass=tri(G+'dauntless.glb',keep='canopy'),**AIR)
PB='prop(blur|disc)|vitre|HDR|cables|transp'
J['d3a']=lambda:style('d3a',fg('val.ac',PB+'|trous'),glass=fg('val.ac',None,'vitres|vitrecanopy'),**AIR)
J['ms406']=lambda:style('ms406',fg('ms406.ac',PB+'|roue|axe[DG]|porte|/canopy$|/pate|trous'),glass=fg('ms406.ac','HDR','vitres|/canopy'),**AIR)
J['he111']=lambda:style('he111',fg('he111h.ac','glass|gear|wheel|viewport'),glass=fg('he111h.ac',None,'glass'),**{**AIR,'dz':(.12,.12)})
J['il2']=lambda:style('il2',fg('il2.ac',PB+'|roue|axe[DG]|porte|trous'),glass=fg('il2.ac','HDR','vitres'),**AIR)
def ju87():
    T=fg('ju87.ac',PB+'|guns2|trous|cache|roue[DG]'); z=3.0
    leg=curve([(2.72,-.25,1),(2.98,-.62),(3.13,-1.05),(3.19,-1.38),(3.0,-1.64),(2.5,-1.69),(1.98,-1.55),(1.52,-1.33),(1.46,-1.2),(1.78,-1.12),(2.06,-.92),(2.14,-.6),(2.12,-.25,1)])
    return style('ju87',np.concatenate([T,ext(leg,z),disc(2.68,-1.56,.40,z-.4)]),glass=fg('ju87.ac','HDR','vitres|verrieretransp'),**AIR)
J['ju87']=ju87
TK=dict(dz=(.075,.04),dn=(-1,.5),lw=(5,2.2),ml=(120,40),fat=(1,0),opn=5)
J['pz4']=lambda:style('pz4',tri(G+'panzer4.glb'),**TK)
def pz4d():
    H=tri(G+'panzer4.glb','recoil'); B=tri(G+'panzer4.glb',keep='recoil').copy(); B=B[B[:,:,0].max(1)<2.95]; x0=1.0; B[:,:,0]=np.where(B[:,:,0]>x0,x0+(B[:,:,0]-x0)*.36,B[:,:,0]); return style('pz4d',np.concatenate([H,B]),**TK)
J['pz4d']=pz4d
def t34():
    H=tri(G+'t34.glb','turret|recoil'); H=H[H[:,:,1].max(1)<1.86]; q=tri(M+'RUST3476.S3O','_fx|flare',keep='turret/|turret$').astype(float); q=q[:,:,[2,1,0]].copy(); q[:,:,0]=np.maximum(q[:,:,0],-.7); f=.112; q*=f; q[:,:,1]+=1.44-14.1*f; q[:,:,0]+=.12; return style('t34',np.concatenate([H,q]),**{**TK,'dz':(.11,.05)})
J['t34']=t34
def s44(k,f,skip,sc,extra=None,**kw):
    q=tri(M+f,skip)[:,:,[2,1,0]].copy()*sc; q[:,:,2]*=-1
    if extra: q=np.concatenate([q]+extra)
    return style(k,q,**{**TK,**kw})
def tyre(x,y,r,z,rim=.72,holes=0,hr=.12,hd=.45):
    o=[disc(x,y,r,z),disc(x,y,r*rim,z+.2),disc(x,y,r*.2,z+.4)]
    return o
def sdk():
    q=tri(M+'GERSdkfz251.S3O','_fx|wheel_1$|turret|gun_')[:,:,[2,1,0]].copy()*.113; q[:,:,2]*=-1
    top=1.56; q=q[~((q[:,:,1].min(1)>top-.03)&(q[:,:,0].min(1)>-2.55))]; q[:,:,1]=np.where(q[:,:,0]>-2.55,np.minimum(q[:,:,1],top),q[:,:,1])
    mg=lambda x,y,d,a,z:[bar(x-d*.42,y-.42*np.sin(a),x+d*.02,y,.10,.09,z),bar(x-d*.06,y,x+d*.98*np.cos(a),y+.98*np.sin(a),.062,.05,z),bar(x+d*.2,y+.2*np.sin(a),x+d*.78*np.cos(a),y+.78*np.sin(a),.088,.088,z),bar(x+.02,y-.02,x+.02,y-.34,.06,.07,z-.1),ext([(x-d*.02,y-.05),(x-d*.02,y-.2),(x+d*.1,y-.2),(x+d*.1,y-.05)],z)]
    e=mg(.62,1.84,1,.03,1.3)+[ext([(.72,1.5),(.64,1.96),(.70,2.0),(1.0,1.72),(1.06,1.5)],1.5)]+mg(-2.32,1.86,-1,.06,1.3)
    return style('sdkfz',np.concatenate([q]+tyre(2.281,.40,.42,1.2)+e),**{**TK,'opn':5})
J['sdkfz']=sdk
# ---- VII C 型潜艇（米，舰艏朝右，水面状态）
def uboat():
    T=[];ST=[]; a=lambda P,z,c=0:T.append(ext(curve(P) if c else P,z)); L=lambda f,z,*q:ST.append((f,q,z))
    a([(33.5,4.25,1),(28,3.45),(19,2.8),(8,2.4),(-10,2.25),(-22,1.75),(-29,1.2),(-33.6,.75,1),(-33.0,-.1),(-31.2,-1.1,1),(31.4,-1.1,1),(32.6,1.2)],5,1)
    a([(17.5,.15),(12,.95),(0,1.12),(-10,.95),(-16.5,.1),(-16.5,-1.1),(17.5,-1.1)],5.6,1)
    for i,x in enumerate(np.arange(-20,29.5,1.55)): L(.85,5,(x,1.42+max(0,(x-8))*.034+min(0,(x+8))*.035),(x+.8,1.42+max(0,(x-7.2))*.034+min(0,(x+8.8))*.035))
    L(.8,5,(30.8,2.2),(32.4,2.35))
    # 指挥塔
    a([(-3.7,2.0,1),(-3.5,5.4,1),(-2.5,5.5,1),(-2.35,7.35,1),(3.7,7.6,1),(4.75,8.0,1),(4.35,7.2),(4.3,5.35,1),(4.95,5.15,1),(4.5,4.8),(4.75,2.0,1)],6,1)
    L(.9,6,(-2.2,5.45),(4.2,5.3)); L(.8,6,(-2.1,3.2),(-2.1,4.9)); 
    a([(-8.9,5.35),(-8.9,5.62),(-2.4,5.62),(-2.4,5.35)],6.2); 
    for x,x2 in((-8.2,-5.6),(-5.4,-3.6)): T.append(bar(x,5.4,x2,2.2,.16,.18,5.8))
    for x in(-8.7,-7.2,-5.7,-4.2,-2.9): T.append(bar(x,5.5,x,6.85,.11,.11,6.2))
    T.append(bar(-8.75,6.85,-2.5,6.95,.12,.12,6.2)); T.append(bar(-8.75,6.25,-2.5,6.3,.09,.09,6.2))
    # 潜望镜、20 毫米炮、88 毫米甲板炮
    T.append(bar(1.9,7.4,1.9,10.5,.42,.26,5.9)); T.append(bar(.2,7.4,.2,9.3,.5,.4,5.9)); T.append(bar(3.0,7.5,3.0,8.5,.3,.4,5.9)); T.append(disc(3.0,8.6,.3,5.9))
    a([(-6.3,5.6),(-6.1,6.9),(-5.5,6.9),(-5.2,5.6)],6.5); T.append(bar(-5.3,6.85,-8.6,8.6,.24,.14,6.5)); T.append(bar(-5.3,6.85,-4.7,6.6,.4,.36,6.5))
    a([(8.6,2.3),(8.9,3.5),(9.5,3.9),(10.5,3.9),(10.9,3.4),(11.3,2.3)],6); a([(7.9,3.75),(7.9,4.45),(10.6,4.55),(10.6,3.85)],6.4); T.append(bar(10.4,4.2,15.0,4.5,.36,.27,6.3)); T.append(bar(9.4,3.0,8.2,3.2,.16,.16,6.4))
    # 跳索、尾旗杆
    T.append(bar(31.2,3.9,4.3,7.7,.10,.10,3)); T.append(bar(-31.4,1.2,-2.4,7.2,.10,.10,3)); T.append(bar(-30.4,1.2,-31.2,4.2,.14,.10,4))
    return style('uboat',np.concatenate(T),dz=(.35,.3),dn=(-1,-1),lw=(5,2.4),ml=(50,24),fat=(2,0),opn=0,strokes=ST)
J['uboat']=uboat
def spokes(x,y,r,z,n,w,rim=.84):
    a=np.linspace(0,2*np.pi,72,endpoint=False); import shapely.geometry as g
    ring=g.Point(x,y).buffer(r,64).difference(g.Point(x,y).buffer(r*rim,64)); T=[]
    import shapely
    for t in shapely.constrained_delaunay_triangles(ring).geoms: T.append(np.column_stack([np.array(t.exterior.coords)[:3,:2],np.full(3,z)]))
    o=[np.array(T),disc(x,y,r*.22,z+.3)]
    for i in range(n): t=2*np.pi*(i+.5)/n; o.append(bar(x+r*.15*np.cos(t),y+r*.15*np.sin(t),x+r*(rim+.03)*np.cos(t),y+r*(rim+.03)*np.sin(t),w*1.25,w,z))
    return o
GN=dict(dz=(.09,.05),ml=(90,40),opn=4)
def gun(k,f,sc,wx,wy,wr,mk,**kw):
    q=tri(M+f,'crewman|flare|brake|base$')[:,:,[2,1,0]].copy()*sc; q[:,:,2]*=-1
    # 去掉原模型的八边形车轮
    c=np.hypot(q[:,:,0]-wx,q[:,:,1]-wy).max(1)<wr*1.3; sd=np.abs(q[:,:,2]).min(1)>.33*np.abs(q[:,:,2]).max(); q=q[~(c&sd)]
    return style(k,np.concatenate([q]+mk),**{**TK,**GN,**kw})
J['lefh']=lambda:gun('ger_gun','GERleFH18_Stationary.S3O',.17,*WH['l'],spokes(*WH['l'],3,10,.085))
J['zis3']=lambda:gun('sov_gun','RUSZiS3_Stationary.S3O',.17,*WH['z'],[disc(*WH['z'],3),disc(*WH['z'][:2],WH['z'][2]*.74,3.3)]+[disc(WH['z'][0]+WH['z'][2]*.48*np.cos(t),WH['z'][1]+WH['z'][2]*.48*np.sin(t),WH['z'][2]*.1,3.6) for t in np.linspace(0,2*np.pi,8,endpoint=False)])
WH={'l':(.62,.62,.66),'z':(.48,.60,.62)}
# ---- 利根级重巡（米，舰艏朝右，水线 y=0）
def tone():
    T=[]; a=lambda P,z,c=0: T.append(ext(curve(P) if c else P,z))
    a([(100.8,8.3,1),(90,7.4),(70,6.5),(40,5.9),(0,5.6),(-30,5.4,1),(-32,4.9,1),(-70,4.6),(-99.5,4.4,1),(-100.8,2.6),(-99.6,.4),(-97.5,-1.2,1),(94.2,-1.2,1),(97.2,3.2)],6,1)
    def tur(x,y,d,e=4):
        P=[(-4.6,0),(-4.7,2.3),(-3.4,2.9),(2.6,2.9),(4.6,1.7),(4.6,0)]; a([(x+d*u,y+v) for u,v in P],5+.01*x); t=np.radians(e); T.append(bar(x+d*4.2,y+1.55,x+d*(4.2+9.4*np.cos(t)),y+1.55+9.4*np.sin(t),.85,.6,4.9+.01*x)); a([(x-2.6,y-3),(x-2.6,y),(x+2.6,y),(x+2.6,y-3)],4.5)
    tur(72,6.7,1); tur(59.5,9.6,1); tur(46.5,6.3,-1,7); tur(33.5,6.1,-1,2)
    # 舰桥
    a([(25,5.5),(25,9.6),(-1,9.6),(-1,5.5)],3); a([(22.5,9.6),(22.5,13.4),(3,13.4),(3,9.6)],5); a([(21,13.4),(21,16.6),(5,16.6),(5,13.4)],7.4); a([(20.4,16.6),(19.4,19.6),(7,19.6),(7,16.6)],3.8); a([(18.8,19.6),(18,22.6),(8.6,22.6),(8.6,19.6)],6.6); a([(16,22.6),(15.4,25.2),(10.4,25.2),(10.4,22.6)],4); a([(15,25.2),(15,27.4),(11,27.4),(11,25.2)],6.4); T.append(bar(16.4,26.4,9.6,26.4,.8,.8,7))
    for x0,x1,y in((23.4,2.2,13.4),(21.8,4.4,16.6),(19.6,7.6,22.6)): T.append(bar(x0,y,x1,y,.55,.55,8))
    # 前桅（三脚）
    T.append(bar(5,12,2.6,38,.9,.55,1)); T.append(bar(-3.5,9,3.1,29,.8,.6,1)); T.append(bar(-.4,30,6.2,30,.5,.5,1)); T.append(bar(.6,34,4.6,34,.45,.45,1))
    # 合并烟囱：两股烟道，都向舰艉（左）倾
    a([(-2.2,5.5,1),(-3.4,10),(-7.6,15.2),(-13.6,21.8,1),(-19.8,21.2,1),(-17.4,16.4),(-13.8,11),(-12.2,5.5,1)],4.2,1); a([(-13.6,5.5,1),(-14.8,10.6),(-17.4,15.4),(-20.8,20.9,1),(-24.4,20.4,1),(-22.6,13),(-21.6,5.5,1)],1,1); T.append(bar(-13.2,22.1,-24.8,20.9,1.1,1.1,7))
    # 高炮、后部上层建筑、主桅与吊杆
    for x in(-6,-27): a([(x-3,8.2),(x-3,10.4),(x+1.6,10.8),(x+3,9.4),(x+3,8.2)],7); T.append(bar(x+2,9.6,x+7,11.6,.55,.45,6.9)); a([(x-1.8,5.4),(x-1.8,8.4),(x+1.8,8.4),(x+1.8,5.4)],6.8)
    a([(-24,5.2),(-24,8.6),(-44,8.6),(-44,5.2)],3); a([(-32,8.6),(-32,12),(-41,12),(-41,8.6)],5.5); a([(-34,12),(-34,14.2),(-38.6,14.2),(-38.6,12)],3)
    T.append(bar(-36.6,12,-37.8,31,.85,.5,1)); T.append(bar(-43.6,8.6,-37.4,24,.75,.55,1)); T.append(bar(-40.6,27,-35,27,.45,.45,1)); T.append(bar(-41.6,8.8,-61,17.2,.7,.45,1))
    a([(-47,7),(-47,8.5),(-64.5,8.5),(-64.5,7)],5); a([(-54,4.6),(-54,7.2),(-57.4,7.2),(-57.4,4.6)],4.6)
    T.append(bar(-97.6,4.4,-98.8,11,.5,.4,1)); T.append(bar(98.4,8,98.8,13.4,.5,.4,1))
    return style('jp_ca',np.concatenate(T),**{**SH,'dz':(1.1,.9),'ml':(60,30),'opn':2})
J['tone']=tone
# ---- 夏尔 B1 bis（米）
def b1():
    T=[]; a=lambda P,z,c=0: T.append(ext(curve(P) if c else P,z))
    trk=curve([(-2.2,0,1),(1.6,0,1),(2.3,.17),(2.92,.72),(3.14,1.2),(3.02,1.6),(2.62,1.80),(1.6,1.86),(-1.6,1.80),(-2.7,1.60),(-3.12,1.28),(-3.18,.95),(-2.98,.52),(-2.62,.16)]); T.append(ext(trk,1.0))
    P=np.vstack([trk,trk[:1]]); L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; n=int(L[-1]/.21)
    for u in np.linspace(0,L[-1],n,endpoint=False):
        i=min(np.searchsorted(L,u,'right')-1,len(P)-2); q=P[i]+(P[i+1]-P[i])*(u-L[i])/max(L[i+1]-L[i],1e-9); t=(P[i+1]-P[i])/np.hypot(*(P[i+1]-P[i])); nn=np.array([t[1],-t[0]]); T.append(bar(*(q-nn*.02),*(q+nn*.035),.10,.09,1.0))
    a([(-2.05,.12,1),(1.5,.12,1),(2.15,.27),(2.74,.80),(2.95,1.22),(2.84,1.50),(2.55,1.66),(1.6,1.71),(-1.6,1.65),(-2.62,1.46),(-2.95,1.22),(-3.0,.98),(-2.82,.62),(-2.5,.28)],1.1,1)
    # 侧裙板
    a([(-2.45,.44,1),(1.7,.44,1),(2.28,.72),(2.5,1.08),(2.4,1.42),(2.0,1.53,1),(-2.35,1.43,1),(-2.72,1.12)],1.2,1)
    for x in(-1.75,-.95,-.15,.65): a([(x-.24,1.42),(x-.16,1.62),(x+.16,1.62),(x+.24,1.42)],1.3)
    a([(-.55,.62),(-.55,1.3),(.15,1.3),(.15,.62)],1.3); a([(-2.2,.95),(-2.2,1.3),(-1.3,1.33),(-1.3,.95)],1.3)
    for y in(1.04,1.13,1.22): T.append(bar(-2.12,y,-1.38,y,.03,.03,1.4))
    for x in np.arange(-1.95,1.7,.40): T.append(disc(x,.29,.15,1.16))
    for x in(-2.3,-1.0,.45,1.5): T.append(disc(x,.56,.035,1.3))
    # 车体上部与驾驶室
    a([(-2.75,1.55),(-2.6,1.92),(1.05,1.96),(1.05,1.55)],.6); a([(.78,1.6),(.84,2.12),(1.02,2.2),(1.72,2.16),(2.02,1.9),(2.55,1.62),(2.55,1.5)],.75); T.append(bar(1.55,1.98,1.86,1.98,.09,.09,.9))
    # 75 毫米车体炮
    a([(1.95,1.28),(1.95,1.74),(2.78,1.62),(2.86,1.34)],.7); T.append(bar(2.6,1.42,3.42,1.47,.19,.15,.65))
    # APX-4 炮塔
    a([(-.72,1.96,1),(-.80,2.18),(-.60,2.46),(-.30,2.60,1),(.42,2.58),(.86,2.42),(1.0,2.12),(.94,1.96,1)],.7,1); a([(-.42,2.56,1),(-.40,2.74),(-.18,2.83),(.10,2.80),(.22,2.56,1)],.5,1); a([(.80,2.08),(.86,2.42),(1.16,2.38),(1.18,2.12)],.85); T.append(bar(1.1,2.25,2.28,2.29,.12,.095,.8)); a([(-.62,2.12),(-.55,2.38),(-.18,2.42),(-.16,2.12)],.78)
    T.append(bar(-2.45,1.9,-3.05,1.72,.13,.13,.4)); T.append(bar(-2.9,.9,-3.35,.82,.12,.1,.4))
    return style('b1',np.concatenate(T),**{**TK,'dz':(.045,.03),'ml':(60,40)})
J['b1']=b1
# ---- 1897 年式 75 毫米炮（米）
def m75():
    T=[]; a=lambda P,z,c=0: T.append(ext(curve(P) if c else P,z)); t=np.radians(6); ux,uy=np.cos(t),np.sin(t); X,Y=-.05,1.02
    R2=lambda P:[(X+u*ux-v*uy,Y+u*uy+v*ux) for u,v in P]
    a(R2([(-.72,-.10),(-.72,.11),(-.5,.13),(.15,.12),(.2,.095),(1.72,.07),(1.75,.085),(1.98,.085),(1.98,-.075),(1.75,-.075),(1.72,-.06),(.2,-.07)]),1); a(R2([(-.60,-.30),(-.60,-.13),(1.22,-.11),(1.30,-.16),(1.30,-.22),(1.18,-.27)]),1.12); a(R2([(1.62,-.16),(1.66,-.05),(1.84,-.05),(1.88,-.16)]),1.1)
    a([(-.15,.86),(-.38,.52),(-2.55,.0),(-2.82,.0),(-2.78,.16),(-.45,.86)],.8); a([(-2.95,-.10),(-2.62,-.02),(-2.52,.12),(-2.62,.22),(-2.80,.12)],.95); T.append(bar(-2.25,.17,-2.45,.48,.05,.05,.7))
    a([(.36,.42),(.30,1.0),(.16,1.52),(.23,1.54),(.42,1.02),(.46,.42)],1.5); a([(-.02,.66),(-.02,.92),(.32,.98),(.32,.66)],1.05)
    T.append(bar(-.75,.80,-1.02,1.0,.035,.035,.5)); T.append(disc(-1.03,1.01,.06,.5))
    T+=spokes(.10,.667,.667,2.2,14,.062,.87)
    return style('fr75',np.concatenate(T),**{**TK,**GN,'opn':3})
J['m75']=m75

# ---- 步兵（厘米，分层；数字越大越靠近观察者）
import shapely, shapely.geometry as sg
from shapely.ops import unary_union
def tr(P,z):
    T=[]
    for g in (P.geoms if hasattr(P,'geoms') else [P]):
        for t in shapely.constrained_delaunay_triangles(g).geoms: T.append(np.column_stack([np.array(t.exterior.coords)[:3,:2],np.full(3,z)]))
    return np.array(T)
def limb(*p,s=1.6):
    H=[sg.MultiPoint([(x+r*np.cos(a),y+r*np.sin(a)) for x,y,r in q for a in np.linspace(0,6.283,40,endpoint=False)]).convex_hull for q in zip(p,p[1:])]
    return unary_union(H).buffer(s).buffer(-2*s).buffer(s)
def pg(P,c=1): return sg.Polygon(curve(P) if c else P).buffer(0)
def place(P,x,y,a,k=1): return shapely.affinity.translate(shapely.affinity.scale(shapely.affinity.rotate(P,a,origin=(0,0)),k,k,origin=(0,0)),x,y)
def pl(L,x,y,a): t=np.radians(a); return [(x+u*np.cos(t)-v*np.sin(t),y+u*np.sin(t)+v*np.cos(t)) for u,v in L]
import shapely.affinity
RIF={'kar':dict(b=[(-35,-9.5,1),(-35.6,-3),(-35,3.0,1),(-20,2.2),(-10,.6),(-6,1.6,1),(-1,2.6,1),(8,2.9,1),(9,2.4,1),(56,1.9,1),(57,1.4,1),(76,1.2,1),(76,-.5,1),(57,-.6,1),(56,-2.0,1),(9,-3.0,1),(1,-3.6,1),(-5,-3.4),(-8.5,-4.9),(-12,-4.6),(-20,-6.4)],x=[[(-3,-3.2),(-2.6,-6.2),(2.6,-6.2),(3.2,-3.2),(2,-3.2),(1.6,-5.3),(-1.6,-5.3),(-1.8,-3.2)],[(73.5,1),(73.8,4.2),(75.2,4.2),(75.6,1)],[(12,2),(12.6,3.9),(19,2.9),(19,2)],[(-4.6,1.4),(-6.6,-.6),(-5.6,-1.6),(-3.4,.6)]],l=[[(38,2.1),(38,-2.6)],[(54.5,2),(54.5,-2.1)],[(-1,.9),(8,.9)]],h=43,sl=[(-24,-6),(-8,-11),(14,-10),(38,-3)]),
'mas':dict(b=[(-34,-10,1),(-34.6,-4),(-34,2.6,1),(-20,1.6),(-12,.2),(-9,-.2,1),(-8,2.4,1),(6,3.0,1),(8,2.4,1),(46,2.0,1),(47,1.5,1),(68,1.3,1),(68,-.4,1),(47,-.6,1),(46,-2.2,1),(8,-3.2,1),(6,-4.6,1),(-3,-4.8,1),(-7,-3.6),(-10,-5.2),(-13,-4.8),(-20,-6.8)],x=[[(-6,-4),(-5.4,-7),(-.6,-7),(0,-4.4),(-1,-4.4),(-1.5,-6.1),(-4.6,-6.1),(-5,-4)],[(65,1.2),(65.4,4),(67,4),(67.4,1.2)],[(-9,2),(-8.6,4),(-5,3.6),(-5,2)],[(-3,1.6),(-1.6,-2.2),(-.2,-1.8),(-1.4,1.8)]],l=[[(8,2.6),(8,-3.4)],[(43.5,2),(43.5,-2.4)],[(6,-1),(-8,-.6)]],h=36,sl=[(-24,-6.5),(-8,-12),(12,-11),(34,-3.2)]),
'gar':dict(b=[(-34,-9.5,1),(-34.6,-3.5),(-34,2.4,1),(-20,1.6),(-11,.4),(-8,2.0,1),(8,3.0,1),(10,2.6,1),(44,2.4,1),(45,1.6,1),(73,1.2,1),(73,-1.6,1),(66,-1.8,1),(58,-1.2,1),(45,-2.4,1),(8,-3.4,1),(2,-3.8,1),(-6,-3.6),(-9,-5.2),(-13,-4.8),(-20,-6.8)],x=[[(-4,-3.4),(-3.6,-6.2),(1.4,-6.2),(2,-3.6),(1,-3.6),(.6,-5.3),(-2.6,-5.3),(-3,-3.4)],[(68,1),(68.4,3.8),(70.4,3.8),(70.8,1)],[(-8,1.6),(-7.6,3.4),(-4,3.6),(-3.6,2)]],l=[[(26,2.4),(26,-2.9)],[(44.5,2.2),(44.5,-2.2)]],h=36,sl=[(-24,-6),(-8,-11),(12,-11),(36,-3)]),
'smle':dict(b=[(-33,-9.5,1),(-33.6,-4),(-33,2.6,1),(-20,1.8),(-11,.2),(-7,1.6,1),(-2,2.8,1),(8,3.0,1),(66,2.6,1),(70,3.4,1),(72,3.0,1),(72,-1.8,1),(66,-2.2,1),(9,-3.4,1),(7,-7.4,1),(-1,-7.0,1),(-1.6,-3.6,1),(-10,-5.0),(-13,-4.6),(-20,-6.6)],x=[[(-7,-3.4),(-6.6,-6),(-2.4,-6),(-1.6,-3.6),(-2.6,-3.6),(-3,-5.2),(-5.6,-5.2),(-6,-3.4)],[(12,2.6),(12.6,4.4),(18,3.4),(18,2.6)],[(-3.4,1.6),(-5.2,-.8),(-4,-1.8),(-1.8,.8)]],l=[[(34,2.6),(34,-2.9)],[(65,2.6),(65,-2.2)]],h=40,sl=[(-24,-6),(-6,-12),(14,-11),(42,-3)]),
'ari':dict(b=[(-35,-9,1),(-35.6,-3),(-35,2.8,1),(-20,1.8),(-11,.4),(-7,1.6,1),(-2,3.4,1),(8,3.4,1),(9,2.4,1),(66,1.9,1),(67,1.4,1),(90,1.1,1),(90,-.4,1),(67,-.6,1),(66,-1.9,1),(9,-3.0,1),(1,-3.6,1),(-6,-3.4),(-9,-4.8),(-13,-4.4),(-20,-6.2)],x=[[(-3,-3.2),(-2.6,-5.8),(2.4,-5.8),(3,-3.2),(2,-3.2),(1.6,-4.9),(-1.6,-4.9),(-1.8,-3.2)],[(87,1),(87.3,3.8),(88.7,3.8),(89,1)],[(18,2),(18.6,3.6),(24,2.8),(24,2)],[(-4,1.6),(-6,-.6),(-5,-1.6),(-2.6,.8)]],l=[[(38,2.1),(38,-2.6)],[(64.5,2),(64.5,-2)]],h=43,sl=[(-26,-5.8),(-6,-11),(18,-10),(46,-2.6)]),
'mos':dict(b=[(-36,-9,1),(-36.6,-3),(-36,2.8,1),(-20,1.8),(-11,.4),(-7,1.4,1),(-2,2.6,1),(8,2.8,1),(9,2.3,1),(74,1.7,1),(75,1.3,1),(87,1.1,1),(87,-.4,1),(75,-.5,1),(74,-1.8,1),(12,-2.8,1),(9,-6.0,1),(2,-5.6,1),(-1,-3.4,1),(-10,-3.6),(-20,-5.8)],x=[[(-6,-3.2),(-5.4,-6),(-.6,-6),(1,-4),(0,-3.4),(-1.4,-5.1),(-4.6,-5.1),(-5,-3.2)],[(84,1),(84.3,3.8),(85.8,3.8),(86.2,1)],[(-3.4,1.4),(-5.2,-1),(-4,-1.8),(-1.8,.8)],[(82,2.2),(88,2.6),(130,1.3),(130,.8),(88,1.4),(82,1.2)]],l=[[(38,2),(38,-2.4)],[(66,1.8),(66,-2)]],h=46,sl=[(-26,-5.5),(-6,-11),(20,-10),(50,-2.4)])}
def _h(P,ox,oy,k,flip=False,rot=0,X=25.9,Y=157.6):
    q=np.array([(x,y) for x,y,*_ in P],float); q=np.column_stack([(ox-q[:,0] if flip else q[:,0]-ox)/k,(oy-q[:,1])/k])
    t=np.radians(rot); q=q@np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]]); return [(X+a,Y+b)+tuple(r[2:]) for (a,b),r in zip(q,P)]
TR=json.load(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'trace.json')))
# 钢盔最终形状与位置：单位厘米，直接是调整窗口导出的结果（helmets.json）。n=轮廓点（第三项 1 为尖角），l=白线
HEL=json.load(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'helmets.json')))
HEAD=_h(TR['ger_head'],1045,740,37)
def head(full):
    P=[q for q in HEAD]; n=[i for i,q in enumerate(P) if abs(q[0]-4.3)<.35 and abs(q[1]-154.6)<.4][0]
    return pg(P[:n+1]+([(3.5,156.8),(3.0,159.6),(3.4,163.2),(5.2,167.0),(8.8,170.2),(13.2,171.6),(18.0,170.4),(21.6,167.4)] if full else P[n+1:]))
def soldier(k,helm,coat,rifle,kit):
    T=[];ST=[]; zl=[0]; A=lambda P,z:(T.append(tr(P,z)),zl.__setitem__(0,z)); L=lambda f,*q: ST.append((f,q,zl[0]))
    # 远侧（左）臂
    A(limb((10,137,7),(24,112,5.4),(41,115.5,3.9)),1)
    # 腿：远侧腿在前，近侧腿在后蹬地
    if coat=='coat': legF=limb((5,86,9),(23,53,7.4),(20.5,30,5.8),(18.5,12,4.6)); legN=limb((-3,86,9.4),(-10,52,7.6),(-25,32,6),(-36,17,4.6))
    else: legF=limb((5,90,9.6),(24,54,7.6),(21.5,32,6),(19,12,4.8)); legN=limb((-3,90,10),(-10,53,7.8),(-24,33,6.2),(-35.5,17.5,4.8))
    A(legF,2); A(legN,3)
    bootF=pg([(13,14,1),(13.2,6),(12.6,0,1),(43,0,1),(43.4,3.4),(39.5,6.4),(31,8.6),(25.5,13,1)]); bootN=pg([(-42.5,20,1),(-41.5,12),(-32,2.2),(-26,-.3,1),(-17.5,-.6,1),(-16.6,2),(-20.5,6),(-27,12),(-29.5,19.5,1)])
    if kit in('us','uk'):
        for A_,z in((pg([(12.8,9,1),(13.8,33,1),(28.2,35,1),(25.6,10,1)] if kit=='us' else [(12.8,10,1),(13.4,23,1),(26.8,25,1),(25.6,11,1)]),2.7),(pg([(-42.2,17,1),(-31.6,37.5,1),(-19,33,1),(-28.6,12,1)] if kit=='us' else [(-42.2,17,1),(-36.4,28.4,1),(-23.2,23.6,1),(-28.6,12,1)]),3.7)): A(A_,z)
        if kit=='us': [L(.7,(24.6,y),(26.4,y+.4)) for y in(15,20,25,30)]
    elif kit=='ger' or kit=='sov':
        bootF=bootF.union(pg([(12.8,8,1),(14,34,1),(28.5,36,1),(25.8,9,1)])).buffer(.8).buffer(-.8); bootN=bootN.union(pg([(-42.5,16,1),(-31.5,38.5,1),(-18.6,33.5,1),(-28.6,11,1)])).buffer(.8).buffer(-.8)
        L(.7,(13.8,13),(20,11.6),(25,12.8)); L(.7,(-41,17.4),(-36,14.2),(-31.4,14.2))
    else:
        for y in(17,22,27,32,37,42): t=(y-12)/30; L(.75,(13.2+t*1.8,y-1.6),(20+t*1.6,y+.2),(27+t*2.4,y+2.6))
        for u in np.linspace(.12,1,6): x,y=-35.5+u*17,17+u*21; L(.75,(x-6.6,y+2.8),(x,y+1),(x+5.6,y-4))
    L(.6,(13.6,2.4),(43.2,2.4)); L(.6,(-41.6,15.6),(-31.4,4.6),(-17,1.6))
    A(bootF,2.6); A(bootN,3.6)
    if coat!='coat': L(.8,(20,60),(26,57.5),(31,58)); L(.7,(22,50.5),(28.5,51.5)); L(.8,(-16,60),(-9,57.5),(-3.6,58.5)); L(.7,(-17,51),(-9.5,50.2))
    # 躯干
    if coat=='tunic': body=pg([(2,146.5,1),(-5,142.5),(-9.8,133),(-10.4,118),(-8.6,101),(-10.6,90),(-11.6,77.5,1),(1,75.6),(15.8,78,1),(14.8,90),(13.2,101),(16.6,118),(17.6,131),(14.4,142),(11,147,1)])
    elif kit=='fr': body=pg([(2,146.5,1),(-5.6,142.5),(-10.6,133),(-11.2,118),(-9.2,101),(-13.6,84),(-20.5,57,1),(-9,53.6),(-1.6,57.6),(3.6,72,1),(9.6,55,1),(19,54.6),(27.4,60,1),(19.6,84),(14,101),(17.4,118),(18.4,131),(15,142),(11,147,1)])
    else: body=pg([(2,146.5,1),(-5.6,142.5),(-10.6,133),(-11.2,118),(-9.2,101),(-14,80),(-24,44,1),(-8,38.6),(8,41),(17,44),(26,42.4,1),(20.6,72),(14,101),(17.4,118),(18.4,131),(15,142),(11,147,1)])
    A(body,4)
    L(1.25,(-9,102.6),(3,100.4),(13.6,102.4)); L(1.25,(-9,98.6),(3,96.4),(13.8,98.4))
    if coat=='tunic': L(.8,(6.4,96),(7,86),(6,76)); L(.7,(-3,94),(-4.4,84)); L(.7,(12.4,120),(9.8,112),(10.4,105))
    elif kit=='fr': L(1,(-8.6,95),(-13,76),(-18.6,59.5)); L(1,(12.6,95),(17,78),(24.4,61.4)); L(.9,(3.4,95),(3.6,72)); L(.7,(-3.4,93),(-5.6,72),(-8,58)); L(.7,(8.8,92),(10.6,74),(14.8,58))
    else: L(1,(6,95),(8.6,66),(9.4,42)); L(.75,(-4,93),(-8.6,64),(-12.4,42)); L(.75,(11.6,92),(16,64),(18.6,45))
    # 头
    A0,L0=A,L; A=lambda P,z:A0(shapely.affinity.translate(P,-1.1,-1.7) if z>5.05 or z==5 else P,z); L=lambda f,*q:L0(f,*[(x-1.1,y-1.7) for x,y in q])
    A(head(True),5)
    if kit=='sov': A(pg([(-1.4,140.6,1),(1.8,148.2,1),(8,148.0),(14.6,146.4,1),(17.0,140.8,1)]),5.05)
    else: A(pg([(-.6,140.8,1),(2.0,147.6,1),(8,147.4),(14.4,145.8,1),(16.2,140.8,1)]),5.05)
    L(.8,(13.6,163.4),(15.2,157.6),(17.4,152.4),(20.9,148.8))   # 帽带在盔下面，露出多少由盔沿决定
    if helm in HEL:
        h=HEL[helm]; A0(pg(h['n']),6); [L0(w,*q) for w,q in h['l']]
    A,L=A0,L0
    # 装具
    if kit=='ger':
        A(place(sg.box(-14,-6.4,12,6.4).buffer(1.2),-15,104,-24),4.8); A(place(sg.box(12.4,-7.2,15.4,7.2).buffer(.5),-15,104,-24),5.0); [L(.7,*pl([(u,-7.4),(u,7.4)],-15,104,-24)) for u in(-9,-3,3)]
        A(pg([(-10.6,97,1),(-11.6,82),(-9,80.4),(1.4,80.4),(3.4,82),(3,97,1)]),5.2); L(.8,(-10.4,91),(2.8,91)); A(limb((-6,90,4.2),(-5.6,80,4.6)),5.8); L(.7,(-10,86),(-1.4,86)); L(1,(3.8,145.6),(6.6,132),(3.8,116),(-7.6,103))
        A(pg([(8.4,104.6,1),(8.6,94.6,1),(18.6,94.6,1),(18.8,103,1),(17.6,105.6,1)],0),5.2); L(.7,(13.4,105),(13.4,94.6)); L(.7,(8.6,100.8),(18.8,100.8))
    elif kit in('us','uk','jp'): pass
    elif kit=='fr':
        A(sg.box(-28.6,107,-10.4,134).buffer(1),3.4); A(pg([(-30.6,137.6),(-27,142.6),(-14,143),(-8,139),(-9,133.6),(-14,131.8),(-27,131.8)]),3.8); [L(.8,(x,107),(x,132)) for x in(-24,-15.4)]; [L(.8,(x,132),(x,143)) for x in(-24,-15.4)]; L(.7,(-28.6,120),(-11,120))
        A(pg([(-19.6,100,1),(-20.4,84),(-17.4,81.6),(-3.6,81.6),(-1.4,84),(-1.6,99,1)]),5.2); L(.9,(-19.8,93.4),(-1.6,93)); L(.7,(-10.8,93),(-10.8,88.6)); L(1,(3.4,145.8),(6.4,132),(3,116),(-9.6,100)); L(1,(12.4,142),(4,124),(-7,108))
        A(pg([(8.6,105,1),(8.8,94,1),(19.6,94,1),(19.4,105,1)],0),5.2); L(.7,(8.8,101),(19.4,101))
    else:
        A(pg([(-11,137,1),(-20,137.6),(-27.6,130),(-29,116),(-25,106.4),(-11,107,1)]),3.4); A(pg([(-19.4,137),(-20.6,142.6),(-16.6,144),(-13.6,137.6)]),3.2); L(.8,(-27.4,121),(-18,118),(-11,119)); L(1,(3.4,145.8),(6.4,132),(3,116),(-8.6,104))
        A(pg([(-17.6,99,1),(-18.6,83.6),(-15,81.4),(-3.6,81.6),(-1.6,84),(-1.8,98,1)]),5.2); L(.9,(-18,92.6),(-1.8,92.4)); A(pg([(8.6,105,1),(8.8,95,1),(19.4,95,1),(19.2,105,1)],0),5.2)
    if kit in('us','uk','jp'):
        if kit!='jp': A(pg([(-11,134,1),(-21,135),(-25,129),(-25.6,113),(-22,108.6),(-11,109,1)]),3.4); L(.8,(-25,126),(-11,126.6)); L(.8,(-18,126),(-18,120))
        else: A(sg.box(-27,110,-10.4,133).buffer(1),3.4); A(pg([(-29,136.6),(-25.6,141),(-14,141.6),(-8.6,138),(-9.4,133),(-14,131),(-26,131)]),3.8); [L(.8,(x,132),(x,141.4)) for x in(-23,-15)]; L(.8,(-26.8,121),(-11,121))
        A(limb((-7,93,4.4),(-6.6,83,4.8)),5.8); L(.8,(-11.4,89),(-2.4,89)); L(1,(3.6,145.4),(6.5,132),(3.4,116),(-8.6,103))
        A(pg([(8.4,105,1),(8.6,94.6,1),(19,94.6,1),(18.8,105,1)],0),5.2); L(.8,(8.6,101.4),(19,101.4)); 
        if kit=='uk': A(pg([(8.6,121,1),(8.8,107,1),(18.6,107,1),(18.2,121,1)],0),5.3); L(.8,(8.8,116.6),(18.4,116.6))
    # 步枪
    R=RIF[rifle]; gx,gy,ga=(14.6,109,11); G=pg(R['b']); G=unary_union([G]+[pg(q,0) for q in R['x']]); A(place(G,gx,gy,ga),7)
    for q in R['l']: L(.7,*pl(q,gx,gy,ga))
    sl=np.array(R['sl']); t=np.linspace(0,1,24)[:,None]; bz=(1-t)**3*sl[0]+3*(1-t)**2*t*sl[1]+3*(1-t)*t*t*sl[2]+t**3*sl[3]; A(place(sg.LineString(bz).buffer(.75),gx,gy,ga),6.8)
    # 左手托护木（四指），近侧（右）臂与右手
    hx,hy=pl([(R['h']-10,-2.6)],gx,gy,ga)[0]
    A(limb((24,112,5.2),(hx-3,hy-3.4,4.0)),6.4); A(pg([(hx-6,hy-4.4),(hx-1,hy-5.8),(hx+5,hy-3.2),(hx+6.6,hy+.6),(hx+3,hy+2),(hx-4,hy+1.2)]),7.6)
    [L(.6,(hx+u,hy+1.6),(hx+u-.6,hy-2.2)) for u in(-1.6,1,3.4)]
    arm=limb((3.6,136,8.4),(-7.4,113,6.6),(10.5,107.6,4.4)); A(arm,8); A(pg([(8.6,111.4),(13.4,112.2),(17.4,110.2),(18.8,107),(16.4,104.2),(11,103.6),(8.4,105)]),8.6)
    L(.7,(14.4,111),(13.6,107.4)); L(.8,(-12,119),(-5.6,117.4),(-.6,119.6)); L(.7,(-3.4,109.4),(-1.2,113.4)); L(.8,(9.4,103.8),(8.8,111.8)); L(.8,(-3,139.6),(-4.6,133),(-3.4,127))
    return style(k,np.concatenate(T),dz=(.35,.35),dn=(-1,-1),lw=(6.2,3.4),ml=(20,14),fat=(1,0),strokes=ST)
J['gi']=lambda:soldier('ger_inf','ger','tunic','kar','ger')
J['ui']=lambda:soldier('us_inf','us','tunic','gar','us')
J['ki']=lambda:soldier('uk_inf','uk','tunic','smle','uk')
J['ji']=lambda:soldier('jp_inf','jp','tunic','ari','jp')
J['fi']=lambda:soldier('fr40','fr','coat','mas','fr')
J['si']=lambda:soldier('sov_inf','sov','coat','mos','sov')

# ---- 新加坡：九七式中战车、一式战、飓风
def chiha():
    k=5.52/46.29; W=[]
    for x,y,r in((-1.46,.84,.151),(.03,.906,.151),(1.44,.906,.151)): W+=[disc(x,y,r,1.16)]
    for x in(-1.752,-1.027,-.302,.363,1.088,1.813): W+=tyre(x,.352,.3,1.2,.74)
    W+=tyre(2.397,.836,.31,1.2,.7)+tyre(-2.397,.655,.31,1.2,.7)
    return s44('chiha','JPNChiHa.S3O','_fx|flare|wheels',k,extra=W,dz=(.10,.045),ml=(110,36))
J['chiha']=chiha
def ki43():
    q=tri(M+'JPNKi43.S3O','_fx|flare')[:,:,[2,1,0]].copy()*(8.92/73.9); q[:,:,2]*=-1; return style('ki43',q,**{**AIR,'dz':(.10,.05),'opn':3})
J['ki43']=ki43
J['hurri']=lambda:style('hurri',fg('hurricane-ver-29.ac','Propeller/|Disk|UC-|Light|Canopy|Glass|Cockpit/(Pilot|Cockpit-Frame|Pedal|Seat)|Front-Panel|Rain'),glass=fg('hurricane-ver-29.ac','HDR','Canopy-Main$|Canopy-Front$|Canopy-Main-Frame|Canopy-Frame-F'),**{**AIR,'opn':3})
def go(k): return save(J[k]())
if __name__=='__main__':
    import os; os.makedirs(R+'mdl/out',exist_ok=True)
    with Pool(4) as p:
        for r in p.imap_unordered(go,sys.argv[1:] or list(J)): print(*r,flush=True)

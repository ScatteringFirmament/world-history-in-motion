ROOT=__import__('os').environ.get('WHM_WORK','work')+'/'
# 中世纪以后的兵种：同一套骨骼与动作，头盔、帽子、火枪、盾按史料形状用旋转体和薄板拼
import sys; sys.path.insert(0,(ROOT+'mdl'))
from units import *
def lathe(P,sx=1.,sy=1.,n=28,cx=0,cy=0,tilt=0):
    """P=[(半径,高)…] 绕 z 轴"""
    a=np.linspace(0,2*np.pi,n+1); T=[]
    for (r0,z0),(r1,z1) in zip(P,P[1:]):
        for i in range(n):
            q=[(r0*np.cos(a[i]),r0*np.sin(a[i]),z0),(r0*np.cos(a[i+1]),r0*np.sin(a[i+1]),z0),(r1*np.cos(a[i+1]),r1*np.sin(a[i+1]),z1),(r1*np.cos(a[i]),r1*np.sin(a[i]),z1)]; T+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
    T=np.array(T,float); T[...,0]*=sx; T[...,1]*=sy
    if tilt: c,s=np.cos(np.radians(tilt)),np.sin(np.radians(tilt)); y,z=T[...,1].copy(),T[...,2].copy(); T[...,1]=y*c-z*s; T[...,2]=y*s+z*c
    T[...,0]+=cx; T[...,1]+=cy; return T
def box(x0,x1,y0,y1,z0,z1):
    v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]; F=[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)]; return np.array([[v[a],v[b],v[c]] for f in F for a,b,c in((f[0],f[1],f[2]),(f[0],f[2],f[3]))],float)
def tube(P,r,n=8):
    """沿折线的管子；r 可为列表"""
    P=np.array(P,float); r=r if hasattr(r,'__len__') else [r]*len(P); T=[]; ring=[]
    for i,p in enumerate(P):
        d=P[min(i+1,len(P)-1)]-P[max(i-1,0)]; d/=np.linalg.norm(d); u=np.cross(d,[1,0,0] if abs(d[0])<.8 else [0,1,0]); u/=np.linalg.norm(u); v=np.cross(d,u); a=np.linspace(0,2*np.pi,n,endpoint=False); ring.append(p+r[i]*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v))
    for A,B in zip(ring,ring[1:]):
        for i in range(n): j=(i+1)%n; T+=[[A[i],A[j],B[j]],[A[i],B[j],B[i]]]
    return np.array(T,float)
def plate2(P,y0,y1,plane='xz'):
    """多边形薄板，厚度方向 y"""
    import shapely.geometry as g,shapely
    p=g.Polygon(P).buffer(0); T=[]
    for t in shapely.constrained_delaunay_triangles(p).geoms:
        c=np.array(t.exterior.coords)[:3]
        for y in(y0,y1): T.append([(a,y,b) for a,b in c])
    c=np.array(p.exterior.coords)
    for a,b in zip(c,c[1:]): T+=[[(a[0],y0,a[1]),(b[0],y0,b[1]),(b[0],y1,b[1])],[(a[0],y0,a[1]),(b[0],y1,b[1]),(a[0],y1,a[1])]]
    return np.array(T,float)
cat=lambda *a:np.concatenate(a)
# ---- 头上（helmet 坐标：脸朝 -y，头顶约 z=.68，下巴约 -.08）
greathelm=lambda:cat(lathe([(.25,-.12),(.27,.1),(.27,.36),(.25,.66),(.02,.72)],1,1.18,cy=-.03),box(-.24,.24,-.36,-.3,.33,.37),tube([(0,-.36,-.1),(0,-.37,.62)],.03))
bascinet=lambda:cat(lathe([(.27,-.16),(.27,.2),(.26,.42),(.18,.66),(.06,.84),(.0,.9)],1,1.15,cy=.02),lathe([(.2,.05),(.13,.05),(0,.05)],1,1,cy=-.3,tilt=0),tube([(0,-.2,.14),(0,-.42,.13),(0,-.6,.1)],[.26,.16,.02],14))
kettle=lambda:lathe([(.46,.3),(.44,.33),(.27,.42),(.24,.6),(.12,.74),(0,.77)],1,1.1)
morion=lambda:cat(lathe([(.27,.32),(.26,.52),(.16,.72),(0,.8)],1,1.15),plate2([(-.0,0)]*0 or [(-.5,.42),(-.36,.3),(0,.24),(.36,.3),(.5,.42),(.38,.36),(0,.32),(-.38,.36)],-.28,.28)[...,[1,0,2]],plate2([(-.3,.55),(-.2,.86),(0,.98),(.2,.86),(.3,.55)],-.02,.02)[...,[1,0,2]])
def broadhat(): return cat(lathe([(.62,.44),(.6,.47),(.27,.46),(.24,.7),(.2,.76),(0,.77)],1,1.05,tilt=-6),tube([(.1,.1,.56),(.14,.36,.72),(.12,.62,.62),(.1,.78,.42)],[.05,.1,.09,.02],8))
def tricorne():
    crown_=lathe([(.26,.4),(.25,.62),(.15,.7),(0,.72)],1,1.12); a=np.radians([-90,30,150]); b=[(.5*np.cos(t),.56*np.sin(t),.42) for t in a]; T=[]
    for i in range(3):
        p,q=np.array(b[i]),np.array(b[(i+1)%3]); m=(p+q)/2; up=np.array([0,0,.32]); inn=-m*[1,1,0]*.15
        T+=[[p,q,p+up*.75+inn],[q,q+up*.75+inn,p+up*.75+inn],[p,q,m*[.4,.4,1]]]
    return cat(crown_,np.array(T,float))
bicorne=lambda:cat(lathe([(.26,.4),(.2,.6),(0,.66)],1,1.1),plate2([(-.62,.36),(-.4,.62),(-.1,.86),(.1,.86),(.4,.62),(.62,.36),(.3,.4),(0,.38),(-.3,.4)],-.16,.16))
shako=lambda:cat(lathe([(.26,.36),(.27,.5),(.31,.92),(.29,.95),(0,.95)],1,1.12),tube([(0,-.33,.9),(0,-.36,1.1),(0,-.34,1.32)],[.03,.07,.05]),plate2([(-.2,.38),(.2,.38),(.16,.3),(-.16,.3)],-.44,-.28))
bearskin=lambda:lathe([(.28,.34),(.36,.55),(.38,.85),(.32,1.08),(.18,1.2),(0,1.23)],1,1.1)
kepi=lambda:cat(lathe([(.26,.34),(.26,.5),(.23,.7),(0,.72)],1,1.12,tilt=6),plate2([(-.2,-.28),(.2,-.28),(.17,-.48),(-.17,-.48)],.36,.39)[...,[0,2,1]])
pickel=lambda:cat(lathe([(.3,.3),(.28,.4),(.25,.58),(.14,.72),(.05,.76),(.04,.8),(.0,1.02)],1,1.16),plate2([(-.2,-.28),(.2,-.28),(.16,-.46),(-.16,-.46)],.3,.33)[...,[0,2,1]])
turban=lambda:cat(lathe([(.24,.32),(.38,.4),(.42,.54),(.36,.7),(.2,.78)],1,1.05),lathe([(.18,.74),(.14,.92),(0,1.0)]))
mhelm=lambda:cat(lathe([(.27,.3),(.26,.45),(.17,.66),(.05,.8),(.03,1.02),(0,1.04)],1,1.15),lathe([(.27,.34),(.31,.02),(.33,-.14)],1,1.1,cy=.05))
furhat=lambda:lathe([(.3,.3),(.36,.42),(.35,.7),(.26,.8),(0,.82)],1,1.08)
crested=lambda:cat(lathe([(.27,.32),(.26,.5),(.16,.7),(0,.76)],1,1.18),plate2([(-.34,.56),(-.3,.9),(0,1.0),(.3,.9),(.4,.6),(.62,.28),(.5,.2),(.34,.5),(0,.76)],-.05,.05)[...,[1,0,2]])
sallet=lambda:lathe([(.3,.16),(.28,.4),(.2,.64),(0,.72)],1,1.35,cy=.08)
bun=lambda:lathe([(.05,.6),(.1,.68),(.08,.78),(0,.8)],cy=.12)
# ---- 手里
# 火枪：沿 -y，托在 weapon_R；长约 1.5 米（1 单位约 0.41 米）
def musket(L=3.5,bay=1): 
    o=[tube([(0,.55,-.12),(0,.1,.02),(0,-.25,.06)],[.1,.07,.055]),tube([(0,-.2,.07),(0,-L+.95,.07)],.045),tube([(0,-.2,.12),(0,-L+.75,.12)],.03),box(-.05,.05,-.2,.02,.1,.2)]
    if bay: o.append(tube([(0,-L+.8,.1),(0,-L-.15,.1)],[.03,.006]))
    return cat(*o)
rifle=lambda:musket(3.0,0)
def heater(w=.62,h=1.5): return plate2([(-w,.55),(-.3*w,.6),(.3*w,.6),(w,.55),(w,-.05),(.7*w,-.5),(0,-h+.5),(-.7*w,-.5),(-w,-.05)],.18,.24)
def kite(): return plate2([(-.5,.55),(-.3,.78),(0,.86),(.3,.78),(.5,.55),(.45,0),(0,-1.45),(-.45,0)],.18,.24)
roundsh=lambda r=.75:plate2([(r*np.cos(a),r*np.sin(a)) for a in np.linspace(0,2*np.pi,28,endpoint=False)],.18,.24)
pack=lambda:cat(box(-.32,.32,.05,.42,-.35,.3),tube([(-.36,.24,.4),(.36,.24,.4)],.13,12))
def wings():
    o=[]
    for s in(-1,1):
        P=[(s*.3,.2,-.5),(s*.34,.42,.4),(s*.34,.5,1.3),(s*.34,.25,2.0),(s*.34,-.35,2.35)]; o.append(tube(P,.05))
        for t in np.linspace(.12,1,15):
            i=min(3,int(t*4)); f=t*4-i; p=np.array(P[i])*(1-f)+np.array(P[i+1])*f; d=np.array([0,.55-.9*max(0,t-.6),.18+.5*t]); d=d/np.linalg.norm(d)*.62; o.append(plate2([(0,0)]*0 or [(-.06,0),(.06,0),(.045,.62),(-.045,.62)],-.01,.01)@np.eye(3)*0+np.array([[p+[0,-.05,0],p+[0,.05,.1],p+d]])if 0 else np.array([[p+[0,-.07,-.03],p+[0,.07,.05],p+d],[p+[0,-.07,-.03],p+d,p+d+[0,-.1,-.02]]]))
    return cat(*o)
def man(body,an,t,yaw,P,parts=(),beard=None,scale=1):
    """parts: [(挂点, 三角形或演员路径)]"""
    f=find(body,'meshes'); W=anim(find(an,'animation'),t); q,pt=mesh(f,W); T=[q]
    for k,g in [('head','props/units/heads/new/head_hele_b.xml')]+list(P):
        m=pt(k); g=actor(g,skip='beard' if beard is None else None) if isinstance(g,str) else g
        if m is None: print('无挂点',k); continue
        T.append((np.concatenate([g,np.ones((*g.shape[:2],1))],2)@m.T)[...,:3])
    return np.concatenate(T)
def rider(body,an,t,P,yaw=90,hm='skeletal/horse_lusitano.dae',ha='quadraped/horse_gallop.dae',ht=.3,ex=None):
    W=anim(find(ha,'animation'),ht); q,pt=mesh(find(hm,'meshes'),W); m=pt('rider'); r=man(body,an,t,0,P); r=(np.concatenate([r,np.ones((*r.shape[:2],1))],2)@m.T)[...,:3]
    k=actor('props/horse/cav_rein_leather.xml',W=W,root=True); L=[q,r]+([k] if len(k) else [])
    if ex is not None: L.append(ex)
    return view(cat(*L),yaw)
BD='skeletal/new/m_armor_tunic_short_sleeves.dae'; BP='skeletal/new/m_pants_tunic_short.dae'; BL='skeletal/new/m_armor_tunic_long_sleeves.dae'; AR='biped/infantry/'; X=AR+'crossbowman/attack_ranged.dae'
W_='props/units/weapons/'
V={}
V['longbow']=lambda:view(man(BD,AR+'archer/attack_ranged.dae',.5,0,[('helmet',kettle()),('weapon_L',W_+'bow_long_indian.xml')]),50)
V['xbow']=lambda:view(man(BD,X,.3,0,[('helmet',kettle()),('weapon_R',W_+'crossbow/han_nu.xml')]),60)
V['manarms']=lambda:view(man(BD,AR+'swordsman/attack_melee_2h_01.dae',.25,0,[('helmet',bascinet()),('weapon_R',W_+'spatha.xml')]),60)
V['crusader']=lambda:view(man(BL,AR+'swordsman/idle_ready_shield_01.dae',.2,0,[('helmet',greathelm()),('weapon_R',W_+'spatha.xml'),('shield_arm',heater())]),50)
V['knight']=lambda:rider(BL,RC+'spearman/attack_melee_shield_01.dae',.3,[('helmet',greathelm()),('weapon_R',W_+'spear_lance_cavalry_reverse.xml'),('shield_arm',heater())])
V['knight15']=lambda:rider(BD,RC+'spearman/attack_melee_01.dae',.3,[('helmet',bascinet()),('weapon_R',W_+'spear_lance_cavalry_reverse.xml')])
V['mongol']=lambda:rider(BL,RC+'archer/attack_ranged_hip.dae',.5,[('helmet',mhelm()),('weapon_L',W_+'bow_recurve.xml')],hm='skeletal/pony.dae')
V['mamluk']=lambda:rider(BL,RC+'spearman/attack_melee_shield_01.dae',.3,[('helmet',turban()),('weapon_R',W_+'spear_lance_cavalry_reverse.xml'),('shield_arm',roundsh(.62))])
V['hussar_w']=lambda:rider(BD,RC+'spearman/attack_melee_01.dae',.3,[('helmet',crested()),('weapon_R',W_+'sarissa.xml'),('back',wings())])
V['pike']=lambda:view(man(BP,AR+'pikeman/idle_ready_01.dae',.2,0,[('helmet',morion()),('weapon_R',W_+'sarissa.xml')]),50)
V['musk17']=lambda:view(man(BD,X,.3,0,[('helmet',broadhat()),('weapon_R',musket(3.8,0))]),70)
V['line18']=lambda:view(man(BD,X,.3,0,[('helmet',tricorne()),('weapon_R',musket()),('back',pack())]),70)
V['line_nap']=lambda:view(man(BD,X,.3,0,[('helmet',shako()),('weapon_R',musket()),('back',pack())]),70)
V['grenadier']=lambda:view(man(BD,X,.3,0,[('helmet',bearskin()),('weapon_R',musket()),('back',pack())]),70)
V['kepi']=lambda:view(man(BD,X,.3,0,[('helmet',kepi()),('weapon_R',musket(3.3)),('back',pack())]),70)
V['pickel']=lambda:view(man(BD,X,.3,0,[('helmet',pickel()),('weapon_R',musket(3.2)),('back',pack())]),70)
V['cuirass']=lambda:rider(BD,'biped/rider/cavalry/generic/attack_melee_01.dae',.3,[('helmet',crested()),('weapon_R',W_+'spatha.xml')])
V['dragoon']=lambda:rider(BD,'biped/rider/cavalry/generic/attack_melee_01.dae',.3,[('helmet',tricorne()),('weapon_R',W_+'spatha.xml')])
V['cossack']=lambda:rider(BL,RC+'spearman/attack_melee_01.dae',.3,[('helmet',furhat()),('weapon_R',W_+'spear_lance_cavalry_reverse.xml')])
if __name__=='__main__':
    K=sys.argv[1].split(',') if len(sys.argv)>1 else list(V)
    def go(k):
        try: return V[k]()
        except Exception as e: import traceback; print(k,repr(e),traceback.format_exc()[-400:]); return np.eye(3)[None]*1.
    with Pool(4) as p: L=p.map(go,K)
    n=len(L)//2+1; quick(L[:n],R+'mdl/q.png',230); quick(L[n:],R+'mdl/q2.png',230)

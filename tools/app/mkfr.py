ROOT=__import__('os').environ.get('WHM_WORK','work')+'/'
# fr/fronts.txt + 海岸 + 阵营 -> app/data/zones.js（战线、占领区、控制区要用的数据）
import json,re,subprocess,os,math
from shapely.geometry import Polygon,MultiPolygon,Point,box
from shapely.ops import unary_union
R=ROOT; APP=os.environ.get('WAPP','app')
D=json.loads(subprocess.check_output(['node','-e',"const d=require('./bld/dump.js'),s=require('./bld/side.js');const o={};for(const k in d.SCENES){const c=d.SCENES[k];o[k]={st:c.st.map(q=>q.pid||k),n:c.st.length,cl:c.o.filter(x=>'way blk'.includes(x.k)).map(x=>x.c)}}console.log(JSON.stringify({s:o,side:s,P:d.PATCH}))"],cwd=R)); SC=D['s']; SIDE=D['side']; PAT=D['P']
MAN=dict(plassey1757={'#8a7f2c':'B'},gallipoli1915={'#2b4f9e':'A'},solferino1859={'#3f7350':'A'},leipzig1813={'#3a3f45':'A','#3f7350':'A','#2f6ea5':'A'},chaeronea338={'#5b7f8c':'B'},milvian312={'#7b3a7e':'A','#a8322d':'B'},breitenfeld1631={'#3f7350':'A'},marchfeld1278={'#3f6b4c':'A'},avar626={'#7b3a7e':'A'},talas751={'#7a4a2a':'A'},levounion1091={'#b8860b':'A','#7a4a2a':'B'},kalka1223={'#b8860b':'B'},nicopolis1396={'#a5342a':'B'},siege718={'#7a4a2a':'B'},constantinople={'#8ea0e6':'B'},kursk={'#17191c':'A','#a3121b':'B'},yellow={'#5a6067':'A','#234a9c':'B','#17191c':'A'},singapore={'#8ea0e6':'B'},fourth={'#2f5a9e':'A'},hundred={'#7a4f86':'A'},orleans={'#7a4f86':'B'},frederick={'#3f7350':'B','#2f6ea5':'B'},somme={'#23408a':'A'},stalingrad={'#7d6a3a':'B'},chalons={'#3f6b4c':'A'},roncevaux={'#7a4a2a':'A'},bouvines={'#a83a2c':'B'},crecy={'#5b6b73':'B'},blenheim={'#8a6a1f':'A'})
for k,v in MAN.items(): SIDE.setdefault(k,{}).update(v)
json.dump(SIDE,open(R+'bld/side.json','w')); print(subprocess.check_output(['node','bld/face.js'],cwd=R).decode().split('\n')[0],'个剪影换向'); FACE=json.load(open(R+'bld/face.json'))
T=json.load(open(R+APP+'/data/borders.json')); G=T['objects']['p']['geometries']; A=T['arcs']; tr=T.get('transform')
def arc(i):
    a=A[~i if i<0 else i]; o=[]; x=y=0
    for p in a:
        if tr: x+=p[0]; y+=p[1]; o.append((x*tr['scale'][0]+tr['translate'][0],y*tr['scale'][1]+tr['translate'][1]))
        else: o.append(tuple(p))
    return o[::-1] if i<0 else o
def geo(g):
    P=[g['arcs']] if g['type']=='Polygon' else g['arcs']; o=[]
    for p in P:
        r=[]
        for ring in p:
            q=[]
            for i in ring: q+=arc(i)[(1 if q else 0):]
            r.append(q)
        if len(r[0])>3: o.append(Polygon(r[0],r[1:]).buffer(0))
    return unary_union(o)
from functools import lru_cache
@lru_cache(None)
def at(y,x0,y0):
    for g in G:
        q=g['properties']
        if q['f']<=y<=q['t']:
            z=geo(g)
            if z.contains(Point(x0,y0)): return z
    print('没有国家',y,x0,y0); return Polygon()
def coast(pid):
    f=R+f"ter/coast_{PAT[pid].get('src',pid)}.json"
    if not os.path.exists(f): return None
    J=json.load(open(f))
    if not J: return None
    o=Polygon()
    for r in sorted((Polygon(r).buffer(0) for r in J if len(r)>3),key=lambda p:-p.area): o=o.symmetric_difference(r)
    return o
def land():
    import pickle,shapefile
    f=R+'ter/neland.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    P=[]
    for sr in shapefile.Reader(R+'ter/ne/ne_10m_land/ne_10m_land.shp').iterShapes():
        pr=list(sr.parts)+[len(sr.points)]; o=[]
        for i in range(len(pr)-1):
            r=Polygon(sr.points[pr[i]:pr[i+1]]).buffer(0); r=r.intersection(box(-30,-5,150,72))
            if not r.is_empty and r.area>.02: o.append(r.simplify(.01))
        P+=o
    z=unary_union(P); K=[]
    for sr in shapefile.Reader(R+'ter/ne/ne_10m_lakes/ne_10m_lakes.shp',encoding='utf-8').iterShapeRecords():
        if 'reservoir' in str(sr.record['featurecla']).lower(): continue
        q=list(sr.shape.parts)+[len(sr.shape.points)]
        if q[1]>3:
            r=Polygon(sr.shape.points[:q[1]]).buffer(0)
            if r.area>.1: K.append(r.simplify(.01))
    z=z.difference(unary_union(K)); pickle.dump(z,open(f,'wb')); return z
NE=None
def big_(z,a): return unary_union([p for p in (z.geoms if hasattr(z,'geoms') else [z]) if p.geom_type=='Polygon' and p.area>a])
def wide(pid,k=2.3):
    global NE
    NE=NE or land(); b=PAT[pid]['b']; w,h=(b[2]-b[0]),(b[3]-b[1]); B=box(*b); big=box(b[0]-w*k/2,b[1]-h*k/2,b[2]+w*k/2,b[3]+h*k/2); z=coast(pid); B0=box(b[0]+w*.004,b[1]+h*.004,b[2]-w*.004,b[3]-h*.004)
    inner=B0 if z is None else z.intersection(B0); return unary_union([inner,big_(NE.intersection(big).difference(B0).simplify(w/420),(w/110)**2)])
def rings(z,pid):
    w=PAT[pid]['v']; s=(w[2]-w[0]); d=max(2,min(5,int(round(3-math.log10(s)))+1)); z=z.simplify(s/900); o=[]
    for p in (z.geoms if hasattr(z,'geoms') else [z]):
        if p.geom_type!='Polygon' or p.area<(s/200)**2: continue
        o+=[[[round(a,d),round(b,d)] for a,b in r.coords[:-1]] for r in [p.exterior]+[i for i in p.interiors if Polygon(i).area>(s/60)**2]]
    return o
pts=lambda s:[[float(v) for v in p.split(',')] for p in s.split()]
def circ(c,km): x,y=c; k=km/111.2; return [[round(x+k*math.cos(a)/math.cos(math.radians(y)),4),round(y+k*math.sin(a),4)] for a in [i*math.pi/12 for i in range(24)]]
AR={}; FR={}; DROP={}
COL={}
RD=lambda n:open(R+'fr/'+n+'.txt').read()+(open(R+APP+'/'+n+'_more.txt').read() if os.path.exists(R+APP+'/'+n+'_more.txt') else '')   # 另一份应用可以多带自己的战线
MORE=open(R+APP+'/content.txt').read().split() if os.path.exists(R+APP+'/content.txt') else []
for f in [d+'/'+x for d in ['ev',*MORE] for x in os.listdir(R+d)]:
    for b in re.split(r'^=== ',open(R+f).read(),flags=re.M)[1:]:
        m=re.search(r'^@col (.*)$',b,re.M); COL[b.split('\n')[0].strip()]=dict(x.split('=') for x in m[1].split()) if m else {}
COL['yellow']=dict(U='#1f3b82',D='#45494e'); COL['kursk']=dict(R='#b5202a',D='#45494e')
for b in re.split(r'^=== ',RD('fronts'),flags=re.M)[1:]:
    L=b.split('\n'); id=L[0].strip(); C=COL[id]; FR[id]=[]; pl=[]; mi=[]; fl=[]; box_=None; spec=False; ocs=False
    for l in L[1:]:
        if l.startswith('clip'):
            for t in l[4:].split(';'):
                t=t.strip()
                if t=='*': ocs=True; continue
                if t.startswith('fill'): q=pts(t[4:]); fl.append(box(*q[0],*q[1])); continue
                if t.startswith('poly'): q=Polygon(pts(t[4:])).buffer(0); box_=q if box_ is None else box_.union(q); spec=True; continue
                m=re.match(r'^([+-])(-?\d{3,4}) (.*)$',t)
                if m: mode,yr,t=m[1],int(m[2]),m[3]; spec=True
                (pl if mode=='+' else mi).append(at(yr,*pts(t)[0]))
        elif l.startswith('drop'): DROP[id]=l[5:].split()
        elif l[:2] in ('t|','o|'):
            a=[x.strip() for x in l.split('|')]
            if a[0]=='t':
                st=[-1 if c=='-' else int(c) for c in a[3]]; p=pts(a[4]); FR[id].append(dict(k='ter',a=C.get(a[1],0),b=C[a[2]],s=st,p=p,close=pts(a[5]) if len(a)>5 else [],**({'n':a[6]} if len(a)>6 and a[6] else {})))
            else: st=[-1 if c=='-' else int(c) for c in a[2]]; c=circ(pts(a[3])[0],float(a[4])); FR[id].append(dict(k='ter',a=0,b=C[a[1]],s=st,p=c+c[:1],close=[],n='o'+a[3]))
    bg=[o for o in FR[id] if str(o.get('n')).startswith('bg')]; FR[id]=[dict(o,p=o['p']+o['p'][:1]) if str(o.get('n')).startswith('bg') else o for o in bg]+[o for o in FR[id] if not str(o.get('n')).startswith('bg')]
    for pid in dict.fromkeys(SC[id]['st']):
        z=wide(pid)
        if pl: z=z.intersection(unary_union(pl).buffer(.06))
        if mi: z=z.difference(unary_union(mi))
        if box_: z=z.intersection(box_)
        if fl: z=unary_union([z]+fl)
        AR[f'{id}/{pid}']=rings(z,pid)
# 其余战役：控制区只裁海岸
XO={}
for l in RD('zones').splitlines(1):
    a=l.strip().split('|')
    if len(a)==3 and a[1] in('on','off'): XO.setdefault(a[0],{})[a[1]]=a[2]
NAVAL='baekgang663 myeongnyang1597 riachuelo1865 yalu1894 sumter1861 opium1841 boxer1900 warsaw1944 medway1667 lexington1775 washington1814 santiago1898 jutland1916 preveza1538 chesma1770 navarino1827 suez1956 larochelle1628 hafrsfjord872 svolder1000 salamis480 actium31 spartacus lepanto armada trafalgar midway pearl britain40 kursk weser spain sluys1340 diu1509 leyte1944 coralsea1942 yashan1279 dannoura1185 poyang1363'.split(); ZN={}
for id,s in SC.items():
    if id=='singapore' or id in NAVAL: continue
    c={}
    for x in s['cl']: c[x]=c.get(x,0)+1
    sd=SIDE.get(id,{}); m={}
    for x,n in sorted(c.items(),key=lambda q:-q[1]):
        if x in sd: m.setdefault(sd[x],x)
    if s['st'][0] not in PAT: continue
    v=PAT[s['st'][0]]['v']; km=(v[2]-v[0])*111*math.cos(math.radians((v[1]+v[3])/2)); ZN[id]=dict(sd=sd,c=[m.get('A','#555'),m.get('B','#888')],**XO.get(id,{}))
    if id not in NAVAL:
        for pid in dict.fromkeys(s['st']):
            z=coast(pid)
            if z is not None: AR.setdefault('c/'+PAT[pid].get('src',pid),rings(z,pid))
XZ={}; CQ={}
for l in RD('zones').splitlines(1):
    if l.startswith('//') or not l.strip() or l.count('|')<3: continue
    a=[x.strip() for x in l.split('|')]
    if a[1]=='c': CQ.setdefault(a[0],[]).append(dict(c=a[2],s=[int(c) for c in a[3]],p=pts(a[4]),close=pts(a[5])))
    else: XZ.setdefault(a[0],[]).append(dict(sd=a[1],s=[int(c) for c in a[2]],r=float(a[3]),p=pts(a[4])))
J=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
ZF=R+APP+'/data/zones.js'; os.path.exists(ZF) and os.remove(ZF); open(ZF,'w').write('// 战线、占领区与控制区：由 content/fronts.txt 和各图的海岸生成\nwindow.ZONE='+J(ZN)+';\nwindow.CLIPS='+J(AR)+';\nfor(const [k,v] of Object.entries('+J(FACE)+'))for(const [i,f] of v)window.SCENES[k].o[i].f=f;\nfor(const [k,v] of Object.entries('+J(FR)+')){const s=window.SCENES[k],d=('+J(DROP)+')[k]||[];if(d[0]==="line")s.o=s.o.filter(o=>o.k!=="line"||o.v);s.o.unshift(...v);s.tf=1}\ndelete window.SCENES.kursk.front;\nfor(const [k,v] of Object.entries('+J(XZ)+'))window.SCENES[k].z=v;\nfor(const [k,v] of Object.entries('+J(CQ)+'))window.SCENES[k].cq=v;\n')
print(len(ZN),len(FR),len(AR),os.path.getsize(ZF)//1024,'KB',sum(len(r) for v in AR.values() for r in v)); print({k:sum(map(len,v)) for k,v in AR.items() if sum(map(len,v))>900})

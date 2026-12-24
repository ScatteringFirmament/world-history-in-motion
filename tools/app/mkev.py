ROOT=__import__('os').environ.get('WHM_WORK','work')+'/'
# ev/*.txt（紧凑格式）-> app/data/events2.js、scenes2.js、story2.js
import re,glob,json,sys,math,os
R=ROOT
OVL=sys.argv[1:4] if len(sys.argv)>3 else None   # 叠加的一份内容：文字目录 应用目录 后缀
PD_=(R+OVL[1]+'/data/') if OVL else R+'app/data/'
PATCH=json.loads(open(PD_+'patches.js').read().split('window.PATCH=')[1].split(';\n')[0]); SMK=set(json.loads(open(R+'app/data/sm.js').read().split('window.SM=')[1]))
FL=set(json.loads(re.search(r'window.FR=(\{.*?\})',open(R+'app/data/flags.js').read())[1])); old=open(R+'app/data/events.js').read(); OLD=set(re.findall(r"^\['(\w+)',",old,re.M)); KEYS={k[0] for k in json.load(open(R+'app/data/polities.json'))['keys']}
FAM=set(re.findall(r"[{,\n ]([A-Z]{2}):['\"]",open(R+'app/data/rel.js').read()))
if OVL and os.path.exists(PD_+f'rel{OVL[2]}.js'): FAM|=set(re.findall(r"[{,\n ]([A-Z]{2}):['\"]",open(PD_+f'rel{OVL[2]}.js').read()))
if OVL and os.path.exists(PD_+f'flags{OVL[2]}.js'): FL|=set(json.loads(re.search(r'FR,(\{.*?\})',open(PD_+f'flags{OVL[2]}.js').read())[1]))
if OVL and os.path.exists(PD_+f'sm{OVL[2]}.js'): SMK|=set(json.loads(re.search(r'SM,(\{.*\})\);',open(PD_+f'sm{OVL[2]}.js').read(),re.S)[1]))
err=[]
def two(s): 
    a,_,b=s.partition('/'); a,b=a.strip(),b.strip(); return [a,b or a]
def pt(s): a,b=s.split(','); return [float(a),float(b)]
def pts(s): return [pt(x) for x in s.split()]
def stg(s): return None if s.strip()=='*' else [int(c) for c in s.strip()]
def opts(s):
    o={'fl':set()}
    for t in s.split():
        if '=' in t: k,v=t.split('=',1); o[k]=v
        else: o['fl'].add(t)
    return o
def put(o,d):
    if d.get('s',0) is None: d.pop('s')
    o.append(d)
def rl(s):
    o=[]
    for j,t in enumerate(s.split(',')):
        t=t.strip()
        if not j and re.fullmatch(r'[A-Z]{2}( [A-Z]{2})*',t): o+=t.split(); continue
        m=re.match(r'^(.*?)((?: [A-Z]{2})*)$',t); m[1] in KEYS or err.append('无国家 '+m[1]); o+=[m[1]]+m[2].split()
    return o
EV=[];SC={};ST={};KEY={};BR={};REL={};WHO={}
def parse(txt,fn):
    for blk in re.split(r'^=== ',txt,flags=re.M)[1:]:
        my=re.search(r'^@meta ([^|]*)\|',blk,re.M)
        if (bool(my) and eval(my[1])>=1946)!=bool(OVL): continue
        L=blk.split('\n'); id=L[0].strip(); s=dict(o=[],st=[]); b={}; C={}; lang=None; T={}; P0=id; b_={}
        for n,l in enumerate(L[1:]):
            try:
                if l.startswith('@zh') or l.startswith('@en'): lang=l[1:3]; T[lang]=[]; continue
                if l.startswith('@') : 
                    lang=None; k,_,v=l[1:].partition(' '); v=v.strip()
                    if k=='meta':
                        y,dz,de,kd,tz,te,sz,se,ll,rel=[x.strip() for x in v.split('|')]; EV.append([id,eval(y),dz,de,kd,tz,te,sz,se,pt(ll),'','']); REL[id]=rel
                        for t in rel.split(','):
                            for q in t.split():
                                if len(q)==2 and q.isupper() and q not in FAM: err.append(f'{id}: 未知国家组 {q}')
                    elif k=='zb': EV[-1][10]=v
                    elif k=='eb': EV[-1][11]=v
                    elif k=='key': a,_,y=v.partition('|'); KEY[id]=a.strip(); s['key']=a.strip(); s['year']=int(y) if y else None
                    elif k=='note': s['note']=[x.strip() for x in v.split('|')] if '|' in v else two(v)
                    elif k=='pid': P0=v
                    elif k=='city': s['city']=1
                    elif k=='st':
                        a=[x.strip() for x in v.split('|')]; q=dict(n=two(a[0]),d=two(a[1]),y=eval(a[2]),l=two(a[3])); 
                        if len(a)>4: q['pid']=a[4]
                        elif P0!=id: q['pid']=P0
                        s['st'].append(q)
                    elif k=='col': C.update(x.split('=') for x in v.split())
                    elif k=='tags': b['tags']=[two(x) for x in v.split(',')]
                    elif k=='res': b['res']=two(v)
                    elif k in 'AB': 
                        a=[x.strip() for x in v.split(';')]; f,n_=a[0].split(' ',1); b[k]=dict(f=f,name=two(n_),p=[[(q:=[y.strip() for y in x.split('|')])[0],two(q[1]),two(q[2])] for x in a[1:]])
                        if f[0] not in 'b0' and f not in FL: err.append(f'{id}: 无旗 {f}')
                    elif k=='u':
                        a=[x.strip() for x in v.split('|')]; assert len(a)==7,a; b.setdefault('u',[]).append([a[0] if a[0]!='0' else 0]+[two(x) if x!='0' else 0 for x in a[1:6]]+[a[6] if a[6]!='0' else 0])
                        for q in(a[0],a[6]):
                            if q!='0' and q not in SMK: err.append(f'{id}: 无剪影 {q}')
                    elif k=='unote': b['note']=[x.strip() for x in v.split('|')] if '|' in v else two(v)
                    elif k=='loss': b['l']=[two(x) for x in v.split('|')]
                    elif k=='ev': a=[x.strip() for x in v.split('|')]; s.setdefault('ev',[]).append([two(a[0]),two(a[1])]+([1] if len(a)>2 else []))
                    elif k=='who': WHO[id]=[[(q:=[y.strip() for y in x.split('|')])[0],two(q[1]),two(q[2])] for x in v.split(';')]
                    else: err.append(f'{id}: 不认识 @{k}')
                    continue
                if lang: T[lang].append(l); continue
                if not l.strip() or l.startswith('//'): continue
                a=[x.strip() for x in l.split('|')]; k=a[0]; O=s['o']
                if k=='w':   # w|色|宽|阶段|点|标签|选项
                    p=pts(a[4]); q=opts(a[6]) if len(a)>6 else opts(''); c=C[a[1]]; put(O,dict(k='way',p=p,c=c,w=float(a[2]),s=stg(a[3]),**({'dash':'9 6'} if 'dash' in q['fl'] else {})))
                    if len(a)>5 and a[5]:
                        dx,dy=p[1][0]-p[0][0],(p[1][1]-p[0][1])*1.5; an='e' if dx>=abs(dy)*.8 else 's' if -dx>=abs(dy)*.8 else 'm'; D=dict(e=(-10,1),s=(10,1),m=(0,18 if dy>0 else -18))[an]
                        for f in 'esm':
                            if f in q['fl']: an=f; D=dict(e=(-10,1),s=(10,1),m=(0,-18))[f]
                        if 'd' in q: D=[float(x) for x in q['d'].split(',')]
                        put(O,dict(k='ul',at=p[0],t=two(a[5]),c=c,an=dict(e='end',s='start',m='middle')[an],dx=D[0],dy=D[1],s=stg(a[3]),**({'m_':q['k']} if 'k' in q else {})))
                    if 'i' in q:   # 沿线剪影 i=名,宽[,位置][,dx,dy][,f]
                        z=q['i'].split(','); t=float(z[2]) if len(z)>2 else .5; m=len(p)-1; j=min(m-1,int(t*m)); f=t*m-j; at=[p[j][0]*(1-f)+p[j+1][0]*f,p[j][1]*(1-f)+p[j+1][1]*f]; lf='f' in z[3:] or ('n' not in z[3:] and p[-1][0]<p[0][0]); nn=[x for x in z[3:] if x not in 'fn']
                        put(O,dict(k='ic',m=z[0],at=at,w=float(z[1]),dx=float(nn[0]) if nn else 0,dy=float(nn[1]) if len(nn)>1 else -24,s=stg(a[3]),**({'f':1} if lf else {}))); z[0] in SMK or err.append(f'{id}: 无剪影 {z[0]}')
                elif k=='b':  # b|色|阶段|编号|点|长,厚|角|标签|选项
                    q=opts(a[8]) if len(a)>8 else opts(''); L_,H=[float(x) for x in a[5].split(',')]; c=C[a[1]]; at=pt(a[4]); put(O,dict(k='blk',id=a[3],at=at,z=[L_,H],r=float(a[6]),c=c,s=stg(a[2]),**({'v':'c'} if 'cav' in q['fl'] else {'v':'g'} if 'gun' in q['fl'] else {})))
                    if len(a)>7 and a[7]:
                        an='e' if 'e' in q['fl'] else 's' if 's' in q['fl'] else 'm'; D=[float(x) for x in q['d'].split(',')] if 'd' in q else [0,-20] if an=='m' else [14 if an=='s' else -14,0]
                        put(O,dict(k='ul',at=at,t=two(a[7]),c=c,an=dict(e='end',s='start',m='middle')[an],dx=D[0],dy=D[1],s=stg(a[2]),**({'m_':q['k']} if 'k' in q else {})))
                elif k=='i': 
                    q=opts(a[5]) if len(a)>5 else opts(''); D=[float(x) for x in q['d'].split(',')] if 'd' in q else [0,0]; put(O,dict(k='ic',m=a[1],w=float(a[2]),s=stg(a[3]),at=pt(a[4]),dx=D[0],dy=D[1],r=float(q.get('r',0)),**({'f':1} if 'f' in q['fl'] else {}),**({'from':pt(q['from'])} if 'from' in q else {}))); a[1] in SMK or err.append(f'{id}: 无剪影 {a[1]}')
                elif k=='l': z=[float(x) for x in a[2].split(',')]; put(O,dict(k='lab',t=two(a[1]),z=z,ls=[z[0]*.2,1.6],s=stg(a[3]),at=pt(a[4]),**({'f':a[5]} if len(a)>5 and a[5] else {})))
                elif k=='g': q=opts(a[5]) if len(a)>5 else opts(''); put(O,dict(k='geo',t=two(a[1]),z=float(a[2]),s=stg(a[3]),at=pt(a[4]),r=float(q.get('r',0)),**({'dk':1} if 'dk' in q['fl'] else {})))
                elif k=='p':
                    q=opts(a[4]) if len(a)>4 else opts(''); an='e' if 'e' in q['fl'] else 'm' if 'm' in q['fl'] else 's'; D=[float(x) for x in q['d'].split(',')] if 'd' in q else dict(s=(8,5),e=(-8,5),m=(0,-10))[an]
                    put(O,dict(k='pt',t=two(a[1]),s=stg(a[2]),at=pt(a[3]),an=dict(e='end',s='start',m='middle')[an],dx=D[0],dy=D[1],**({'nd':1} if 'nd' in q['fl'] else {}),**({'dk':1} if 'dk' in q['fl'] else {})))
                elif k=='c': put(O,dict(k='cmd',f=a[1],c=C[a[2]],fl='' if a[3]=='0' else a[3],s=stg(a[4]),at=pt(a[5]),n=two(a[6]),r=two(a[7]))); a[3] in FL or a[3][0] in 'b0' or err.append(f'{id}: 无旗 {a[3]}')
                elif k=='x': put(O,dict(k='mk',s=stg(a[1]),at=pt(a[2]),t=two(a[3]) if len(a)>3 else ['',''],dx=[-34,-34],dy=0,an='end'))
                elif k=='a': put(O,dict(k='area',c=C[a[1]],s=stg(a[2]),p=pts(a[3])))
                elif k=='f': put(O,dict(k='line',c=C[a[1]],s=stg(a[2]),p=pts(a[3]),**({'v':a[4]} if len(a)>4 else {})))
                else: err.append(f'{id}: 不认识 {l[:40]}')
            except Exception as e: err.append(f'{fn} {id} 行{n+2}: {e!r} | {l[:70]}')
        if T: 
            ST[id]={k:[[p for p in (re.sub(r'\s*\n\s*','' if k=='zh' else ' ',x).strip() for x in re.split(r'\n\s*\n','\n'.join(z))) if p] for z in '\x00'.join(v).replace('\x00--\x00','\x01').split('\x01') for z in [z.split('\x00')]] for k,v in T.items()}
        if b: s['b']=b
        if s['st']:
            for k in('tags','res','A','B','u'): k in b or err.append(f'{id}: 缺 @{k}')
            for q in s['st']:
                if q.get('pid',id) not in PATCH: err.append(f"{id}: 无地形 {q.get('pid',id)}")
            for lg in ST.get(id,{}): len(ST[id][lg])==len(s['st']) or err.append(f"{id}: {lg} 文案 {len(ST[id][lg])} 段，阶段 {len(s['st'])}")
            SC[id]=s
        if KEY.get(id) and KEY[id] not in KEYS: err.append(f'{id}: 无国家 {KEY[id]}')
X=bool(OVL); OD=PD_; SFX=OVL[2] if X else '2'
if X: KEYS|={k[0] for k in json.load(open(PD_+'polities.json'))['keys']}
for f in sorted(glob.glob(R+'ev/*.txt')+(glob.glob(R+OVL[0]+'/[0-9]*.txt') if X else [])): parse(open(f).read(),f.split('/')[-1])
J=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
EV.sort(key=lambda e:e[1])
open(OD+'events'+SFX+'.js','w').write('// 由 content/*.txt 生成\nwindow.EVENTS.push(...'+J(EV)+".map(([id,y,dz,de,k,tz,te,sz,se,p,xz,xe])=>({id,y,k,p,zh:{d:dz,t:tz,s:sz,x:xz},en:{d:de,t:te,s:se,x:xe}})));\n"+
 'for(const [k,v] of Object.entries('+J(WHO)+'))window.EVENTS.find(e=>e.id===k).who=v;\nwindow.EVENTS.sort((a,b)=>a.y-b.y);\n'+
 'Object.assign(window.REL.ev,'+J({k:rl(v) for k,v in REL.items()})+');\n')
open(OD+'scenes'+SFX+'.js','w').write('// 由 content/*.txt 生成\nObject.assign(window.SCENES,'+J(SC)+');\nObject.assign(window.EVKEY,'+J({k:v for k,v in KEY.items()})+');\n')
open(OD+'story'+SFX+'.js','w').write('// 由 content/*.txt 生成\nObject.assign(window.STORY,'+J(ST)+');\n')
print('条目',len(EV),'场景',len(SC),'正文',len(ST),'字',sum(len(p) for v in ST.values() for z in v.get('zh',[]) for p in z)); print('\n'.join(err[:40]))

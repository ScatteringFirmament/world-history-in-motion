ROOT=__import__('os').environ.get('WHM_WORK','work')+'/'
# 把应用打成发布用的目录：小图、地形瓦片、战场图合并成少量二进制包
import os,json,struct,shutil,glob,re,sys
EXT=sys.argv[2] if len(sys.argv)>2 else 'json'
R=ROOT; A=R+os.environ.get('WAPP','app')+'/'; O=R+(sys.argv[3] if len(sys.argv)>3 else 'dist')+'/'; shutil.rmtree(O,ignore_errors=True); os.makedirs(O+'ter'); os.makedirs(O+'data'); os.makedirs(O+'lib')
def enc(d):   # 等高线：坐标取五位小数，做差分，写成短字符串（Google polyline 的写法）
    J=json.loads(d); o=[]
    for f in J['features']:
        px=py=0; r=[]
        for x,y in f['geometry']['coordinates']:
            X,Y=round(x*1e5),round(y*1e5)
            for v in (X-px,Y-py):
                v=~(v<<1) if v<0 else v<<1
                while v>=32: r.append(chr((32|(v&31))+63)); v>>=5
                r.append(chr(v+63))
            px,py=X,Y
        o.append([f['properties']['m'],''.join(r)])
    return json.dumps(o,separators=(',',':')).encode()
AB=''.join(chr(c) for c in range(33,127) if chr(c) not in '"\\<')   # 91 个字符，13 位一组写成两个，比 base64 省 8%
def b91(b):
    import numpy as np
    x=np.unpackbits(np.frombuffer(b,np.uint8)); x=np.concatenate([x,np.zeros(-len(x)%13,np.uint8)]).reshape(-1,13).dot(1<<np.arange(12,-1,-1)); T=np.frombuffer(AB.encode(),np.uint8); return str(len(b))+' '+np.stack([T[x//91],T[x%91]],1).tobytes().decode()
def pk(p,items):
    p=p[:-3]+EXT
    if EXT=='json': json.dump({k:(json.loads(d) if k[-1]=='c' and (k=='c' or k[-2]==':') else b91(d)) for k,d in items},open(O+p,'w'),separators=(',',':')); return
    ix={};b=b''
    for k,d in items: ix[k]=[len(b),len(d)]; b+=d
    h=json.dumps(ix,separators=(',',':')).encode(); open(O+p,'wb').write(struct.pack('<I',len(h))+h+b)
def rd(f):
    d=open(f,'rb').read(); n=struct.unpack('<I',d[:4])[0]; ix=json.loads(d[4:4+n]); return {k:d[4+n+a:4+n+a+l] for k,(a,l) in ix.items()}
G={}
for f in glob.glob(A+'ter/*.bin'):
    for k,d in rd(f).items():
        z,x,y=map(int,k[1:].split('/')); G.setdefault('w' if z<4 else f'{z}_{x>>3}_{y>>3}',[]).append((k,d))
for n,v in G.items(): pk(f'ter/{n}.bin',v)
P=re.search(r'window.PATCH=(\{.*?\});\n',open(A+'data/patches.js').read(),re.S).group(1)
USED={v.get('src',k) for k,v in json.loads(P).items()}
LT=set(json.load(open(A+'ter/lite.json'))) if EXT=='json' and os.path.exists(A+'ter/lite.json') else set()
GR={}   # 文字打包时：同一场战役各阶段的地形并进一个文件（托管环境限制文件数）
if EXT=='json':
    import subprocess
    SC=json.loads(subprocess.run(['node','-e',"const d=require('./bld/dump.js');const o={};for(const k in d.SCENES)o[k]=[...new Set(d.SCENES[k].st.map(s=>s.pid||k))].filter(p=>d.PATCH[p]).map(p=>d.PATCH[p].src||p);console.log(JSON.stringify(o))"],cwd=R,capture_output=True,text=True,env={**os.environ}).stdout)
    own={}
    for k,v in SC.items():
        for p in v: own.setdefault(p,set()).add(k)
    for k,v in SC.items():
        v=list(dict.fromkeys(v))
        if len(v)>1:
            for p in v[1:]:
                if len(own[p])==1 and p not in GR.values() and v[0] not in GR: GR[p]=v[0]
BK={}
for f in sorted(glob.glob(A+'ter/a/*_l.avif')):
    k=os.path.basename(f)[:-7]
    if k not in USED: continue
    q='b' if k in LT else 'a'; it=[('l',open(A+f'ter/{q}/{k}_l.avif','rb').read())]
    s=f.replace('_l.avif','_s.avif')
    if os.path.exists(s): it.append(('s',open(A+f'ter/{q}/{k}_s.avif','rb').read()))
    c=A+f'data/con/{k}.json'
    if os.path.exists(c): it.append(('c',enc(open(c,'rb').read())))
    BK.setdefault(GR.get(k,k),[]).extend((n if k not in GR else k+':'+n,x) for n,x in it)
if EXT=='json':   # 托管环境一个版本最多 512 个文件：最小的地形包两两并成一个
    own=set(GR.values()); S1=sorted((sum(len(d) for _,d in it),g) for g,it in BK.items() if g not in own and not any(':' in n for n,_ in it))[:int(os.environ.get('PAIR','44'))]
    for (_,a),(_,b) in zip(S1[::2],S1[1::2]): BK[a]+=[(b+':'+n,x) for n,x in BK.pop(b)]; GR[b]=a
for g,it in BK.items(): pk(f'ter/p_{g}.bin',it)
open(O+'data/patches.js','w').write('window.PATCH='+P+';\nwindow.PACKS='+json.dumps(sorted(G))+';\nwindow.PKX="'+EXT+'";\n'+('window.PGRP='+json.dumps(GR)+';\n' if GR else ''))
deny=set(sys.argv[1].split(',')) if len(sys.argv)>1 and sys.argv[1] else set()
img=[('f/'+os.path.basename(f)[:-5],open(f,'rb').read()) for f in sorted(glob.glob(A+'flags/*.webp'))]+[('m/'+os.path.basename(f)[:-5],open(f,'rb').read()) for f in sorted(glob.glob(A+'marks/*.webp'))]+[('p/'+os.path.basename(f)[:-4],open(f,'rb').read()) for f in sorted(glob.glob((sys.argv[4]+'/' if len(sys.argv)>4 else A+'faces/')+'*.jpg')) if os.path.basename(f)[:-4] not in deny]
pk('data/images.bin',[q for q in img if q[0][0]!='p']); pk('data/faces.bin',[q for q in img if q[0][0]=='p'])
for f in ('index.html','main.js','lang.js','style.css','fonts.css'): shutil.copy(A+f,O+f)
shutil.copytree(A+'fonts',O+'fonts')
for f in glob.glob(A+'lib/*'): shutil.copy(f,O+'lib/')
for f in glob.glob(A+'data/*'):
    if os.path.isfile(f) and os.path.basename(f)!='patches.js': shutil.copy(f,O+'data/')
for l in re.findall(r"\['(\w\w)','[^']+',1\]",open(A+'main.js').read()):   # 只带菜单里已开放的语言
    for f in glob.glob(A+f'data/i18n/{l}*'): os.makedirs(O+'data/i18n',exist_ok=True); shutil.copy(f,O+'data/i18n/')
shutil.copy(A+'data/con/world.json',O+'data/contours.json')
if EXT=='json':   # 大的数据文件和译文压缩后再写成文字，省约 20 MB
    import gzip,subprocess
    gz=lambda b:json.dumps({'z':b91(gzip.compress(b,9,mtime=0))})
    for f in glob.glob(O+'data/*.json'):
        if os.path.getsize(f)>2e5 and not f.endswith('images.json'): z=gz(open(f,'rb').read()); open(f,'w').write(z); 'borders' in f and open(O+'data/patches.js','a').write(f'window.BSZ={len(z)};\n')
    for f in glob.glob(O+'data/i18n/*.js'): j=subprocess.run(['node','-e',"global.window={};require(process.argv[1]);process.stdout.write(JSON.stringify(Object.values(Object.values(window)[0])[0]))",f],capture_output=True,check=True).stdout; os.remove(f); open(f+'on','w').write(gz(j))
if EXT=='json':   # 数据脚本合成一个文件
    h=open(O+'index.html').read(); js=re.findall(r'<script src="(data/[\w.]+\.js)"></script>',h); open(O+'data/app.js','w').write('\n;\n'.join(open(O+x).read() for x in js))
    for x in js: os.remove(O+x)
    open(O+'index.html','w').write(re.sub(r'(<script src="data/[\w.]+\.js"></script>)+','<script src="data/app.js"></script>',h,count=1))
if EXT=='bin':   # 网站版：样式写进页面，脚本和数据由 boot.js 下载，断流会自动重试
    B=ROOT+'bld/'; h=open(O+'index.html').read(); js=re.findall(r'<script src="([^"]+)"></script>',h)
    h=re.sub(r'<link rel="stylesheet" href="([^"]+)">',lambda m:f'<style data-css="{m[1]}">'+open(O+m[1]).read()+'</style>',h); h=re.sub(r'(<script src="[^"]+"></script>\s*)+','@BOOT@',h); assert h.count('@BOOT@')==1
    SZ={u:os.path.getsize(O+u) for u in js+['data/borders.json','data/polities.json','data/images.bin','ter/w.bin']+[os.path.relpath(f,O) for f in glob.glob(O+'data/i18n/??.js')]}
    b=open(B+'boot.js').read().replace('__SIZE__',json.dumps(SZ,separators=(',',':'))).replace('__GRAB__',open(B+'grab.js').read()); open(O+'index.html','w').write(h.replace('@BOOT@',f'<script id="boot" data-js="{" ".join(js)}">\n{b}</script>'))
L=[os.path.relpath(os.path.join(d,x),O) for d,_,f in os.walk(O) for x in f]; print(len(L),'个文件',sum(os.path.getsize(O+x) for x in L)>>20,'MB',len(img),'图')

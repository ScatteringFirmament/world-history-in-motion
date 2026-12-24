# 把应用打成发布用的目录：小图、地形瓦片、战场图合并成少量二进制包
import os,json,struct,shutil,glob,re,sys,base64
EXT=sys.argv[2] if len(sys.argv)>2 else 'json'
R=__import__('os').environ.get('WHM_WORK','work')+'/'; A=R+os.environ.get('WAPP','app')+'/'; O=R+(sys.argv[3] if len(sys.argv)>3 else 'dist')+'/'; shutil.rmtree(O,ignore_errors=True); os.makedirs(O+'ter'); os.makedirs(O+'data'); os.makedirs(O+'lib')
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
def pk(p,items):
    p=p[:-3]+EXT
    if EXT=='json': json.dump({k:(json.loads(d) if k=='c' else base64.b64encode(d).decode()) for k,d in items},open(O+p,'w'),separators=(',',':')); return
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
for f in glob.glob(A+'ter/p/*_l.webp'):
    k=os.path.basename(f)[:-7]
    if k not in USED: continue
    q='b' if k in LT else 'a'; it=[('l',open(A+f'ter/{q}/{k}_l.avif','rb').read())]
    s=f.replace('_l.webp','_s.webp')
    if os.path.exists(s): it.append(('s',open(A+f'ter/{q}/{k}_s.avif','rb').read()))
    c=A+f'data/con/{k}.json'
    if os.path.exists(c): it.append(('c',enc(open(c,'rb').read())))
    pk(f'ter/p_{k}.bin',it)
open(O+'data/patches.js','w').write('window.PATCH='+P+';\nwindow.PACKS='+json.dumps(sorted(G))+';\nwindow.PKX="'+EXT+'";\n')
deny=set(sys.argv[1].split(',')) if len(sys.argv)>1 and sys.argv[1] else set()
img=[('f/'+os.path.basename(f)[:-5],open(f,'rb').read()) for f in sorted(glob.glob(A+'flags/*.webp'))]+[('m/'+os.path.basename(f)[:-5],open(f,'rb').read()) for f in sorted(glob.glob(A+'marks/*.webp'))]+[('p/'+os.path.basename(f)[:-4],open(f,'rb').read()) for f in sorted(glob.glob((sys.argv[4]+'/' if len(sys.argv)>4 else A+'faces/')+'*.jpg')) if os.path.basename(f)[:-4] not in deny]
pk('data/images.bin',img)
for f in ('index.html','main.js','lang.js','style.css','fonts.css'): shutil.copy(A+f,O+f)
shutil.copytree(A+'fonts',O+'fonts')
for f in glob.glob(A+'lib/*'): shutil.copy(f,O+'lib/')
for f in glob.glob(A+'data/*'):
    if os.path.isfile(f) and os.path.basename(f)!='patches.js': shutil.copy(f,O+'data/')
for l in re.findall(r"\['(\w\w)','[^']+',1\]",open(A+'main.js').read()):   # 只带菜单里已开放的语言
    for f in glob.glob(A+f'data/i18n/{l}*'): os.makedirs(O+'data/i18n',exist_ok=True); shutil.copy(f,O+'data/i18n/')
shutil.copy(A+'data/con/world.json',O+'data/contours.json')
L=[os.path.relpath(os.path.join(d,x),O) for d,_,f in os.walk(O) for x in f]; print(len(L),'个文件',sum(os.path.getsize(O+x) for x in L)>>20,'MB',len(img),'图')

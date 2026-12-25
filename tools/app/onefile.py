ROOT=__import__('os').environ.get('WHM_WORK','work')+'/'
# 把打好包的应用装进一个 HTML 文件，双击就能离线打开：onefile.py 应用目录 输出文件
# onefile.py 应用目录 --page：在应用目录里放一个 offline.html，访客点开就在自己的浏览器里拼出同样的文件并存下来
# 数据用 UTF-16 存：每个字符装 15 位，比 base64 小四分之一。浏览器读到开头的 BOM 就知道编码
import os,re,sys,gzip,json,html
import numpy as np
A=os.path.abspath(sys.argv[1])+'/'; O=sys.argv[2]
def e15(b):   # 每 15 位一个字符，U+3400 起；这一段没有代理区、控制符、空白和 <
    x=np.unpackbits(np.frombuffer(b,np.uint8)); x=np.concatenate([x,np.zeros(-len(x)%15,np.uint8)]).reshape(-1,15)
    return (x.dot(1<<np.arange(14,-1,-1))+0x3400).astype('<u2').tobytes()
rd=lambda p:open(A+p,encoding='utf8').read()
page=rd('index.html')
# dist.py 已把样式和 boot.js 写进页面，先还原成标签
page=re.sub(r'<style data-css="([^"]+)">.*?</style>',r'<link rel="stylesheet" href="\1">',page,flags=re.S); page=re.sub(r'<script id="boot" data-js="([^"]+)">.*?</script>',lambda m:''.join(f'<script src="{j}"></script>' for j in m[1].split()),page,flags=re.S)
js=re.findall(r'<script src="([^"]+)"></script>',page); css=re.findall(r'<link rel="stylesheet" href="([^"]+)">',page)
body=re.sub(r'<script src="[^"]+"></script>\s*','',page); body=re.sub(r'<link rel="stylesheet" href="[^"]+">\s*','',body).replace('</body></html>','').replace('<meta charset="utf-8">','<meta charset="utf-16">')
used=set(js)|set(css)|{'index.html','offline.html','offline.json'}; rest=sorted(os.path.relpath(os.path.join(d,f),A) for d,_,fs in os.walk(A) for f in fs)
rest=[f for f in rest if f not in used and not f.endswith('.txt')]
# 先载入开头用得到的，地形放在最后
order=js+['fonts.css']+[f for f in rest if f.startswith('data/')]+[f for f in rest if f.startswith('fonts/')]+[f for f in rest if f.startswith('ter/')]
order=list(dict.fromkeys(order)); assert set(order)|set(css)|{'index.html'}>=set(rest)
BOOT=r'''<script>
(()=>{const E={},D=document,bar=v=>{D.getElementById('ldb').style.width=v+'%'};window.ONE_=v=>{bar(v);const s=D.currentScript;s&&s.remove()};
const raw=k=>{const e=E[k]||(E[k]=D.getElementById('one:'+k));if(!e)return null;const t=e.firstChild.data,n=+e.dataset.n,u=new Uint8Array(n);let a=0,b=0,j=0;for(let i=0;j<n;i++){a=a<<15|t.charCodeAt(i)-13312;b+=15;while(b>=8&&j<n){b-=8;u[j++]=a>>b&255}a&=(1<<b)-1}return e.dataset.z?new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer().then(q=>new Uint8Array(q)):Promise.resolve(u)};
const txt=k=>raw(k).then(u=>new TextDecoder().decode(u)),F=window.fetch;window.fetch=function(u,o){const p=typeof u==='string'&&D.getElementById('one:'+u)&&raw(u);return p?p.then(b=>new Response(b)):F.call(this,u,o)};
const run=c=>{const s=D.createElement('script');s.textContent=c;D.head.appendChild(s);s.remove()},add=Node.prototype.appendChild;
// 译文是用 <script src> 载入的，改成从本文件里取
D.head.appendChild=function(n){const k=n.tagName==='SCRIPT'&&n.getAttribute('src');if(!k||!D.getElementById('one:'+k))return add.call(this,n);txt(k).then(c=>{run(c);n.onload&&n.onload()},()=>n.onerror&&n.onerror());return n};
const du=(b,t)=>new Promise(r=>{const f=new FileReader;f.onload=()=>r(f.result);f.readAsDataURL(new Blob([b],{type:t}))});
window.ONEGO=async()=>{D.getElementById('ldm')?.remove();const fc=await txt('fonts.css'),fs=[...new Set(fc.match(/fonts\/[\w.-]+/g))].filter(f=>D.getElementById('one:'+f)),m={};await Promise.all(fs.map(async f=>m[f]=await du(await raw(f),'font/woff2')));const st=D.createElement('style');st.textContent=fc.replace(/url\((fonts\/[\w.-]+)\)/g,(q,f)=>m[f]?`url(${m[f]})`:q);add.call(D.head,st);
for(const c of await Promise.all(JS.map(txt)))run(c)}})();
const JS=%s;
</script>'''
style=''.join('<style>'+rd(c)+'</style>' for c in css if c!='fonts.css'); assert '</style' not in ''.join(rd(c) for c in css)
HEAD=body.replace('</head>',style+'</head>')+BOOT.replace('%s','['+','.join(f'"{j}"' for j in js)+']')
if O=='--page':
    json.dump({'head':HEAD,'files':[[f,os.path.getsize(A+f)] for f in order]},open(A+'offline.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':')); B=os.path.dirname(os.path.abspath(__file__))+'/'; open(A+'offline.html','w',encoding='utf8').write(open(B+'offline.html',encoding='utf8').read().replace('__GRAB__',open(B+'grab.js',encoding='utf8').read())); print('offline.html',len(order),'个文件'); sys.exit()
out=open(O,'wb'); w=lambda s:out.write(s.encode('utf-16-le')); out.write(b'\xff\xfe')
w(HEAD)
total=sum(os.path.getsize(A+f) for f in order); done=0
for f in order:
    b=open(A+f,'rb').read(); n0=len(b); z=''
    if f.endswith(('.js','.json','.css')): b=gzip.compress(b,9,mtime=0); z=' data-z="1"'
    w(f'<script type="x" id="one:{html.escape(f)}" data-n="{len(b)}"{z}>'); out.write(e15(b)); w('</script>')
    a,done=done,done+n0
    if int(a/total*40)!=int(done/total*40): w(f'<script>ONE_({round(done/total*70)})</script>')
w('<script>ONEGO()</script></body></html>'); out.close(); print(os.path.basename(O),os.path.getsize(O)>>20,'MB',len(order),'个文件')

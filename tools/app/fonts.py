ROOT=__import__('os').environ.get('WHM_WORK','work')+'/'
# 把字体裁成只含应用里出现的字，放进 app/fonts/，并生成 app/fonts.css。用法：python3 fonts.py
import glob,logging,os,re,shutil,tempfile
from concurrent.futures import ProcessPoolExecutor
from fontTools import subset,merge
from fontTools.ttLib import TTFont
logging.disable(logging.WARNING)
SP=ROOT
A=SP+os.environ.get('WAPP','app')+'/'; NM=SP+'npm/node_modules/'; FS=NM+'@fontsource/'; OUT=A+'fonts/'
def chars():
    s=set()
    for f in glob.glob(A+'*.js')+glob.glob(A+'*.html')+glob.glob(A+'*.css')+glob.glob(A+'data/*.js')+[]+glob.glob(A+'data/*.json'):
        s|=set(open(f,encoding='utf8').read())
    return {ord(c) for c in s if ord(c)>=32}
C=chars()|set(range(32,127))
def sub(font,cs,dst):
    o=subset.Options(); o.flavor='woff2'; o.layout_features=['*']; o.name_IDs=['*']; o.notdef_outline=True
    s=subset.Subsetter(o); s.populate(unicodes=cs); s.subset(font); font.flavor='woff2'; font.recalcTimestamp=False; font['head'].created=font['head'].modified=3800000000; font.save(dst); return os.path.getsize(dst)
def pick(css,base,need):  # 从 CSS 列出的分片里取出 need 里的字，合成一个字体
    T=tempfile.mkdtemp(); P=[]; got=set()
    def add(f,h):
        o=subset.Options(); o.layout_features=[]; o.notdef_outline=True; s=subset.Subsetter(o); s.populate(unicodes=h); s.subset(f); f.flavor=None; p=f'{T}/{len(P)}.ttf'; f.save(p); P.append(p)
    if base: f=TTFont(base); got=set(f.getBestCmap())&need; add(f,got)
    for u in dict.fromkeys(re.findall(r"url\(['\"]?\./files/([^'\")]+\.woff2)",open(css).read())):
        if need<=got: break
        f=TTFont(os.path.dirname(css)+'/files/'+u); h=set(f.getBestCmap())&need-got
        if h: got|=h; add(f,h)
    m=merge.Merger().merge(P) if len(P)>1 else TTFont(P[0]); shutil.rmtree(T); return m,got
def cjk(a):
    src,dst=a; k,w=re.match(r'([a-z-]+)/files/.*-(\d+)-normal',src).groups(); m,got=pick(FS+f'{k}/{w}.css',FS+src,C); return dst,sub(m,got,OUT+dst),sorted(c for c in C-got if 0x3400<=c<0xA000)
def lset(l): return {ord(c) for f in glob.glob(A+f'data/i18n/{l}*.js') for c in open(f,encoding='utf8').read() if ord(c)>=32}|set(range(32,127))
XJ=[('ja','Noto Sans JP','noto-sans-jp',w,w) for w in (400,500,700)]+[('ja','Noto Serif JP','noto-serif-jp',900,900),('ja','Klee One','klee-one',600,700)]+[('ko','Noto Sans KR','noto-sans-kr',w,w) for w in (400,500,700)]+[('ko','Noto Serif KR','noto-serif-kr',900,900),('ko','Gowun Batang','gowun-batang',700,700)]
def ext(a):   # 日文、韩文：只收该语言译文里的字
    l,n,k,w,cw=a; N=lset(l); m,got=pick(FS+f'{k}/{w}.css',None,N); d=f'{k}-{w}.woff2'; return (n,cw,d),sub(m,got,OUT+d),sorted(c for c in N-got if c>0x2fff)
def wen(w):
    m,got=pick(NM+f'lxgw-wenkai-webfont/lxgwwenkai-{w}.css',None,C); return f'wenkai-{w}.woff2',sub(m,got,OUT+f'wenkai-{w}.woff2'),sorted(c for c in C-got if 0x3400<=c<0xA000)
if __name__=='__main__':
    shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT); css=[]
    J=[(f'noto-sans-sc/files/noto-sans-sc-chinese-simplified-{w}-normal.woff2',f'sans-sc-{w}.woff2') for w in (400,500,700)]+[('noto-serif-sc/files/noto-serif-sc-chinese-simplified-900-normal.woff2','serif-sc-900.woff2')]
    face=lambda n,w,f,st='normal',ur='':css.append(f"@font-face{{font-family:'{n}';font-weight:{w};font-style:{st};font-display:swap;src:url(fonts/{f}) format('woff2'){';unicode-range:'+ur if ur else ''}}}")
    with ProcessPoolExecutor(4) as X:
        for d,n,miss in [*X.map(cjk,J),*X.map(wen,('regular','bold'))]: print(d,n//1024,'KB','缺',len(miss),''.join(map(chr,miss))[:80])
        X2=list(X.map(ext,XJ)) if glob.glob(A+'data/i18n/ja*.js') else []
        for d,n,miss in X2: print(d[2],n//1024,'KB','缺',len(miss),''.join(map(chr,miss))[:80])
    for w in (400,500,700): face('Noto Sans SC',w,f'sans-sc-{w}.woff2')
    face('Noto Serif SC',900,'serif-sc-900.woff2'); face('LXGW WenKai',400,'wenkai-regular.woff2'); face('LXGW WenKai',700,'wenkai-bold.woff2')
    for d,_,_ in X2: face(*d)
    for n,k,V in (('Source Sans 3','source-sans-3',('400-normal','500-normal','600-normal','700-normal')),('Source Serif 4','source-serif-4',('600-normal','900-normal','400-italic'))):
        for v in V:
            w,st=v.split('-')
            for s in ('latin-ext','latin'):
                g=f'{k}-{s}-{v}.woff2'; shutil.copy(FS+f'{k}/files/{g}',OUT+g); t=open(FS+f'{k}/{s}-{w}'+('-italic' if st=='italic' else '')+'.css').read(); ur=re.search(r'unicode-range:\s*([^;}]+)',t); face(n,w,g,st,ur.group(1).strip() if ur else '')
    open(OUT+'OFL.txt','w').write('\n\n----\n\n'.join(open(f).read().strip() for f in (NM+'lxgw-wenkai-webfont/OFL.txt',*(FS+k+'/LICENSE' for k in ('noto-sans-sc','noto-serif-sc','noto-sans-jp','noto-serif-jp','klee-one','noto-sans-kr','noto-serif-kr','gowun-batang','source-sans-3','source-serif-4'))))+'\n')
    os.path.exists(A+'fonts.css') and os.remove(A+'fonts.css'); open(A+'fonts.css','w').write('/* 由 tools/app/fonts.py 生成；字体许可见 fonts/OFL.txt */\n'+'\n'.join(css)+'\n'); print(len(C),'字符',sum(os.path.getsize(f) for f in glob.glob(OUT+'*'))//1024,'KB')

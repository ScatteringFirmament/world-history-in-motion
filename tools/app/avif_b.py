ROOT=__import__('os').environ.get('WHM_WORK','work')+'/'
# 试玩版用：没有战役图的事件，地形图存小一号（省体积）。输出 app/ter/b/
import glob,os,sys,json,subprocess
from PIL import Image
from multiprocessing import Pool
R=ROOT; A=R+'app/ter/'; os.makedirs(A+'b',exist_ok=True)
def scenes():   # 战役图用到的补丁
    o=subprocess.run(['node','-e',"const d=require('./bld/dump.js');const u=new Set;for(const k in d.SCENES)for(const p of [k,...d.SCENES[k].st.map(q=>q.pid)])if(p&&d.PATCH[p])u.add(d.PATCH[p].src||p);console.log(JSON.stringify([...u]))"],cwd=R,capture_output=True,text=True,env={**os.environ,'WAPP':os.environ.get('WAPP','app')}).stdout
    return set(json.loads(o))
def one(a):
    f,big=a; o=A+'b/'+os.path.basename(f)[:-5]+'.avif'
    if os.path.exists(o) and os.path.getmtime(o)>=os.path.getmtime(f) and (not big or os.path.exists(o+'.b')): return 0
    z=.9 if big else .72; im=Image.open(f); im=im.resize((round(im.width*z),round(im.height*z)),Image.LANCZOS); im.save(o+'.p','AVIF',quality=45 if big else 46,speed=6,max_threads=1); os.rename(o+'.p',o)
    if big: open(o+'.b','w')
    return 1
if __name__=='__main__':
    S=scenes(); K={os.path.basename(f)[:-7] for f in glob.glob(A+'a/*_l.avif')}; json.dump(sorted(K),open(A+'lite.json','w')); F=[(f,k in S) for k in sorted(K) for f in glob.glob(A+f'p/{k}_[ls].webp')]
    with Pool(int(sys.argv[1]) if len(sys.argv)>1 else 3) as p: print(len(K),sum(p.imap_unordered(one,F)),'张')

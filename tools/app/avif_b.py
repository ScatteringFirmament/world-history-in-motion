# 试玩版用：没有战役图的事件，地形图存小一号（省体积）。输出 app/ter/b/
import glob,os,sys,json,subprocess
from PIL import Image
from multiprocessing import Pool
R=__import__('os').environ.get('WHM_WORK','work')+'/'; A=R+'app/ter/'; os.makedirs(A+'b',exist_ok=True)
def lite():
    o=subprocess.run(['node','-e',"global.window=global;const fs=require('fs');for(const f of ['conf','rel','events','events2','scenes','scenes2','patches'])eval(fs.readFileSync('app/data/'+f+'.js','utf8'));const u=new Set;for(const k in SCENES){const s=SCENES[k];for(const p of [k,...s.st.map(q=>q.pid)])if(p&&PATCH[p])u.add(PATCH[p].src||p)}console.log(JSON.stringify([...u]))"],cwd=R,capture_output=True,text=True).stdout
    u=set(json.loads(o)); return {os.path.basename(f)[:-7] for f in glob.glob(A+'p/*_l.webp')}-u
def one(f):
    o=A+'b/'+os.path.basename(f)[:-5]+'.avif'
    if os.path.exists(o) and os.path.getmtime(o)>=os.path.getmtime(f): return 0
    im=Image.open(f); im=im.resize((round(im.width*.72),round(im.height*.72)),Image.LANCZOS); im.save(o+'.p','AVIF',quality=46,speed=6,max_threads=1); os.rename(o+'.p',o); return 1
if __name__=='__main__':
    L=lite(); json.dump(sorted(L),open(A+'lite.json','w')); F=[f for k in L for f in glob.glob(A+f'p/{k}_[ls].webp')]
    with Pool(int(sys.argv[1]) if len(sys.argv)>1 else 3) as p: print(len(L),sum(p.imap_unordered(one,F)),'张')

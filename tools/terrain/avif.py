ROOT=__import__('os').environ.get('WHM_WORK','work')+'/'
# 战场地形图转成 AVIF（体积约为一半）：输出 app/ter/a/<名>.avif，已有且较新的跳过
import glob,os,sys
from PIL import Image
from multiprocessing import Pool
A=(ROOT+'app/ter/')
def one(f):
    o=A+'a/'+os.path.basename(f)[:-5]+'.avif'
    if os.path.exists(o) and os.path.getmtime(o)>=os.path.getmtime(f): return 0
    Image.open(f).save(o+'.p','AVIF',quality=50 if f.endswith('_l.webp') else 48,speed=6,max_threads=1); os.rename(o+'.p',o); return 1
if __name__=='__main__':
    with Pool(int(sys.argv[1]) if len(sys.argv)>1 else 3) as p: print(sum(p.imap_unordered(one,glob.glob(A+'p/*.webp'))),'张')

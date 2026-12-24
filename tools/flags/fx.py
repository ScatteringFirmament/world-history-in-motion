ROOT=__import__('os').environ.get('WHM_WORK','work')+'/'
import glob,os,json,re
from PIL import Image,ImageDraw
R=ROOT
p=R+'app/data/flags.js'; s=open(p).read(); fx=set(json.loads(re.search(r'new Set\((\[.*?\])\)',s)[1]))
for f in glob.glob(R+'app/flags/*.webp'):
    a=Image.open(f).convert('RGBA').getchannel('A'); w,h=a.size
    if min(a.getpixel(q) for q in((2,2),(w-3,2),(2,h-3),(w-3,h-3)))<60: fx.add(os.path.basename(f)[:-5])
open(p,'w').write(re.sub(r'new Set\(\[.*?\]\)','new Set('+json.dumps(sorted(fx))+')',s)); print('FX',len(fx))

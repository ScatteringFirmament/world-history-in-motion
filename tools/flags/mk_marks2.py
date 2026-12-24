ROOT=__import__('os').environ.get('WHM_WORK','work')+'/'
# 部队标志：flagpng/m_*.png -> app/marks/*.webp；德军装甲师的标记原是漆在车身上的，垫一块车身灰
import glob,os
from PIL import Image,ImageDraw
R=ROOT
for f in sorted(glob.glob(R+'flagpng/m_*.png')):
    k=os.path.basename(f)[2:-4]; im=Image.open(f).convert('RGBA'); im=im.crop(im.getchannel('A').getbbox())
    if k.startswith('pz'):
        z=104/im.height; im=im.resize((max(1,round(im.width*z)),104),Image.LANCZOS)
        if k in('pz11','pz116','pz3k'):   # 黑色线条在灰底上看不清，改成白的
            r,g,b,a=im.split(); W=Image.new('RGBA',im.size,(255,255,255,0)); W.putalpha(a if k!='pz3k' else a); im=W if k!='pz3k' else im
        P=Image.new('RGBA',(im.width+46,150),(0,0,0,0)); d=ImageDraw.Draw(P); d.rounded_rectangle((1,1,P.width-2,148),12,fill='#4a4f52',outline='#fbf6ea',width=6); P.alpha_composite(im,(23,23)); im=P
    elif k=='vt6':
        import math
        z=150/im.height; im=im.resize((round(im.width*z),150),Image.LANCZOS); m=Image.new('L',(im.width*4,600),0); ImageDraw.Draw(m).ellipse((6,6,im.width*4-6,594),fill=255); im.putalpha(m.resize(im.size,Image.LANCZOS))
    else: z=150/im.height; im=im.resize((round(im.width*z),150),Image.LANCZOS)
    im.save(R+f'app/marks/{k}.webp',quality=92)

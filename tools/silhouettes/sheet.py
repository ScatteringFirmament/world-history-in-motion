import sys,json,glob,os
from PIL import Image,ImageDraw
R=__import__('os').environ.get('WHM_WORK','work')+'/mdl/'; sys.path.insert(0,R); from sil_all import *; R=__import__('os').environ.get('WHM_WORK','work')+'/mdl/'
K=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1] else list(GEAR)+list(GUN)+list(SH)+list(WM)+list(WA)+list(V)+[k for k in U if k not in SH]
S=Image.new('RGB',(1900,1240),'#7f8f7a'); d=ImageDraw.Draw(S); x=y=6; H=150
for k in K:
    f=R+f'out/{k}_s.png'
    if not os.path.exists(f): print('无',k); continue
    im=Image.open(f); z=min(230/im.width,H/im.height); im=im.resize((int(im.width*z),int(im.height*z)),Image.LANCZOS)
    if x+im.width>1890: x=6; y+=H+20
    a=im.point(lambda v:255-v); S.paste(Image.new('RGB',im.size,'#141414'),(x,y+H-im.height),a); d.text((x,y+H+2),k,fill='#fff'); x+=im.width+14
S.save(R+'sheet.png')

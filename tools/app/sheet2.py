import sys,glob
from PIL import Image
l,ids=sys.argv[1],sys.argv[2].split(','); R=[]
for id in ids:
    f=sorted(glob.glob(f'st_{id}_{l}_?.png'))
    R.append([Image.open(x).convert('RGB') for x in f])
n=max(len(r) for r in R); W=int(sys.argv[3]) if len(sys.argv)>3 else 760
# 只留地图部分
S=Image.new('RGB',(W*min(n,2),sum(((len(r)+1)//2)*int(W*760/850) for r in R)),'#222'); y=0
for r in R:
    for i,im in enumerate(r): z=im.width/1600; c=im.crop((int(245*z),int(58*z),int(1095*z),int(818*z))).resize((W,int(W*760/850)),Image.LANCZOS); S.paste(c,(i%2*W,y+i//2*int(W*760/850)))
    y+=(len(r)+1)//2*int(W*760/850)
S.save('sc.png')

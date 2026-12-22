import sys; sys.path.insert(0,__import__('os').environ.get('WHM_WORK','work')+'/ter')
from rl import *; import json,struct,time
from multiprocessing import Pool
from z6 import land,box,run,X,Y
O=__import__('os').environ.get('WHM_WORK','work')+'/app/ter/'; os.makedirs(O,exist_ok=True)
REG=[(-13,27,52,63),(98,20,124,43),(124,30,147,46),(-93,27,-66,47),(66,6,92,36)]
EX=lambda Z:28*1.72**(3-Z)
def one(j):
    Z,x,y=j; S=512*2**Z; l,s,m=render(S,x*512,y*512,512,512,min(7,Z+1),EX(Z)); o=[]
    if m.max()>0: o.append(('l',cv2.imencode('.webp',l[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,74])[1].tobytes()))
    if m.min()<255: 
        if m.max()==0: o.append(('s',cv2.imencode('.webp',s[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,72])[1].tobytes()))
        else: o.append(('s',cv2.imencode('.webp',np.dstack([s[...,::-1],255-m]),[cv2.IMWRITE_WEBP_QUALITY,74])[1].tobytes()))
    return j,o
def pk(name,R):
    idx={};b=b''
    for (z,x,y),o in R:
        for k,d in o: idx[f'{k}{z}/{x}/{y}']=[len(b),len(d)]; b+=d
    h=json.dumps(idx,separators=(',',':')).encode(); open(O+name+'.bin','wb').write(struct.pack('<I',len(h))+h+b); return len(b)
if __name__=='__main__':
    t=time.time(); w=sys.argv[1]
    if w=='a': J=[(Z,x,y) for Z in range(5) for x in range(2**Z) for y in range(2**Z)]
    elif w=='b': J=land(5)
    else:
        J=[j for r in REG for j in box(6,*r)]; k=set(land(6)); J=[j for j in dict.fromkeys(J) if j in k]
        run([(7,2*x+a,2*y+b) for _,x,y in J for a in(-1,0,1,2) for b in(-1,0,1,2)])
    with Pool(4) as p: R=p.map(one,J,chunksize=8)
    G={}
    for r in R:
        Z,x,y=r[0]; G.setdefault('w' if Z<4 else f'{Z}_{x>>2}_{y>>2}',[]).append(r)
    tot=sum(pk(k,v) for k,v in G.items()); json.dump(sorted(G),open(O+f'index_{w}.json','w')); print(w,len(J),'tiles',len(G),'packs',round(tot/2**20,1),'MB',round(time.time()-t),'s')

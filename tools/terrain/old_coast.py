import glob,numpy as np,pickle,shapely,cv2
from shapely import wkb
from shapely.geometry import Polygon,box
R=glob.glob('x/**/gshhs_f.dat',recursive=True)[0]; M=R.replace('gshhs_f','gshhsmeta_f')
B=box(103.25,.9,104.6,1.8); O=[]
with open(R,'rb') as f:
    for l in open(M):
        p=l.split(); lev=int(p[0]); s,e,off,nb=float(p[3]),float(p[4]),int(p[5]),int(p[6])
        if e<.9 or s>1.8: continue
        f.seek(off); a=np.frombuffer(f.read(nb),'<f4').reshape(-1,2).astype(float)
        if a[:,0].max()<103.25 or a[:,0].min()>104.6: continue
        if len(a)>20000: g=shapely.clip_by_rect(Polygon(a),103.25,.9,104.6,1.8).buffer(0)
        else: g=Polygon(a).buffer(0).intersection(B)
        if not g.is_empty: O.append((lev,wkb.dumps(g)))
pickle.dump(O,open('sg.pkl','wb')); print(len(O))
W=1400;H=900; im=np.full((H,W,3),(200,170,120),np.uint8); q=lambda c:(np.round((np.array(c)[:,:2]-[103.55,1.15])*[W/.55,W/.55])*[1,-1]+[0,H]).astype(np.int32)
for lev,b in O:
    g=wkb.loads(b)
    for h in (g.geoms if hasattr(g,'geoms') else [g]): cv2.fillPoly(im,[q(h.exterior.coords)],(120,190,150) if lev%2 else (200,170,120)); cv2.polylines(im,[q(h.exterior.coords)],True,(40,60,40),1)
cv2.imwrite('sg.png',im)

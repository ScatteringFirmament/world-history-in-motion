import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../silhouettes')
import style as S,json,numpy as np
from multiprocessing import Pool
C=dict(ger=('tunic','kar','ger'),us=('tunic','gar','us'),uk=('tunic','smle','uk'),jp=('tunic','ari','jp'),fr=('coat','mas','fr'),sov=('coat','mos','sov'))
def f(k):
    o={}; st=S.style
    def w(kk,T,**a):
        o['b']=[float(T[:,:,0].min()),float(T[:,:,1].max())]; return st(kk,T,**a)
    S.style=w; r=S.soldier(k,'none',*C[k]); _,im,sh,s=r; u=1000/sh[1]
    return k,dict(s=S.path(im['s'],.55,sh[1]),l=S.path(im['l'],.4,sh[1]),w=1000,h=round(sh[0]*u,1),k=s*u,ox=S.PAD*u-o['b'][0]*s*u,oy=S.PAD*u+o['b'][1]*s*u)
if __name__=='__main__':
    S.HEL={}
    s=open(S.__file__).read()
    with Pool(4) as p: d=dict(p.map(f,C))
    json.dump(d,open(S.R+'bodies.json','w'),separators=(',',':')); print({k:(len(v['l']),round(v['k'],3),v['h']) for k,v in d.items()})

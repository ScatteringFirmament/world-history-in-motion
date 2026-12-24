ROOT=__import__('os').environ.get('WHM_WORK','work')+'/'
import sys; sys.path.insert(0,(ROOT+'mdl'))
from gear import *
import style as S_, inspect
MAN=dict(dz=(.11,.06),dn=(-1,-1),lw=(6.5,3.4),ml=(46,24),fat=(2,1))
SHIP=dict(dz=(.09,.05),dn=(-1,-1),lw=(4.5,2.4),ml=(60,30),fat=(2,0))
D2=dict(dz=(.08,.08),dn=(-1,-1),lw=(5,2.4),ml=(50,24),fat=(1,0))
def ship3(a,yaw=72,pitch=10): return lambda:view(actor('structures/'+a+'.xml',skip='shadow|decal|water|foam|smoke|flag_|wake|splash|fire_|garrison'),yaw,pitch)
SH={'trireme':ship3('athenians/trireme'),'per_ship':ship3('persians/trireme'),'quinq':ship3('romans/quinquereme_corvus'),'cart_ship':ship3('carthaginians/quinquereme'),'dromon':ship3('byzantines/dromon_warship',80,8),'longship':ship3('viking/longship',62,10)}
WM={'tiger':'GERTiger.S3O','panther':'GERPanther.S3O','tiger2':'GERTigerII.S3O','stug':'GERStuGIII.S3O','pz3':'GERPanzerIII.S3O','sherman':'USM4A4Sherman.S3O','sherman76':'USM4A376Sherman.S3O','churchill':'GBRChurchillMkVII.S3O','cromwell':'GBRCromwell.S3O','bm13':'RUSBM13N.S3O','is2':'RUSIS2.S3O','bt7':'RUSBT7.S3O'}
WA={'bf109':'GERBf109.S3O','fw190':'GERFw190.S3O','spit':'GBRSpitfireMkIX.S3O','p51':'USP51DMustang.S3O','p47':'USP47Thunderbolt.S3O','la5':'RUSLa5FN.S3O','lcvp':'USLCVP.S3O'}
def wtri(f):
    q=tri(R+'dl/s44/m/'+f,'_fx|flare|flash|prop|crew|tent')[:,:,[2,1,0]].astype(float).copy()*.113; q[:,:,2]*=-1; return q
def one(k):
    try: return one_(k)
    except Exception as e: return k,repr(e)
def one_(k):
    if k in WM: return k,save(style(k,wtri(WM[k]),**TK))
    if k in WA: return k,save(style(k,wtri(WA[k]),**{**TK,'dn':(-1,-1),'dz':(.12,.08)}))
    try:
        if k in GEAR: g=GEAR[k](); r=style(k,g.t(),strokes=g.S,**D2)
        elif k in GUN: r=style(k,GUN[k](),**D2)
        elif k in SH: r=style(k,SH[k](),**SHIP)
        elif k in V: r=style(k,V[k](),**MAN)
        else: r=style(k,U[k](),**MAN)
        return k,save(r)
    except Exception as e: import traceback; return k,repr(e)+traceback.format_exc()[-300:]
if __name__=='__main__':
    K=sys.argv[1].split(',') if len(sys.argv)>1 else list(GEAR)+list(GUN)+list(SH)+list(WM)+list(WA)+list(V)+[k for k in U if k not in SH]
    with Pool(4) as p:
        for k,r in p.imap_unordered(one,K):
            if isinstance(r,str): print(k,r)
    print(len(K))

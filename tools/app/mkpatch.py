# 把各地形补丁的范围汇总进 patches.js
import json,os,re
R=__import__('os').environ.get('WHM_WORK','work')+'/'; V=json.load(open(R+'ter/views.json')); P={}
D=next(d for d in (R+'ter/',R+'ter/d/',R+'dem/') if os.path.exists(d+'m_marathon.json'))
for k,v in V.items():
    f=D+f'm_{k}.json'
    if os.path.exists(f) and os.path.exists(R+f'app/ter/p/{k}_l.webp'): m=json.load(open(f)); P[k]=dict(v=v,b=m['b'],z=m['z'],s=m['s'])
open(R+'app/data/patches.js','w').write('window.PATCH='+json.dumps(P,separators=(',',':'))+';\n'); print(len(P))

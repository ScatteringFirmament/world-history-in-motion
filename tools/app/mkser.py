# ser/series.txt -> app/data/series.js（只收已存在的条目；少于两条的系列不显示）
import json,re,subprocess
R=__import__('os').environ.get('WHM_WORK','work')+'/'
ids=set(subprocess.run(['node','-e',"global.window=global;const fs=require('fs');for(const f of ['conf','rel','events','events2'])eval(fs.readFileSync('app/data/'+f+'.js','utf8'));console.log(EVENTS.map(e=>e.id).join(' '))"],cwd=R,capture_output=True,text=True).stdout.split())
o=[];miss=set();used=set()
for l in open(R+'ser/series.txt').read().strip().split('\n'):
    i,z,e,k,xz,xe,L=l.split('|'); L=L.split(); used|=set(L); miss|={x for x in L if x not in ids}; L=[x for x in L if x in ids]
    if len(L)>1: o.append([i,[z,e],k,[xz,xe],L])
open(R+'app/data/series.js','w').write('// 由 bld/mkser.py 从 ser/series.txt 生成\nwindow.SERIES='+json.dumps(o,ensure_ascii=False,separators=(',',':'))+'.map(([id,n,k,x,l])=>({id,n,k,x,ids:new Set(l)}));\n')
print('系列',len(o),'还没有的条目',len(miss),*sorted(miss)); print('没进任何系列',*sorted(ids-used))

ROOT=__import__('os').environ.get('WHM_WORK','work')+'/'
# ser/series.txt -> app/data/series.js（只收已存在的条目；少于两条的系列不显示）
import json,re,subprocess,os
R=ROOT; APP=os.environ.get('WAPP','app')
ids=set(subprocess.run(['node','-e',"global.window=global;const fs=require('fs');for(const f of ['conf','rel','events','events2','rel3','events3'])if(fs.existsSync('"+APP+"/data/'+f+'.js'))eval(fs.readFileSync('"+APP+"/data/'+f+'.js','utf8'));console.log(EVENTS.map(e=>e.id).join(' '))"],cwd=R,capture_output=True,text=True).stdout.split())
o=[];miss=set();used=set()
# 另一份应用可以带自己的 series_more.txt：同名的替换，其余排在后面
LN=open(R+'ser/series.txt').read().strip().split('\n'); MF=R+APP+'/series_more.txt'
if os.path.exists(MF):
    M={l.split('|')[0]:l for l in open(MF).read().strip().split('\n')}; LN=[M.pop(l.split('|')[0],l) for l in LN]+list(M.values())
for l in LN:
    i,z,e,k,xz,xe,L=l.split('|'); L=L.split(); used|=set(L); miss|={x for x in L if x not in ids}; L=[x for x in L if x in ids]
    if len(L)>1: o.append([i,[z,e],k,[xz,xe],L])
SF=R+APP+'/data/series.js'; os.path.exists(SF) and os.remove(SF); open(SF,'w').write('// 由 bld/mkser.py 从 ser/series.txt 生成\nwindow.SERIES='+json.dumps(o,ensure_ascii=False,separators=(',',':'))+'.map(([id,n,k,x,l])=>({id,n,k,x,ids:new Set(l)}));\n')
print('系列',len(o),'还没有的条目',len(miss),*sorted(miss)); print('没进任何系列',*sorted(ids-used))

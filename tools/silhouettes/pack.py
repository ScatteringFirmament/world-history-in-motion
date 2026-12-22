import json,glob,os
R=__import__('os').environ.get('WHM_WORK','work')+'/'; o={}
for f in sorted(glob.glob(R+'mdl/out/*.json')): o[os.path.basename(f)[:-5]]=json.load(open(f))
open(R+'v3/sm.js','w').write('window.SM='+json.dumps(o,separators=(',',':'))); print(len(o),os.path.getsize(R+'v3/sm.js')//1024,'KB',sorted(o))

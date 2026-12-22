import sys,re,json,subprocess,time
from concurrent.futures import ThreadPoolExecutor
B='https://nara-national-archives-catalog.s3.amazonaws.com/'
rg=sys.argv[1]; par=int(sys.argv[2]); out=open(__import__('os').environ.get('WHM_WORK','work')+f'/nara/hits_{rg}.txt','w')
KW='Gamelin|Weygand|Rommel|Manstein|Lord Gort|Viscount Gort|General Gort|Maxime|Alphonse Georges|Yamaguchi|Kondo'
def keys():
    r=[];tok=None
    while True:
        import urllib.parse as U
        u=f'{B}?list-type=2&max-keys=1000&prefix=descriptions/record-groups/rg_{rg}/'+(f'&continuation-token={U.quote(tok,safe="")}' if tok else '')
        x=subprocess.run(['curl','-sS','-m','30',u],capture_output=True,text=True).stdout
        r+=re.findall(r'<Key>([^<]*)</Key>',x); m=re.search(r'<NextContinuationToken>([^<]*)',x)
        if not m: return r
        tok=m.group(1)
def job(k):
    p=subprocess.run(f"curl -sS -m 300 '{B}{k}' | rg -a -i '\"title\":\"[^\"]*({KW})' ",shell=True,capture_output=True)
    n=0
    for l in p.stdout.splitlines():
        try: d=json.loads(l)
        except Exception: continue
        r=d.get('record',d); t=r.get('title','')
        if not re.search(KW,t,re.I): continue
        o=[x.get('objectUrl') for x in r.get('digitalObjects',[]) if re.search(r'\.(jpe?g|tiff?|png|gif)$',x.get('objectUrl','') or '',re.I)]
        out.write(json.dumps([r.get('naId'),t,len(o),o[:3]])+'\n');n+=1
    out.flush(); return n
t=time.time(); ks=keys(); print(rg,len(ks),'files',flush=True)
with ThreadPoolExecutor(par) as ex: s=sum(ex.map(job,ks))
print(rg,'hits',s,round(time.time()-t),'s')

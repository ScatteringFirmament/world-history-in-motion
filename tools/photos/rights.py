import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
ids='573342963 639193259 169157807 213260143 213260189 213260171 213260099 213259785 266695092'.split()
pat='"naId":('+'|'.join(ids)+')\\b|111-SC-103354_001|111-SC-192982'
rg=int(sys.argv[1])
def job(i):
    k=f'descriptions/record-groups/rg_{rg}/rg_{rg}-{i}.jsonl'
    p=subprocess.run(f"curl -sS -m 90 'https://nara-national-archives-catalog.s3.amazonaws.com/{k}' | rg -a '{pat}'",shell=True,capture_output=True); r=[]
    for l in p.stdout.splitlines():
        try: d=json.loads(l)['record']
        except Exception: continue
        s=l.decode('utf8','ignore') if isinstance(l,bytes) else l
        if str(d['naId']) in ids or '111-SC-103354_001' in s or '111-SC-192982' in s: r.append((d['naId'],d['title'][:90],json.dumps(d.get('useRestriction'))))
    return r
with ThreadPoolExecutor(16) as ex:
    for r in ex.map(job,range(1,401)):
        for x in r: print(*x,sep=' | ',flush=True)
print('done')

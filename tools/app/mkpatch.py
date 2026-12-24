ROOT=__import__('os').environ.get('WHM_WORK','work')+'/'
# 把各地形补丁的范围汇总进 patches.js
import json,os,re
R=ROOT; V=json.load(open(R+'ter/views.json')); P={}; NF={'winterwar2','normandy','normandy2','normandy3','berlin','berlin2','bulge','budapest','budapest2','changping','inchon','mongol1281'}   # 这些近景不铺国家底色
D=next(d for d in (R+'ter/',R+'ter/d/',R+'dem/') if os.path.exists(d+'m_marathon.json'))
for k,v in V.items():
    f=D+f'm_{k}.json'
    if os.path.exists(f) and os.path.exists(R+f'app/ter/a/{k}_l.avif'): m=json.load(open(f)); P[k]=dict(v=v,b=m['b'],z=m['z'],s=m['s'],**({'nf':1} if k in NF else {}))
ALIAS=dict(lincoln1865='washington1814',koenig1701='albert1525',empire1871='versailles',kaiser1918='bismarck1890',reichstag1933='bismarck1890',silent1584='leiden1574',tulip1637='voc1602',rampjaar1672='voc1602',anschluss1938='metternich1848',osman1622='constantinople',patrona1730='constantinople',janissary1826='constantinople',henri1574='krewo1386',gauls390='caesar',gracchus133='caesar',rome64='caesar',auction193='caesar',nika='fourth',schism='fourth',sack1527='rome410',galileo='rome410',stbarth='brumaire',louis14='versailles',charles1='crystal',partition='poland39',avar626='constantinople',siege718='constantinople',rome846='rome410',templars1307='brumaire',belgrade1717='belgrade1456',belgrade1739='belgrade1456',rigas1798='belgrade1456',xuanwu626='shangyang356',anshi755='shangyang356',citeaux1098='cluny1088',code1804='brumaire',encyclopedie1751='brumaire')   # 借用别处的地形图
if os.path.exists(R+'ter/views_more.json'): M=json.load(open(R+'ter/views_more.json')); ALIAS.update(M['alias']); [P[k].update(nf=1) for k in M['nf'] if k in P]
for k,v in ALIAS.items():
  if v in P: P[k]=dict(P[v],src=v)
json.dump(P,open(R+'bld/patches_all.json','w'),separators=(',',':')); print(len(P))

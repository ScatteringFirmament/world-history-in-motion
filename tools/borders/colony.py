ROOT=__import__('os').environ.get('WHM_WORK','work')+'/'
# 殖民地与宗主国同色（重建疆域后要再跑一次）
import json,re
R=ROOT
M='''Kingdom of England|英格兰|England|English Colonial Empire
United Kingdom|英国|Britain|British Colonial Empire,British Raj,British Africa,British Gold Coast,British East India Company,British Cape Colony,British Ceylon,Colony of Natal,Freetown Colony,North West Company
Kingdom of France|法国|France|New France,French India,First French colonial empire,Saint-Domingue,France Antarctique,French Algeria
French Third Republic|法国|France|French Africa,French Indochina,French Colony of Guiana,French Louisiana,New Caledonia,French Mandate for Syria and Lebanon
Kingdom of Portugal|葡萄牙|Portugal|Portuguese Empire,Portuguese Africa,Portuguese Ceylon,Portuguese Colonies
Dutch Republic|荷兰|the Netherlands|Dutch East India Company,Dutch Cape Colony,Dutch Gold Coast,Dutch Ceylon,New Netherland,Dutch East Indies,Netherlands Antilles
Denmark-Norway|丹麦|Denmark|Danish Gold Coast,Danish India,Greenland
Kingdom of Sweden|瑞典|Sweden|New Sweden
German Empire|德国|Germany|German Africa,Kamerun
Kingdom of Belgium|比利时|Belgium|Belgian Congo
Kingdom of Italy|意大利|Italy|Italian Africa
Ottoman Empire|奥斯曼帝国|the Ottoman Empire|Ottoman Tripolitania
Sultanate of Oman|阿曼|Oman|Omani Slave Coast
Commonwealth of Australia|澳大利亚|Australia|Territory of Papua and New Guinea
Spanish Empire|西班牙|Spain|'''
p=R+'app/data/polities.json'; d=json.load(open(p)); K={k[0]:k for k in d['keys']}; key={}
for l in M.split('\n'):
    m,z,e,c=l.split('|')
    for x in filter(None,c.split(',')): K[x][1]=K[m][1]; key[x]=f'{x}|与{z}本土同色|The same colour as {e}'
json.dump(d,open(p,'w'),ensure_ascii=False,separators=(',',':'))
p=R+'app/data/colour.js'; s=open(p).read(); h,b=s.split('`',1); b,t=b.split('`',1); L=[l for l in b.split('\n') if l.split('|')[0] not in key]+list(key.values()); open(p,'w').write(h+'`'+'\n'.join(L)+'`'+t); print(len(key))

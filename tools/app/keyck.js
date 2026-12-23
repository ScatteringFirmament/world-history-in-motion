// 每个条目的国家在当年必须在地图上
global.window=global;const fs=require('fs');for(const f of ['conf','rel','events','events2','scenes','scenes2'])eval(fs.readFileSync(__dirname+'/../app/data/'+f+'.js','utf8'));
const P=JSON.parse(fs.readFileSync(__dirname+'/../app/data/polities.json')),G=JSON.parse(fs.readFileSync(__dirname+'/../app/data/borders.json')).objects.p.geometries.map(g=>g.properties);
for(const e of EVENTS){const s=SCENES[e.id],k=s?s.key:EVKEY[e.id],y=s?.year??Math.floor(e.y),i=P.keys.findIndex(x=>x[0]===k);if(i<0){console.log(e.id,'没有国家',k);continue}if(!G.some(g=>P.names[g.n][2]===i&&g.f<=y&&y<=g.t))console.log(e.id,y,k,P.keys[i].slice(2).join('-'))}

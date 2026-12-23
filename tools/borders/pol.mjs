import fs from 'fs';
const F=JSON.parse(fs.readFileSync('../dl/clio/cliopatria.geojson')).features;const out=[];
for(const f of F){const p=f.properties;if(p.Type!=='POLITY'||p.Name.startsWith('(')||p.ToYear<-500||p.FromYear>1960)continue;const nm=p.Name==='Hungarian Nationalists'&&p.FromYear>1900?"Hungarian People's Republic":p.Name;out.push({type:'Feature',properties:{n:nm,f:Math.max(-500,p.FromYear),t:Math.min(1960,p.ToYear),a:Math.round(p.Area)},geometry:f.geometry})}
fs.writeFileSync('pol.geojson','{"type":"FeatureCollection","features":[\n'+out.map(x=>JSON.stringify(x)).join(',\n')+'\n]}');console.log(out.length);

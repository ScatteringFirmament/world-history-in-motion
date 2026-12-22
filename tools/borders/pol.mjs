import fs from 'fs';
const F=JSON.parse(fs.readFileSync('../dl/clio/cliopatria.geojson')).features;const out=[];
for(const f of F){const p=f.properties;if(p.Type!=='POLITY'||p.Name.startsWith('(')||p.ToYear<-500||p.FromYear>1945)continue;out.push({type:'Feature',properties:{n:p.Name,f:Math.max(-500,p.FromYear),t:Math.min(1945,p.ToYear),a:Math.round(p.Area)},geometry:f.geometry})}
fs.writeFileSync('pol.geojson','{"type":"FeatureCollection","features":[\n'+out.map(x=>JSON.stringify(x)).join(',\n')+'\n]}');console.log(out.length);

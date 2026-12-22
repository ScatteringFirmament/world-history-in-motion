import fs from 'fs';import {geoArea,geoContains,geoBounds} from './npm/node_modules/d3-geo/dist/d3-geo.mjs';
const clio=JSON.parse(fs.readFileSync('dl/clio/cliopatria.geojson')).features;
const rnd=c=>typeof c[0]==='number'?[+c[0].toFixed(3),+c[1].toFixed(3)]:c.map(rnd);
const fixPoly=p=>p.map((r,i)=>{const big=geoArea({type:'Polygon',coordinates:[r]})>2*Math.PI;return (i===0?big:!big)?r.slice().reverse():r});
const fix=g=>g.type==='Polygon'?{type:g.type,coordinates:fixPoly(g.coordinates)}:{type:g.type,coordinates:g.coordinates.map(fixPoly)};
const pts={1943:{Kiev:[30.5,50.4],Minsk:[27.6,53.9],Orel:[36,53],Kursk:[36.2,51.7],Moscow:[37.6,55.7],Warsaw:[21,52.2],Paris:[2.3,48.8],Riga:[24.1,56.9],Crimea:[34.1,45],Belgrade:[20.5,44.8],Athens:[23.7,38],Oslo:[10.7,59.9],Smolensk:[32,54.8],Rome:[12.5,41.9],Prague:[14.4,50.1]},1588:{London:[0,51.5],Paris:[2.3,48.8],Lisbon:[-9.1,38.8],Madrid:[-3.7,40.4],Antwerp:[4.4,51.2],Amsterdam:[4.9,52.4],Edinburgh:[-3.2,55.9],Dublin:[-6.3,53.3],Milan:[9.2,45.5],Lille:[3,50.5],Hamburg:[10,53.5],Galway:[-8.8,53.2]}};
const out={};
for(const Y of [1943,1588]){out[Y]=clio.filter(f=>{const p=f.properties;return p.Type==='POLITY'&&!p.Name.startsWith('(')&&p.FromYear<=Y&&Y<=p.ToYear}).map(f=>({type:'Feature',properties:{n:f.properties.Name,a:f.properties.Area},geometry:fix({type:f.geometry.type,coordinates:rnd(f.geometry.coordinates)})})).sort((a,b)=>b.properties.a-a.properties.a);
 for(const k in pts[Y])console.log(Y,k,out[Y].filter(f=>geoContains(f,pts[Y][k])).map(f=>f.properties.n).join('/'));
 console.log(Y,out[Y].filter(f=>{const b=geoBounds(f);return b[0][0]<70&&b[1][0]>-14&&b[1][1]>36}).map(f=>f.properties.n).join(', '))}
const su=clio.find(f=>f.properties.Name==='Union of Soviet Socialist Republics'&&f.properties.FromYear<=1940&&f.properties.ToYear>=1940);
fs.writeFileSync('v2/pol2.js','window.POL2='+JSON.stringify(out)+';window.SU40='+JSON.stringify({type:'Feature',properties:{},geometry:fix({type:su.geometry.type,coordinates:rnd(su.geometry.coordinates)})}));

// extracts the scenes' geometry from the public datasets into small files for the mockup
import fs from 'fs';import {geoArea,geoContains} from './npm/node_modules/d3-geo/dist/d3-geo.mjs';
const clio=JSON.parse(fs.readFileSync('dl/clio/cliopatria.geojson')).features;
const adm=JSON.parse(fs.readFileSync('dl/ne/admin1.geojson')).features;
const rnd=(c,k)=>typeof c[0]==='number'?[+c[0].toFixed(k),+c[1].toFixed(k)]:c.map(x=>rnd(x,k));
const fixPoly=p=>p.map((r,i)=>{const big=geoArea({type:'Polygon',coordinates:[r]})>2*Math.PI;return (i===0?big:!big)?r.slice().reverse():r});
const fix=g=>g.type==='Polygon'?{type:g.type,coordinates:fixPoly(g.coordinates)}:{type:g.type,coordinates:g.coordinates.map(fixPoly)};
const out={};
for(const Y of [1812,1942,-480,400,1776]){
  out[Y]=clio.filter(f=>{const p=f.properties;return p.Type==='POLITY'&&!p.Name.startsWith('(')&&p.FromYear<=(Y===1812?1811:Y)&&(Y===1812?1811:Y)<=p.ToYear})
   .map(f=>({type:'Feature',properties:{n:f.properties.Name,a:f.properties.Area},geometry:fix({type:f.geometry.type,coordinates:rnd(f.geometry.coordinates,3)})})).sort((a,b)=>b.properties.a-a.properties.a);
  if(Y===1812){const o=clio.find(f=>f.properties.Name==='First French Empire'&&f.properties.FromYear===1812);out.OCC=[{type:'Feature',properties:{n:'occ'},geometry:fix({type:o.geometry.type,coordinates:rnd(o.geometry.coordinates,3)})}];const g=clio.find(f=>f.properties.Name==='Kingdom of Prussia'&&f.properties.FromYear===1807);out[Y].push({type:'Feature',properties:{n:'Kingdom of Prussia',a:g.properties.Area},geometry:fix({type:g.geometry.type,coordinates:rnd(g.geometry.coordinates,3)})});
    for(const [nm,pt] of [['Berlin',[13.4,52.5]],['Königsberg',[20.5,54.7]],['Breslau',[17,51.1]],['Kowno',[23.9,54.9]],['Moscow',[37.6,55.75]]])console.log(nm,out[Y].filter(f=>geoContains(f,pt)).map(f=>f.properties.n))}
  console.log(Y,out[Y].length);
}
const keep=adm.filter(f=>['Malaysia','Singapore','Thailand','Indonesia','Brunei'].includes(f.properties.admin)&&f.properties.longitude<112)
 .map(f=>({type:'Feature',properties:{c:f.properties.admin,n:f.properties.name,zh:f.properties.name_zh,x:f.properties.longitude,y:f.properties.latitude},geometry:fix({type:f.geometry.type,coordinates:rnd(f.geometry.coordinates,3)})}));
const eu=adm.filter(f=>['Greece','Turkey','Bulgaria','Albania','Macedonia','North Macedonia'].includes(f.properties.admin)).map(f=>({type:'Feature',properties:{c:f.properties.admin,n:f.properties.name,zh:f.properties.name_zh},geometry:fix({type:f.geometry.type,coordinates:rnd(f.geometry.coordinates,3)})}));
fs.writeFileSync('mock/data/data.js','window.POL='+JSON.stringify(out)+';window.PROV='+JSON.stringify(keep)+';window.PROV2='+JSON.stringify(eu)+';window.W10='+fs.readFileSync('npm/node_modules/world-atlas/countries-10m.json')+';window.W50='+fs.readFileSync('npm/node_modules/world-atlas/land-50m.json'));

const us=adm.filter(f=>['United States of America','Canada'].includes(f.properties.admin)).map(f=>({type:'Feature',properties:{c:f.properties.admin,n:f.properties.name},geometry:fix({type:f.geometry.type,coordinates:rnd(f.geometry.coordinates,2)})}));
fs.appendFileSync('mock/data/data.js',';window.PROV3='+JSON.stringify(us));

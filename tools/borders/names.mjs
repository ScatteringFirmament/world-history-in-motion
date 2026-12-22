import fs from 'fs';
const F=JSON.parse(fs.readFileSync('../dl/clio/cliopatria.geojson')).features; console.log(F.length,F[0].properties);
const P=F.filter(f=>{const p=f.properties;return p.ToYear>=-500&&p.FromYear<=1945}); console.log('in range',P.length);
const ty={};for(const f of P)ty[f.properties.Type]=(ty[f.properties.Type]||0)+1;console.log(ty);
const N={};for(const f of P){const p=f.properties;if(p.Type!=='POLITY')continue;const n=N[p.Name]||(N[p.Name]={n:p.Name,a:0,from:1e9,to:-1e9,w:0,par:p.Name.startsWith('('),m:new Set(),c:0});n.a=Math.max(n.a,p.Area);n.from=Math.min(n.from,Math.max(-500,p.FromYear));n.to=Math.max(n.to,Math.min(1945,p.ToYear));n.w+=Math.sqrt(p.Area)*(Math.min(1945,p.ToYear)-Math.max(-500,p.FromYear)+1);n.c++;if(p.MemberOf)n.m.add(p.MemberOf)}
const L=Object.values(N).sort((a,b)=>b.w-a.w);console.log('names',L.length,'paren',L.filter(x=>x.par).length);
fs.writeFileSync('names.json',JSON.stringify(L.map(x=>({...x,m:[...x.m]}))));
let pts=0;const cnt=c=>typeof c[0]==='number'?1:c.reduce((s,x)=>s+cnt(x),0);for(const f of P)pts+=cnt(f.geometry.coordinates);console.log('pts',pts);
for(const y of [-500,-200,1,400,800,1200,1453,1700,1812,1900,1943])console.log(y,P.filter(f=>{const p=f.properties;return p.Type==='POLITY'&&!p.Name.startsWith('(')&&p.FromYear<=y&&p.ToYear>=y}).length);

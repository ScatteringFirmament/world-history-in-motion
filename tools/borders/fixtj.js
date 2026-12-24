const ROOT=(process.env.WHM_WORK||'work')+'/';
// 疆域数据里天津各国租界给放大成几十公里的方块：去掉这些小块，并进包着它们的那一国
const fs=require('fs'),S=ROOT,tj=require(S+'app/lib/topojson-client.min.js');
const src=fs.existsSync(S+'bld/borders_before_tj.json')?S+'bld/borders_before_tj.json':S+'app/data/borders.json',T=JSON.parse(fs.readFileSync(src,'utf8')),P0=JSON.parse(fs.readFileSync(S+'app/data/polities.json','utf8')),K=P0.names.map(q=>P0.keys[q[2]]),G=T.objects.p.geometries;
const [sx,sy]=T.transform.scale,[tx,ty]=T.transform.translate,BB={};
const ab=i=>{i=i<0?~i:i;if(BB[i])return BB[i];let x=0,y=0,b=[1e9,1e9,-1e9,-1e9];for(const[a,c]of T.arcs[i]){x+=a;y+=c;const X=x*sx+tx,Y=y*sy+ty;b=[Math.min(b[0],X),Math.min(b[1],Y),Math.max(b[2],X),Math.max(b[3],Y)]}return BB[i]=b};
const ins=r=>r.every(i=>{const b=ab(i);return b[0]>116.7&&b[1]>38.6&&b[2]<118&&b[3]<39.85}),polys=g=>g.type==='Polygon'?[g.arcs]:g.type==='MultiPolygon'?g.arcs:[],set=(g,o)=>{if(o.length===1){g.type='Polygon';g.arcs=o[0]}else{g.type='MultiPolygon';g.arcs=o}};
const cut=[];for(const g of G){const P=polys(g),o=P.filter(q=>!ins(q[0]));if(o.length!==P.length){for(const q of P)if(ins(q[0]))cut.push({f:g.properties.f,t:g.properties.t,g:{type:'Polygon',arcs:q}});if(o.length)set(g,o);else g.kill=1}}
T.objects.p.geometries=G.filter(g=>!g.kill);const HOST=/^(Qing Dynasty|Republic of China|People's Republic of China|Empire of Japan)$|China|Manchu/;let n=0;
for(const g of T.objects.p.geometries){const p=g.properties,nm=K[p.n]?.[0]||'';if(!HOST.test(nm)||p.t<1860)continue;const y=p.f,c=cut.filter(q=>q.f<=p.t&&q.t>=p.f&&q.f<=Math.max(y,q.f)&&(q.f<=y&&q.t>=y||q.f>=p.f&&q.t<=p.t));if(!c.length)continue;
 const mine=new Set;polys(g).flat(2).forEach(i=>mine.add(i<0?~i:i));const touch=c.some(q=>q.g.arcs.flat().some(i=>mine.has(i<0?~i:i)));if(!touch)continue;
 const m=tj.mergeArcs(T,[{type:g.type,arcs:g.arcs},...c.map(q=>q.g)]);const o=m.arcs.map(q=>q.filter((r,j)=>!j||!ins(r)));set(g,o);n++;console.log(nm,p.f,p.t,c.length)}
console.log('去掉',cut.length,'块，并进',n,'个时段');fs.writeFileSync(S+'app/data/borders.json',JSON.stringify(T));

// 按 CONF.end 出一份公开用的数据：截掉以后的疆域，去掉用不到的地形补丁。node split.mjs
import fs from 'fs';
const T=JSON.parse(fs.readFileSync('borders1960.json')),P=JSON.parse(fs.readFileSync('polities1960.json')),END=+fs.readFileSync('../app/data/conf.js','utf8').match(/end:(\d+)/)[1];
const O=Object.keys(T.objects)[0],G=T.objects[O].geometries.filter(g=>g.properties.f<=END),nm=new Map(),ky=new Map(),ar=new Map();
const names=[],keys=[],arcs=[],aw=a=>Array.isArray(a)?a.map(aw):(()=>{const i=a<0?~a:a;if(!ar.has(i)){ar.set(i,arcs.length);arcs.push(T.arcs[i])}const j=ar.get(i);return a<0?~j:j})();
// 名字、国家按原来的次序留下用到的
const un=new Set(G.map(g=>g.properties.n)),uk=new Set([...un].map(n=>P.names[n][2]));P.keys.forEach((k,i)=>{if(uk.has(i)){ky.set(i,keys.length);keys.push(k)}});
P.names.forEach((n,i)=>{if(un.has(i)){nm.set(i,names.length);names.push([n[0],n[1],ky.get(n[2]),...n.slice(3)])}});
for(const g of G){g.properties={...g.properties,n:nm.get(g.properties.n)};if(g.arcs)g.arcs=aw(g.arcs)}
T.objects[O].geometries=G;T.arcs=arcs;fs.writeFileSync('../app/data/borders.json',JSON.stringify(T));fs.writeFileSync('../app/data/polities.json',JSON.stringify({...P,names,keys}));
console.log(END,'国家',keys.length,'/',P.keys.length,'形状',G.length,'弧',arcs.length);

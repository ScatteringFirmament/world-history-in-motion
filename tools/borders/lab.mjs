import fs from 'fs';import polylabel from 'polylabel';import * as topo from 'topojson-client';
const T=JSON.parse(fs.readFileSync('borders.json')),O=T.objects.p.geometries;const pl=polylabel.default||polylabel;
const M=([x,y])=>[(x+180)/360,(1-Math.asinh(Math.tan(Math.max(-85,Math.min(85,y))*Math.PI/180))/Math.PI)/2],U=([x,y])=>[x*360-180,Math.atan(Math.sinh(Math.PI*(1-2*y)))*180/Math.PI];
const area=r=>{let s=0;for(let i=0,j=r.length-1;i<r.length;j=i++)s+=(r[j][0]-r[i][0])*(r[j][1]+r[i][1]);return Math.abs(s/2)};let n=0;
for(const g of O){const f=topo.feature(T,g).geometry;if(!f)continue;const P=(f.type==='Polygon'?[f.coordinates]:f.coordinates).map(p=>p.map(r=>r.map(M)));let b=null,ba=0;for(const p of P){const a=area(p[0]);if(a>ba){ba=a;b=p}}if(!b)continue;const q=pl(b,Math.sqrt(ba)/60+1e-6);const u=U(q);
 // 横向可用宽度：在标注点画一条水平线，取多边形内的长度
 let xs=[];for(const r of b)for(let i=0,j=r.length-1;i<r.length;j=i++){const [ax,ay]=r[j],[bx,by]=r[i];if((ay>q[1])!==(by>q[1]))xs.push(ax+(q[1]-ay)/(by-ay)*(bx-ax))}xs.sort((a,b)=>a-b);let w=0;for(let i=0;i+1<xs.length;i+=2)if(xs[i]<=q[0]&&q[0]<=xs[i+1])w=2*Math.min(q[0]-xs[i],xs[i+1]-q[0]);
 g.properties.l=[+u[0].toFixed(2),+u[1].toFixed(2),Math.round(w*1e5),Math.round(Math.sqrt(ba)*1e5)];n++}
fs.writeFileSync('../app/data/borders.json',JSON.stringify(T));fs.copyFileSync('polities.json','../app/data/polities.json');console.log(n,fs.statSync('../app/data/borders.json').size>>10,'KB');

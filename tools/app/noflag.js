// 用法：node noflag.js 年份 西,南,东,北
global.window={};const D=(process.env.WHM_WORK||'work')+'/app/data/';require(D+'info.js');require(D+'info2.js');const P=JSON.parse(require('fs').readFileSync(D+'polities.json')),B=JSON.parse(require('fs').readFileSync(D+'borders.json')),I=window.INFO;
const [y,b]=[+process.argv[2],process.argv[3].split(',').map(Number)];const seen={};for(const g of B.objects.p.geometries){const p=g.properties;if(p.f>y||p.t<y)continue;const l=p.l;if(l&&(l[0]<b[0]||l[0]>b[2]||l[1]<b[1]||l[1]>b[3]))continue;const k=P.keys[P.names[p.n][2]][0];let f=I[k]?.f;if(Array.isArray(f)){let r=null;for(const [a,q] of f)if(y>=a)r=q;f=r}if(!f)seen[k]=[P.names[p.n][1],p.a|0]}
console.log(y,Object.entries(seen).sort((a,b)=>b[1][1]-a[1][1]).map(([k,v])=>k+'/'+v[0]+' '+v[1]).join(' | '))

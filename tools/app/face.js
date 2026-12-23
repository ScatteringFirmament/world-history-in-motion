// 剪影朝向：跟着自己一方最近的箭头走，没有箭头就朝向敌人。剪影原图一律朝右
const {SCENES,PATCH}=require('./dump.js'),SIDE=JSON.parse(require('fs').readFileSync(__dirname+'/side.json','utf8'));
const out={},log=[];
for(const id in SCENES){const s=SCENES[id],sd=SIDE[id]||{};const u=s.b?.u||[],A=new Set(u.map(r=>r[0]).filter(Boolean)),B=new Set(u.map(r=>r[6]).filter(Boolean));let n=-1;
 for(const o of s.o){n++;if(o.k!=='ic')continue;const st=o.s?o.s[0]:0,pid=s.st[st].pid||id;if(!PATCH[pid])continue;const z=512*2**PATCH[pid].z,X=c=>[(c[0]+180)/360*z,(1-Math.asinh(Math.tan(c[1]*Math.PI/180))/Math.PI)/2*z],on=q=>!q.s||q.s.includes(st);
  const [x0,y0]=X(o.at),x=x0+(o.dx||0),y=y0+(o.dy||0);let own=A.has(o.m)!==B.has(o.m)?(A.has(o.m)?'A':'B'):null;const W=[];
  for(const w of s.o){if(w.k!=='way'||!on(w))continue;const p=w.p.map(X);let bd=1e9,bi=0,L=0;for(let i=0;i<p.length-1;i++)for(let t=0;t<=1;t+=.1){const a=p[i][0]+(p[i+1][0]-p[i][0])*t,b=p[i][1]+(p[i+1][1]-p[i][1])*t,d=Math.min(Math.hypot(a-x0,b-y0)*.999,Math.hypot(a-x,b-y));if(d<bd){bd=d;bi=i}}
   const dx=p[bi+1][0]-p[bi][0],dy=p[bi+1][1]-p[bi][1],tx=p.at(-1)[0]-p[0][0],ty=p.at(-1)[1]-p[0][1];let g=Math.abs(dx)>.25*Math.hypot(dx,dy)?Math.sign(dx):Math.abs(tx)>.18*Math.hypot(tx,ty)?Math.sign(tx):0;W.push({d:bd,g,sd:sd[w.c],c:w.c,tip:X(w.p.at(-1))})}
  W.sort((a,b)=>a.d-b.d);const near=W[0];if(!own&&near&&near.d<80)own=near.sd;let w=W.find(q=>q.sd===own&&q.d<130)||null,dir=0,why='';if(near&&near.d<25&&near.sd&&(!own||near.sd===own))w=near;if(w&&w.g){dir=w.g;why='箭头'}
  if(!dir){let ex=0,en=0;for(const q of s.o){if(!on(q)||!sd[q.c]||sd[q.c]===own)continue;if(q.k==='blk'){ex+=X(q.at)[0];en++}else if(q.k==='way'){ex+=X(q.p[0])[0];en++}}if(en&&Math.abs(ex/en-x)>8){dir=Math.sign(ex/en-x);why='朝敌'}}
  if(!dir)continue;const f=dir<0?1:0;if(f!==(o.f?1:0)){(out[id]??=[]).push([n,f]);log.push(`${id} 阶段${o.s||'*'} ${o.m} ${own||'?'} ${f?'→左':'→右'} (${why}${w?' '+w.d.toFixed(0):''})`)}}}
module.exports=out;if(require.main===module){console.log(log.length);console.log(log.join('\n'));require('fs').writeFileSync(__dirname+'/face.json',JSON.stringify(out))}

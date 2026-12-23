// 颜色 -> 阵营：头像卡所属一方、旗号、手工补
const {SCENES}=require('./dump.js');const out={},unk=[];
for(const id in SCENES){const s=SCENES[id],m={};const v=(c,sd)=>{(m[c]??={A:0,B:0,n:[]})[sd]++};const A=new Set((s.b?.A?.p||[]).map(p=>p[0])),B=new Set((s.b?.B?.p||[]).map(p=>p[0]));
 for(const o of s.o){if(o.k==='cmd'&&o.c){if(A.has(o.f))v(o.c,'A');else if(B.has(o.f))v(o.c,'B');else if(o.fl&&o.fl===s.b?.A?.f)v(o.c,'A');else if(o.fl&&o.fl===s.b?.B?.f)v(o.c,'B')}
  if(o.k==='ul'){const f=(o.m_||'').replace(/^f:/,'');if(f&&f===s.b?.A?.f)v(o.c,'A');else if(f&&f===s.b?.B?.f)v(o.c,'B')}}
 const cs=new Set(s.o.filter(o=>['way','blk','ul','cmd'].includes(o.k)).map(o=>o.c));const r={},bad=[];for(const c of cs){const q=m[c];if(q&&q.A!==q.B&&!(q.A&&q.B))r[c]=q.A>q.B?'A':'B';else bad.push(c+(q?JSON.stringify([q.A,q.B]):'')+' '+[...new Set(s.o.filter(o=>o.c===c&&o.t).map(o=>o.t[0]))].slice(0,3).join('/'))}
 out[id]=r;if(bad.length)unk.push(id+' ['+(s.b?.A?.name?.[0]||'')+' vs '+(s.b?.B?.name?.[0]||'')+'] 已知 '+JSON.stringify(r)+'  未知 '+bad.join(' ; '))}
module.exports=out;if(require.main===module)console.log(unk.join('\n'))

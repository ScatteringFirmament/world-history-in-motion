// 地形补丁按内容挑：公开版只留自己的条目用得到的 → app/data/patches.js。node patchset.js [另一份应用目录：放全部]
const fs=require('fs'),R=__dirname+'/../';global.window=global;const vm=require('vm');const A=JSON.parse(fs.readFileSync(R+'bld/patches_all.json'));
for(const f of ['conf','rel','events','events2','scenes','scenes2'])vm.runInThisContext(fs.readFileSync(R+'app/data/'+f+'.js','utf8'));
const own=new Set(EVENTS.map(e=>e.id));for(const k in SCENES)for(const s of SCENES[k].st)if(s.pid)own.add(s.pid);
const keep={};for(const k in A){const p=A[k];if(own.has(k)||own.has(p.src))keep[k]=p}
// 别的条目的补丁若盖住本版某个条目、而且比已有的更细，也留下
const cov=(p,e)=>e.p&&e.p[0]>p.b[0]&&e.p[0]<p.b[2]&&e.p[1]>p.b[1]&&e.p[1]<p.b[3];
for(const e of EVENTS){if(A[e.id])continue;const best=o=>Object.entries(o).filter(([k,p])=>cov(p,e)).sort((a,b)=>b[1].z-a[1].z)[0];const a=best(A),b=best(keep);if(a&&(!b||a[1].z>b[1].z+.6&&b[1].z<7.4)){keep[a[1].src||a[0]]=A[a[1].src||a[0]];console.log('借用',e.id,a[0],a[1].z,'原',b?.[0],b?.[1].z)}}
const o=Object.fromEntries(Object.entries(A).filter(([k])=>keep[k]));fs.writeFileSync(R+'app/data/patches.js','window.PATCH='+JSON.stringify(o)+';\n');if(process.argv[2])fs.writeFileSync(R+process.argv[2]+'/data/patches.js','window.PATCH='+JSON.stringify(A)+';\n');console.log('全部',Object.keys(A).length,'公开',Object.keys(o).length,'去掉',Object.keys(A).filter(k=>!keep[k]).join(' '));

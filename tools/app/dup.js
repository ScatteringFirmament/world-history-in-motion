// 找小事（facts.js）与条目重复：同一年或差一年的都列出来
global.window=global;const fs=require('fs'),A=__dirname+'/../'+(process.env.WAPP||'app')+'/data/';for(const f of ['conf','rel','events','events2','facts','rel3','events3','facts3'].filter(f=>fs.existsSync(A+f+'.js')))eval(fs.readFileSync(A+f+'.js','utf8'));
const g=s=>new Set([...s.replace(/[《》“”·，。、（）\d年月日\s]/g,'')].map((c,i,a)=>c+(a[i+1]||'')));
for(const f of FACTS){const y=Math.floor(f.y);const zh=f.zh?.t||f.zh||f[1],en=f.en?.t||f.en;const L=EVENTS.filter(e=>Math.abs(Math.floor(e.y)-y)<1);if(!L.length)continue;console.log(y,JSON.stringify(zh),'‖',L.map(e=>Math.floor(e.y)+e.zh.t+'('+e.id+')').join('；'))}

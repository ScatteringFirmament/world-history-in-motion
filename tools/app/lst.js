// 条目清单（按应用数据）：node lst.js [md]
global.window=global;const fs=require('fs'),A=__dirname+'/../app/data/';for(const f of ['rel','events','events2'])eval(fs.readFileSync(A+f+'.js','utf8'));
const E=EVENTS.slice().sort((a,b)=>a.y-b.y);if(process.argv[2]!=='md'){console.log(E.length)}else{
const P=[[-600,-27,'古典时代'],[-27,476,'罗马帝国与古代晚期'],[476,1000,'黑暗时代'],[1000,1300,'中世纪盛期'],[1300,1500,'中世纪晚期'],[1500,1700,'近代早期'],[1700,1815.5,'启蒙与革命'],[1815.5,1914,'十九世纪'],[1914,1939,'一战与两次大战之间'],[1939,1945.7,'第二次世界大战'],[1945.7,1961,'战后']];
let o='# 事件清单\n\n规则：每篇都是一场不可再拆的战役，或一个事件。这份清单由 `tools/app/lst.js` 按应用里的数据生成，条目都有中英文正文。共 '+E.length+' 条。\n';
for(const [a,b,n] of P){const L=E.filter(e=>e.y>=a&&e.y<b);o+=`\n## ${n}（${L.length}）\n`+L.map(e=>`- ${e.zh.d}　${e.zh.t}${e.k==='b'?'（战役）':''}`).join('\n')+'\n'}process.stdout.write(o)}

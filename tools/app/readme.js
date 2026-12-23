// README 展示图：node readme.js 语言 条目 阶段 输出 宽 高 缩放
const {go}=require('./shot.js');const [,,l,id,st,out,w,h,d]=process.argv;
go(async(p,idle)=>{await p.evaluate(l=>APP.lang(l),l);await p.evaluate(i=>APP.openEv(i),id);await idle(2600);await p.click(`#stg button >> nth=${st}`);await idle(3200);await p.screenshot({path:out})},{l,w:+w,h:+h,d:+d,to:60000});

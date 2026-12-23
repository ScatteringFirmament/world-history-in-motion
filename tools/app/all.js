// 打开每个事件的每个阶段，看有没有报错；node all.js 第几份 共几份 语言
const {go}=require('./shot.js');const [,,a,n,l]=process.argv;
go(async(p,idle)=>{const err=[];await p.setViewportSize({width:1100,height:640});let cur='';p.on('pageerror',e=>err.push(cur+' '+e.message.slice(0,140)));p.on('console',m=>m.type()==='error'&&err.push(cur+' C '+m.text().slice(0,140)));
await p.evaluate(l=>APP.lang(l),l);const ids=await p.evaluate(()=>EVENTS.map(e=>e.id));const nt=[];
for(const id of ids.filter((_,i)=>i%n==a)){cur=id;await p.evaluate(i=>APP.openEv(i),id);await p.waitForTimeout(90);const k=await p.evaluate(()=>[...document.querySelectorAll('#stg button')].filter(b=>b.offsetParent).length);for(let i=1;i<k;i++){await p.click(`#stg button >> nth=${i}`);await p.waitForTimeout(110)}
const t=await p.evaluate(()=>[document.querySelector('#pn').innerText.length,/待补充|To be added|To come/.test(document.querySelector('#pn').innerText),[...document.querySelectorAll('#pn img')].filter(x=>!x.src||x.complete&&!x.naturalWidth).length]);if(t[0]<400||t[1]||t[2])nt.push(id+JSON.stringify(t))}
console.log(a,l,ids.length,'错误',[...new Set(err)].slice(0,12),'短/缺',nt.join(' '))},{l});

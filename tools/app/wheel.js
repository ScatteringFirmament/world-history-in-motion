// 时间轴的滚轮：竖向缩放、横向滑动：node wheel.js [语言]
const {go}=require('./shot.js');go(async(p,idle)=>{const R=()=>p.evaluate(()=>APP.S.rng&&APP.S.rng.map(v=>+v.toFixed(3))),w=()=>p.waitForTimeout(700);const b=await p.evaluate(()=>{const r=document.getElementById('ts').getBoundingClientRect();return [r.left+r.width/2,r.top+60,r.width]});await p.mouse.move(b[0],b[1]);
console.log('宽',b[2]);await p.mouse.wheel(120,0);await w();console.log('未放大时横滚',await R());
for(let i=0;i<8;i++)await p.mouse.wheel(0,-100);await w();const a=await R();console.log('放大',a);
await p.mouse.wheel(120,0);await w();const c=await R();console.log('右一格',c,'宽度不变',Math.abs((c[1]-c[0])-(a[1]-a[0]))<.01,'移动占窗宽',((c[0]-a[0])/(a[1]-a[0])).toFixed(3));
await p.mouse.wheel(-120,0);await w();console.log('左一格',await R());
await p.keyboard.down('Shift');await p.mouse.wheel(0,120);await p.keyboard.up('Shift');await w();console.log('Shift+竖滚',await R());
for(let i=0;i<60;i++)await p.mouse.wheel(-400,3);await w();console.log('滚到最左',await R());for(let i=0;i<150;i++)await p.mouse.wheel(400,-3);await w();console.log('滚到最右',await R());
await p.evaluate(()=>APP.openEv('hastings'));await idle(800);const d=await R();const t0=await p.evaluate(()=>APP.S.t);await p.mouse.move(b[0],b[1]);await p.mouse.wheel(0,-100);await p.mouse.wheel(0,-100);await p.mouse.wheel(0,-100);await w();const g=await R();await p.screenshot({path:'out/wh1.png'});for(let i=0;i<3;i++)await p.mouse.wheel(100,0);await w();console.log('选中国家',d,g,await R(),'当前时间没变',t0===await p.evaluate(()=>APP.S.t));await p.screenshot({path:'out/wh2.png'});
console.log('重画一次',await p.evaluate(()=>{const t=performance.now();for(let i=0;i<20;i++)APP.S.play||APP.setT(APP.S.t);return ((performance.now()-t)/20).toFixed(1)+' 毫秒'}))},{l:process.argv[2]||'zh-CN',w:1440,h:900});

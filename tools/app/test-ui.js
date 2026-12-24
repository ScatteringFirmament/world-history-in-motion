const ROOT=(process.env.WHM_WORK||'work')+'/';
const {go}=require('./shot.js');const O=(ROOT+'bld/');go(async(p,idle)=>{
await p.evaluate(()=>{window.__f=0;window.__y=new Set();const q=()=>{__f++;__y.add(Math.floor(APP.S.t));requestAnimationFrame(q)};q();APP.setT(1000);APP.S.sp=4;APP.play(true)});await p.waitForTimeout(6000);console.log('播放6秒',await p.evaluate(()=>[__f,__y.size,APP.S.t.toFixed(1)]));await p.screenshot({path:O+'e1.png'});await p.keyboard.press('Space');console.log('暂停',await p.evaluate(()=>APP.S.play));
// 滚轮
await p.mouse.move(900,420);const z0=await p.evaluate(()=>APP.map.getZoom());for(let i=0;i<6;i++){await p.mouse.wheel(0,-240);await p.waitForTimeout(120)}await p.waitForTimeout(700);console.log('滚轮缩放',z0.toFixed(2),'->',(await p.evaluate(()=>APP.map.getZoom())).toFixed(2));
// 悬停、点击
await p.mouse.move(860,430);await p.waitForTimeout(400);console.log('悬停',await p.evaluate(()=>document.getElementById('tip').hidden?'无':document.getElementById('tip').innerText.replace(/\n/g,' | ')));await p.mouse.click(860,430);await p.waitForTimeout(500);console.log('选中',await p.evaluate(()=>[APP.S.sel,document.querySelector('#card .cn').innerText,APP.S.rng.map(v=>v.toFixed(0)).join('~')].join(' / ')));await p.screenshot({path:O+'e2.png'});
// 搜索
await p.fill('#q','大明');await p.waitForTimeout(150);console.log('搜索',await p.evaluate(()=>document.getElementById('qr').innerText.replace(/\n/g,' | ').slice(0,120)));await p.keyboard.press('Enter');await idle(2300);console.log(await p.evaluate(()=>[document.querySelector('#card .cn').innerText,APP.S.t.toFixed(1)].join(' ')));await p.screenshot({path:O+'e3.png'});
// 时间轴拖动
const b=await p.locator('#ts').boundingBox();await p.mouse.move(b.x+200,b.y+90);await p.mouse.down();await p.mouse.move(b.x+400,b.y+90,{steps:5});await p.mouse.up();console.log('拖动后',await p.evaluate(()=>APP.S.t.toFixed(1)));
await p.click('#lb');await p.click('[data-l=en]');await p.waitForTimeout(300);console.log('英文',await p.evaluate(()=>document.querySelector('#card .cn').innerText+' / '+document.getElementById('logo').innerText));await p.click('#sws [data-k=con]');await p.click('#gl');await idle(2200);await p.screenshot({path:O+'e4.png'})});

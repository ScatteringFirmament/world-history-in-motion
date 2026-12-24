const ROOT=(process.env.WHM_WORK||'work')+'/';
// 截图：搜索框与系列面板。node ser.js 语言 词 系列id 条目id
const {go}=require('./shot.js');const O=(ROOT+'bld/');const [,,l,w,s,e]=process.argv;
go(async(p,idle)=>{const er=[];p.on('pageerror',x=>er.push(x.message));await p.evaluate(l=>APP.lang(l),l);await p.fill('#q',w);await idle(400);await p.screenshot({path:O+'ser_1.png'});
 await p.evaluate(()=>{document.getElementById('q').value='';document.getElementById('qr').hidden=true});await p.evaluate(s=>APP.openSer(s),s);await idle(2300);await p.screenshot({path:O+'ser_2.png'});
 if(e){await p.click(`#pn [data-e="${e}"]`);await idle(2600);await p.screenshot({path:O+'ser_3.png'});await p.click('#cx');await idle(1200);await p.screenshot({path:O+'ser_4.png'});console.log(await p.evaluate(()=>[APP.S.ser,APP.S.ev,document.querySelector('.last b')?.textContent].join()))}console.log(er.join('\n')||'无错')},{l});

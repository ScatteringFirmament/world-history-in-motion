// 查右侧面板里被自动缩得太小的字：node tiny.js 第几份 共几份 语言 下限
const {go}=require('./shot.js');const [,,a,n,l,m]=process.argv;go(async p=>{await p.evaluate(l=>{APP.lang(l);APP.map._render=()=>APP.map;APP.map.triggerRepaint=()=>{}},l);const ids=await p.evaluate(()=>EVENTS.map(e=>e.id));const o=[];
for(const id of ids.filter((_,i)=>i%n==a))o.push(...await p.evaluate(async([id,m])=>{APP.openEv(id);await new Promise(r=>setTimeout(r,25));return [...document.querySelectorAll('#pn .n b,#pn .n small,#pn .pt b,#pn .pt small,#pn .u .m')].map(e=>[parseFloat(getComputedStyle(e).fontSize),e.innerText,e.closest('.pt')?'人':'兵']).filter(q=>q[0]<m&&q[1]).map(q=>`${id} ${q[2]} ${q[0].toFixed(1)} ${q[1]}`)},[id,+m]));
console.log(o.join('\n'))},{l});

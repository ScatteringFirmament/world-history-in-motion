const ROOT=(process.env.WHM_WORK||'work')+'/';
// node mapshot.js 语言 '[[年,经,纬,级别,国家键或null],…]' 输出前缀
const {go}=require('./shot.js');const [,,l,js,o]=process.argv;go(async(p,idle)=>{await p.evaluate(l=>APP.lang(l),l);let i=0;for(const [y,x,la,z,k] of JSON.parse(js)){await p.evaluate(([y,x,la,z,k])=>{APP.setT(y);if(k)APP.pick(APP.kidx(k));APP.setT(y);APP.map.jumpTo({center:[x,la],zoom:z})},[y,x,la,z,k]);await idle(900);await p.screenshot({path:(ROOT+'bld/')+`${o}${i++}.png`})}},{l});

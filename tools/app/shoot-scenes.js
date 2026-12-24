const ROOT=(process.env.WHM_WORK||'work')+'/';
const {go}=require('./shot.js');const O=(ROOT+'bld/');const [,,l,...ids]=process.argv;go(async(p,idle)=>{await p.evaluate(l=>APP.lang(l),l);for(const i of ids){await p.evaluate(i=>APP.openEv(i),i);await idle(2100);await p.screenshot({path:O+`b_${i}_${l}.png`})}});

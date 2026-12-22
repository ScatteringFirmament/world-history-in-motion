import fs from 'fs';import {createRequire} from 'module';const d3c=await import('./npm/node_modules/d3-contour/dist/d3-contour.mjs').catch(()=>null);
const g=JSON.parse(fs.readFileSync('dem/th.json'));const cs=d3c.contours().size([g.w,g.h]).smooth(true).thresholds(d3c?Array.from({length:23},(_,i)=>(i+1)*100):[])(g.v);
const kx=1600/g.w,ky=1080/g.h;fs.writeFileSync('v2/contour.js','window.CONT='+JSON.stringify(cs.map(c=>[c.value,c.coordinates.flat().map(r=>r.length<8?'':'M'+r.map(p=>`${(p[0]*kx).toFixed(1)} ${(p[1]*ky).toFixed(1)}`).join('L')).join('')])));console.log(cs.length)

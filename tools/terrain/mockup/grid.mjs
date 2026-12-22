import fs from 'fs';import {createRequire} from 'module';import * as d3 from './npm/node_modules/d3-geo/dist/d3-geo.mjs';
const PROJ=createRequire(import.meta.url)('./v2/proj.js')(d3);
for(const k of ['kursk','thermopylae','midway']){const g=[];for(let y=0;y<=1080;y+=8){const r=[];for(let x=0;x<=1600;x+=8){const c=PROJ[k].invert([x,y]);r.push([+c[0].toFixed(5),+c[1].toFixed(5)])}g.push(r)}fs.writeFileSync(`dem/${k}.json`,JSON.stringify(g));console.log(k,g[0][0],g[0][200],g[135][0])}

import fs from 'fs';import {createRequire} from 'module';import * as d3 from 'd3-geo';
const p=createRequire(import.meta.url)('../../mockup/proj.js')(d3).constantinople;
const G=[];for(let y=0;y<=1080;y+=20){const a=[];for(let x=0;x<=1600;x+=20)a.push(p.invert([x,y]));G.push(a)}fs.writeFileSync(new URL('./grid.json',import.meta.url),JSON.stringify(G));console.log(p.invert([0,0]),p.invert([1600,1080]));

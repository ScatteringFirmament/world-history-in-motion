// 第四版旗帜：苏联旗取自 Freeciv（GPLv2+）的标准图形；旭日旗按 1889 年军艦旗制式；波斯王旗重绘
{
const ray=()=>{const cx=30-40/6,cy=20,R=80,s=Math.PI/180;let d='';for(let i=0;i<16;i++){const a=(i*22.5-5.625)*s,b=(i*22.5+5.625)*s;d+=`M${cx} ${cy}L${(cx+R*Math.cos(a)).toFixed(3)} ${(cy+R*Math.sin(a)).toFixed(3)} ${(cx+R*Math.cos(b)).toFixed(3)} ${(cy+R*Math.sin(b)).toFixed(3)}z`}return `<path fill="#fff" d="M0 0h60v40H0z"/><path fill="#bc002d" d="${d}"/><circle cx="${cx}" cy="${cy}" r="10" fill="#bc002d"/>`};
F.ijn=ray();
F.su=`<svg x="0" y="0" width="60" height="40" viewBox="0 0 744.09 496.063" preserveAspectRatio="none"><rect style="fill:#cc0000;fill-opacity:1;fill-rule:evenodd;stroke-width:1pt" width="744.09003" height="496.06299" x="0" y="0" /> <g transform="translate(0,7.5999997e-5)"> <path d="m 171.21881,47.372544 -8.71448,22.578013 -26.68878,0.433749 20.15261,16.064908 -6.53617,23.879746 22.33155,-13.459464 23.41978,13.025224 -7.08029,-23.880237 19.06316,-15.196428 -26.68817,-0.43424 z" style="fill:none;fill-rule:evenodd;stroke:#ffd700;stroke-width:6.39583;stroke-opacity:1" /> <g transform="matrix(0.9854185,0,0,0.9442732,14.02646,22.421158)" > <path transform="matrix(0.757037,0,0,0.770366,-45.00377,-93.99085)" d="m 285.563,244.585 c 130.452,120.548 10.201,210.77 -38.687,163.246 -5.201,-5.57 -11.068,-10.742 -17.625,-17.792 l -10.613,5.52 -7.969,-1.356 -0.794,8.705 -5.552,5.003 -4.229,3.66 c -14.971,7.391 -16.964,6.611 -25.16,17.841 -7.151,10.259 3.119,20.401 15.222,12.752 11.637,-7.354 8.573,-4.728 17.869,-19.799 l 8.234,-9.787 7.704,-1.326 c 87.233,109.67 242.728,-61.961 61.6,-166.667 z" style="fill:#ffd700;fill-opacity:1;fill-rule:evenodd;stroke-width:1pt" /> <path transform="matrix(0.755308,-0.05112918,0.05202941,0.768607,-63.48462,-77.14349)" d="M 342.261,443.325 362.24,426.938 272.236,317.2 l 26.789,-26.11 -36.398,-5.016 -53.011,42.82 22.573,20.805 25.158,-20.33 z" style="fill:#ffd700;fill-opacity:1;fill-rule:evenodd;stroke-width:1pt" /> </g> </g> </svg>`;
// 阿契美尼德王旗：展翼金鹰。羽毛用等宽弧线逐根排，左右严格镜像
const wing=(()=>{let s='';const f=(x,y,a,l,w)=>`<path transform="translate(${x.toFixed(2)} ${y.toFixed(2)}) rotate(${a.toFixed(1)})" d="M0 ${-w/2}C${l*.4} ${-w*.62} ${l*.8} ${-w*.58} ${l} 0C${l*.8} ${w*.58} ${l*.4} ${w*.62} 0 ${w/2}z"/>`;
 for(let i=0;i<9;i++){const t=i/8;s+=f(33.2+t*9.6,17.4-t*7.2+Math.sin(t*3)*.6,66-t*74,9.4+t*3.4,2.05)}      // 飞羽
 let c='';for(let i=0;i<7;i++){const t=i/6;c+=f(32.8+t*8.2,16.2-t*6.6+Math.sin(t*3)*.5,72-t*76,4.6+t*1.1,1.7)} // 覆羽
 return [s,c]})();
const half=`<g fill="#e9b93c" stroke="#7d1220" stroke-width=".38" stroke-linejoin="round">${wing[0]}${wing[1]}<path d="M31 13.200C34 12.400 38 10.600 41.600 7.200 43 6.200 44.400 7 43.600 8.400 41 12.400 36.500 16 32 18z"/></g>`;
const M='matrix(-1 0 0 1 60 0)';
F.pe=`<path fill="#7d1220" d="M0 0h60v40H0z"/><path fill="none" stroke="#e9b93c" stroke-width="1.100" d="M1.800 1.800h56.400v36.400H1.800z"/>${half}<g transform="${M}">${half}</g>
<g fill="#e9b93c" stroke="#7d1220" stroke-width=".38" stroke-linejoin="round">
${[-32,-16,0,16,32].map(a=>`<path transform="translate(30 25.500) rotate(${a})" d="M-1.250 0C-1.900 4-2 7.500 0 9 2 7.500 1.900 4 1.250 0z"/>`).join('')}
<path d="M27.600 26 24.600 30.600 22.600 31 24.200 31.800 23.600 33.200 25.200 32.400 26.200 33.400 26.400 31.600 29 28.200z"/><path transform="${M}" d="M27.600 26 24.600 30.600 22.600 31 24.200 31.800 23.600 33.200 25.200 32.400 26.200 33.400 26.400 31.600 29 28.200z"/>
<path d="M30 11.400C33.200 12 34.400 15.500 34.200 19 34 23 32.600 26.400 30 27.600 27.400 26.400 26 23 25.800 19 25.600 15.500 26.800 12 30 11.400z"/>
<path d="M28.200 13.200C27.700 10.800 28.300 9 27.900 7.900 26.900 7.700 25.900 8.100 25.200 9 25 7.300 26 5.700 27.800 5.300 30 4.800 32.100 6 32.300 8.200 32.500 10 31.800 11.300 32 13.200z"/></g><circle cx="28" cy="6.900" r=".48" fill="#7d1220"/>
<g fill="none" stroke="#7d1220" stroke-width=".42">${[0,1,2].map(r=>Array.from({length:3-(r==2?1:0)},(_,i)=>{const x=30+(i-(r==2?.5:1))*2.300,y=16.500+r*2.700;return `<path d="M${x-1.100} ${y}a1.100 1.300 0 0 0 2.200 0"/>`}).join('')).join('')}</g>`;
// 奥斯曼军旗（1453，复原）：红底金新月，无星；东罗马帕列奥略王朝旗：红底金十字，四角火镰
F.ott=`<path fill="#9d1f2b" d="M0 0h60v40H0z"/><path fill="#e8c04a" d="M35.500 9.200A12.200 12.200 0 1 0 35.500 30.800 14 14 0 0 1 35.500 9.200z"/>`;
{const fs=(x,y,m)=>`<g transform="translate(${x} ${y}) scale(${m} 1)" fill="none" stroke="#e8c04a" stroke-width="1.900"><path d="M-3.300-5.600v11.200M-3.300-5.600h2.600a2.700 2.700 0 0 1 0 5.500h-2.600M-.7-.100h.6a2.850 2.850 0 0 1 0 5.700h-3.200"/></g>`;
F.rom=`<path fill="#a3182a" d="M0 0h60v40H0z"/><path stroke="#e8c04a" stroke-width="5" d="M30 0v40M0 20h60"/>${fs(14,9,-1)}${fs(46,9,1)}${fs(14,31,-1)}${fs(46,31,1)}`;}
}

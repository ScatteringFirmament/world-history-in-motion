// 载入：先查浏览器能不能画地图，再同时下载开头要用的文件，断流自动重试，然后按次序运行脚本。由 dist.py 写进 index.html
(()=>{const D=document,$=i=>D.getElementById(i),me=D.currentScript,JS=me.dataset.js.split(' '),SIZE=__SIZE__;
let K=null;try{K=localStorage.getItem('whm-lang2')}catch(e){}const L=K||'en';
const M={en:['Your browser can’t draw the map because hardware acceleration is off. Search for “hardware acceleration” in the browser settings, turn it on and restart the browser, or use another browser.','The connection keeps breaking. Still trying…','The map couldn’t start. Please update your browser, or use a recent version of Chrome, Edge, Firefox or Safari.'],
de:['Der Browser kann die Karte nicht zeichnen, weil die Hardwarebeschleunigung aus ist. Suchen Sie in den Browser-Einstellungen nach „Hardwarebeschleunigung“, schalten Sie sie ein und starten Sie den Browser neu, oder nehmen Sie einen anderen Browser.','Die Verbindung bricht immer wieder ab. Es wird weiter versucht …','Die Karte konnte nicht starten. Bitte aktualisieren Sie den Browser oder verwenden Sie eine neuere Version von Chrome, Edge, Firefox oder Safari.'],
fr:['Le navigateur ne peut pas dessiner la carte, car l’accélération matérielle est désactivée. Cherchez « accélération matérielle » dans ses réglages, activez-la et redémarrez-le, ou utilisez un autre navigateur.','La connexion est instable. Nouvel essai en cours…','La carte n’a pas pu démarrer. Mettez à jour votre navigateur, ou utilisez une version récente de Chrome, Edge, Firefox ou Safari.'],
zh:['这个浏览器没有开“硬件加速”，地图画不出来。请在浏览器设置里搜索“硬件加速”，打开以后重启浏览器，或者换一个浏览器。','网络不太稳定，正在重试……','地图没能启动。请更新浏览器，或者换用新版的 Chrome、Edge、Firefox、Safari。'],
ja:['ハードウェアアクセラレーションがオフのため、地図を描けません。ブラウザーの設定で「ハードウェア アクセラレーション」を検索してオンにし、ブラウザーを再起動するか、別のブラウザーをお使いください。','接続が不安定です。もう一度試しています…','地図を起動できませんでした。ブラウザーを更新するか、新しい版の Chrome、Edge、Firefox、Safari をお使いください。'],
ko:['하드웨어 가속이 꺼져 있어서 지도를 그릴 수 없습니다. 브라우저 설정에서 ‘하드웨어 가속’을 찾아 켜고 브라우저를 다시 시작하거나, 다른 브라우저를 사용하세요.','연결이 불안정합니다. 다시 시도하고 있습니다…','지도를 시작하지 못했습니다. 브라우저를 업데이트하거나 최신 버전의 Chrome, Edge, Firefox, Safari를 사용하세요.'],
es:['El navegador no puede dibujar el mapa porque la aceleración por hardware está desactivada. Busca «aceleración por hardware» en sus ajustes, actívala y reinicia el navegador, o usa otro.','La conexión se corta una y otra vez. Seguimos intentándolo…','El mapa no ha podido arrancar. Actualiza el navegador o usa una versión reciente de Chrome, Edge, Firefox o Safari.'],
pt:['O navegador não consegue desenhar o mapa porque a aceleração por hardware está desligada. Procure «aceleração por hardware» nas definições, ligue-a e reinicie o navegador, ou use outro.','A ligação está sempre a cair. Continuamos a tentar…','O mapa não conseguiu arrancar. Atualize o navegador ou use uma versão recente do Chrome, Edge, Firefox ou Safari.']},m=M[K||(navigator.language||'').slice(0,2)]||M.en;   // 没选过语言的人，提示按浏览器的语言
const H=D.documentElement;H.lang=L;if(!/^(zh|ja|ko)$/.test(L))H.classList.add('lat');
const p=D.createElement('p');p.id='ldm';$('ld').appendChild(p);let ok=0,dead=0;const say=(t,stop)=>{if(ok||dead)return;p.textContent=t;if(stop){dead=1;$('ldb').parentNode.style.display='none'}};
let gl;try{const c=D.createElement('canvas');gl=c.getContext('webgl2')||c.getContext('webgl')}catch(e){}if(!gl){say(m[0],1);return}{const x=gl.getExtension('WEBGL_lose_context');x&&x.loseContext()}
if(!window.AbortController||!window.ReadableStream){say(m[2],1);return}
__GRAB__
const need=JS.concat(['data/borders.json','data/polities.json','data/images.bin','ter/w.bin'],M[L]&&L!=='en'&&L!=='zh'?['data/i18n/'+L+'.js']:[]),got={},tot=need.reduce((a,u)=>a+(SIZE[u]||0),0),t0=Date.now();let tm=0,pc=0;
const prog=(u,g)=>{if(!SIZE[u])return;got[u]=Math.min(g,SIZE[u]);let s=0;for(const k in got)s+=got[k];const v=s/tot;if(v>pc){pc=v;$('ldb')&&($('ldb').style.width=4+v*86+'%')}if(Date.now()-t0>4000&&!dead&&!ok&&Date.now()>tm)p.textContent=Math.floor(pc*100)+'%'};
const slow=()=>{tm=Date.now()+6000;say(m[1])},pre={};for(const u of need)pre[u]=grab(u,prog,1e9,slow);
// 之后程序里所有读文件的地方都走同一套下载
window.fetch=(u,o)=>{if(typeof u!=='string'||o||/^[a-z]+:/i.test(u))return real_(u,o);const q=pre[u]||grab(u,null,6);delete pre[u];return q.then(r=>new Response(r.blob,{status:r.status}))};
const run=(c,n)=>{const s=D.createElement('script');s.textContent=c+'\n//# sourceURL='+n;D.head.appendChild(s);s.remove()};
window.BOOT={js:u=>window.fetch(u).then(r=>{if(!r.ok)throw new Error(u);return r.text()}).then(c=>run(c,u)),done:()=>{ok=1;p.remove()}};
Promise.all(JS.map(u=>pre[u].then(r=>r.blob.text()))).then(a=>{a.forEach((c,i)=>run(c,JS[i]));if(!window.APP)return say(m[2],1);let n=0;const k=setInterval(()=>{if(ok)clearInterval(k);else if(!D.hidden&&++n>30&&pc>.999)say(m[2])},1000)}).catch(e=>{console.error(e);say(m[2],1)})})();

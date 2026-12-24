// 语言包与日期。译文在 data/i18n/<语言>.js（短语：英文原文 → 译文，数字用 # 占位）和 <语言>-story.js（正文）
(()=>{const D={
de:{m:'Januar Februar März April Mai Juni Juli August September Oktober November Dezember',s:'Jan. Febr. März April Mai Juni Juli Aug. Sept. Okt. Nov. Dez.',n:['.',','],
 bc:y=>y+' v. Chr.',ad:y=>y+' n. Chr.',c:'um ',E:'Anfang ',M:'Mitte ',L:'Ende ',d:d=>d+'.',dm:(d,m)=>d+' '+m,my:(m,y)=>m+' '+y,night:x=>'Nacht zum '+x,from:x=>'ab '+x,
 tod:{morning:'morgens',noon:'mittags',midday:'mittags',afternoon:'nachmittags',evening:'abends',night:'nachts',dawn:'bei Tagesanbruch','before dawn':'vor Tagesanbruch',dusk:'in der Dämmerung','late morning':'am späten Vormittag',daytime:'tagsüber',early:'früh'},h:(h,m)=>h+(m?'.'+m:'')+' Uhr',sea:{Spring:'Frühjahr',Summer:'Sommer',Autumn:'Herbst',Winter:'Winter'}},
fr:{m:'janvier février mars avril mai juin juillet août septembre octobre novembre décembre',s:'janv. févr. mars avril mai juin juill. août sept. oct. nov. déc.',n:['\u202f',','],
 bc:y=>y+' av. J.-C.',ad:y=>y+' apr. J.-C.',c:'vers ',E:'début ',M:'mi-',L:'fin ',d:d=>d==1?'1er':''+d,dm:(d,m)=>d+' '+m,my:(m,y)=>m+' '+y,night:x=>'nuit du '+x,from:x=>'à partir du '+x,
 tod:{morning:'au matin',noon:'à midi',midday:'à midi',afternoon:'l’après-midi',evening:'au soir',night:'la nuit',dawn:'à l’aube','before dawn':'avant l’aube',dusk:'au crépuscule','late morning':'en fin de matinée',daytime:'de jour',early:'de bonne heure'},h:(h,m)=>h+' h'+(m?' '+m:''),sea:{Spring:'printemps',Summer:'été',Autumn:'automne',Winter:'hiver'}},
es:{m:'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre',s:'ene. feb. mar. abr. mayo jun. jul. ago. sept. oct. nov. dic.',n:['.',','],
 bc:y=>y+' a. C.',ad:y=>y+' d. C.',c:'hacia ',E:'principios de ',M:'mediados de ',L:'finales de ',d:d=>''+d,dm:(d,m)=>d+' de '+m,my:(m,y)=>m+' de '+y,sh:1,night:x=>'noche del '+x,from:x=>'desde el '+x,
 tod:{morning:'por la mañana',noon:'a mediodía',midday:'a mediodía',afternoon:'por la tarde',evening:'al anochecer',night:'de noche',dawn:'al amanecer','before dawn':'antes del amanecer',dusk:'al anochecer','late morning':'a última hora de la mañana',daytime:'de día',early:'temprano'},h:(h,m)=>h+(m?':'+m:'')+' h',sea:{Spring:'primavera',Summer:'verano',Autumn:'otoño',Winter:'invierno'}},
pt:{m:'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro',s:'jan. fev. mar. abr. maio jun. jul. ago. set. out. nov. dez.',n:['.',','],
 bc:y=>y+' a.C.',ad:y=>y+' d.C.',c:'c. ',E:'início de ',M:'meados de ',L:'fim de ',d:d=>d==1?'1.º':''+d,dm:(d,m)=>d+' de '+m,my:(m,y)=>m+' de '+y,sh:1,night:x=>'noite de '+x,from:x=>'desde '+x,
 tod:{morning:'de manhã',noon:'ao meio-dia',midday:'ao meio-dia',afternoon:'à tarde',evening:'ao fim da tarde',night:'à noite',dawn:'ao amanhecer','before dawn':'antes do amanhecer',dusk:'ao anoitecer','late morning':'ao fim da manhã',daytime:'de dia',early:'cedo'},h:(h,m)=>h+'h'+(m||''),sea:{Spring:'primavera',Summer:'verão',Autumn:'outono',Winter:'inverno'}},
ja:{cjk:1,Y:'年',Mo:'月',Dy:'日',n:[',','.'],bc:'紀元前',ad:'西暦',c:y=>y+'頃',E:'初め',M:'中旬',L:'末',r:'～',night:x=>x+'の夜',from:x=>x+'から',
 tod:{morning:'朝',noon:'正午',midday:'正午',afternoon:'午後',evening:'夕方',night:'夜',dawn:'夜明け','before dawn':'夜明け前',dusk:'日暮れ','late morning':'昼前',daytime:'昼間',early:'早朝'},h:(h,m)=>h+'時'+(m?(m==='30'?'半':m+'分'):''),sea:{Spring:'春',Summer:'夏',Autumn:'秋',Winter:'冬'}},
ko:{cjk:1,Y:'년',Mo:'월',Dy:'일',sp:' ',n:[',','.'],bc:'기원전 ',ad:'서기 ',c:y=>y+'경',E:' 초',M:' 중순',L:' 말',r:'~',night:x=>x+' 밤',from:x=>x+'부터',
 tod:{morning:'아침',noon:'정오',midday:'정오',afternoon:'오후',evening:'저녁',night:'밤',dawn:'새벽','before dawn':'동트기 전',dusk:'해 질 녘','late morning':'늦은 아침',daytime:'낮',early:'이른 아침'},h:(h,m)=>h+'시'+(m?(m==='30'?' 반':' '+m+'분'):''),sea:{Spring:'봄',Summer:'여름',Autumn:'가을',Winter:'겨울'}}};
const FM='January February March April May June July August September October November December'.split(' '),MR=FM.map(m=>m+'|'+(m==='September'?'Sept|Sep':m.slice(0,3))).join('|'),mi=s=>FM.findIndex(m=>m.startsWith(s.slice(0,3)));
const TOD='morning|noon|midday|afternoon|evening|night|dawn|before dawn|dusk|late morning|daytime|early';
const R1=new RegExp(`^(Early |Late |Mid-|early |late |mid-)?(?:(\\d+)(?:[–-](\\d+))? )?(${MR})(?:[–-](\\d+ )?(${MR}))?(?: (AD )?(\\d+)( BC)?)?$`),RY=/^(c\. |About |about )?(Early |Late |Mid-|early |late )?(Spring |Summer |Autumn |Winter |spring |summer |autumn |winter )?(AD )?(\d+)(?:–(\d+))?( BC)?$/;
const P={};// 解析出一个端点
function one(s){let m=s.match(R1);if(m){const [,q,d,d2,a,d3,b,ad,y,bc]=m;return {q:q&&q.trim()[0].toUpperCase(),d,d2,m:mi(a),full:a.length>4||a==='May'||a==='June'||a==='July',d3:d3&&d3.trim(),m2:b?mi(b):-1,ad:!!ad,y,bc:!!bc}}m=s.match(RY);if(m){const [,c,q,se,ad,y,y2,bc]=m;return {c:!!c,q:q&&q.trim()[0].toUpperCase(),se:se&&se.trim()[0].toUpperCase()+se.trim().slice(1),ad:!!ad,y,y2,bc:!!bc}}return null}
function west(l,o,sh){const mo=i=>(o.full||!sh?l.m:l.s).split(' ')[i];const Y=y=>o.bc?l.bc(y):o.ad?l.ad(y):''+y;if(o.m===undefined){const y=Y(o.y+(o.y2?'–'+o.y2:''));return (o.c?l.c:'')+(o.q?l[o.q]:'')+(o.se?l.sea[o.se]+(l.sh?' de ':' '):'')+y}
 let r=o.d?(o.d2?l.dm(l.d(o.d)+'–'+l.d(o.d2),mo(o.m)):l.dm(l.d(o.d),mo(o.m))):(o.q?l[o.q]:'')+mo(o.m);if(o.m2>=0)r+=o.d3?' – '+l.dm(l.d(o.d3),mo(o.m2)):'–'+mo(o.m2);return o.y?l.my(r,Y(o.y)):r}
function east(l,o,noY){const sp=l.sp||'',Y=y=>(o.bc?l.bc:o.ad?l.ad:'')+y+l.Y;if(o.m===undefined){let r=o.y2?(o.bc?l.bc:o.ad?l.ad:'')+o.y+l.r+o.y2+l.Y:Y(o.y);if(o.se)r+=sp+l.sea[o.se];if(o.q)r+=l[o.q];return o.c?l.c(r):r}
 const M=i=>(i+1)+l.Mo;let r=o.y&&!noY?Y(o.y)+sp:'';r+=M(o.m);if(o.q)r+=l[o.q];if(o.d)r+=sp+o.d+(o.d2?(l.sp?'':l.Dy)+l.r+o.d2:'')+l.Dy;if(o.m2>=0)r+=l.r+M(o.m2)+(o.d3?sp+o.d3+l.Dy:'');return r}
function date(L,s){const l=D[L];if(!l||!s)return s;const X=window.I18N?.[L]?.s;if(X?.[s]!==undefined)return X[s];let m;
 if(m=s.match(/^Night of (.+)$/)){const o=one(m[1]);return o?l.night(l.cjk?east(l,o):west(l,o,1)):s}if(m=s.match(/^[Ff]rom (.+)$/)){const o=one(m[1]);return o?l.from(l.cjk?east(l,o):west(l,o,1)):s}
 if(m=s.match(/^(\d+)[.:](\d+)\s*(am|pm|a\.m\.|p\.m\.)$/)||(m=s.match(/^(\d+)()\s*(am|pm|a\.m\.|p\.m\.)$/)))return l.h(+m[1]+(m[3][0]==='p'&&+m[1]<12?12:0),m[2]);
 if(m=s.match(/^(.+?), (.+)$/)){const o=one(m[1]);if(o){const a=l.cjk?east(l,o):west(l,o,1),t=l.tod[m[2]]||date(L,m[2]);return a+(l.cjk?(l.sp||' '):', ')+t}}
 if(m=s.match(/^(.+?) – (.+)$/)){const a=one(m[1]),b=one(m[2]);if(a&&b){if(b.bc&&a.y&&!a.bc&&!a.ad)a.bc=true;if(l.cjk){if(!a.y&&b.y){a.y=b.y;a.bc=b.bc;a.ad=b.ad;return east(l,a)+l.r+east(l,b,true)}return east(l,a)+l.r+east(l,b)}return west(l,a,1)+' – '+west(l,b,1)}}
 const o=one(s);return o?(l.cjk?east(l,o):west(l,o,!/\b[A-Z][a-z]{4,}\b/.test(s))):s}
const NR=/\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?/g;
const num=(L,s)=>{const n=D[L]?.n;return n&&n[0]!==','?s.replace(/[,.]/g,c=>c===','?n[0]:n[1]):s};
function text(L,s){const X=window.I18N?.[L]?.s;if(!X)return s;if(X[s]!==undefined)return X[s];const v=[],t=s.replace(NR,q=>(v.push(q),'#')),r=X[t];if(r!==undefined){let i=0;return r.replace(/#(\d)?/g,(_,k)=>num(L,v[k?+k-1:i++]??''))}const d=date(L,s);return d}
const got={};function load(L,part){const k=L+(part||'');if(L==='zh'||L==='en')return Promise.resolve();return got[k]??=new Promise((r,j)=>{const e=document.createElement('script');e.src=`data/i18n/${L}${part?'-'+part:''}.js`;e.onload=()=>r();e.onerror=()=>{delete got[k];r()};document.head.appendChild(e)})}
window.LANG={date,text,load,cjk:L=>L==='zh'||L==='ja'||L==='ko',D}})();

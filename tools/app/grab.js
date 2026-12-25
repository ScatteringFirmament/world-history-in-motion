// 下载一个文件：断流就换一条连接重来，不会无声地一直等。prog(地址, 已收字节)；tries 次以后放弃
let LAST_=0;const real_=window.fetch.bind(window),wait_=t=>new Promise(r=>setTimeout(r,t));
const grab=async(u,prog,tries,slow)=>{let kept=[],g=0;for(let n=0;;n++){const c=new AbortController(),t0=Date.now();let mine=t0;const k=setInterval(()=>{const q=Date.now();if(q-Math.max(LAST_,mine)>12000||q-mine>45000){c.abort();slow&&slow()}},1000);
 try{const h=g&&/\.bin$/.test(u)?{Range:'bytes='+g+'-'}:{},r=await real_(u,{signal:c.signal,headers:h,credentials:n%2?'omit':'same-origin',cache:n?'no-store':'default'});if(r.status>=400&&r.status<500&&r.status!==408&&r.status!==429&&r.status!==416){clearInterval(k);return {status:r.status,blob:await r.blob()}}if(!r.ok)throw new Error(r.status);if(r.status!==206){kept=[];g=0}
  const rd=r.body.getReader();for(;;){const {done,value}=await rd.read();if(done)break;LAST_=mine=Date.now();kept.push(value);g+=value.length;prog&&prog(u,g)}clearInterval(k);return {status:200,blob:new Blob(kept)}}
 catch(e){clearInterval(k);if(!/\.bin$/.test(u)){kept=[];g=0}if(n+1>=tries)throw e;if(n>0&&slow)slow();await wait_(Math.min(8000,400*2**n))}}};

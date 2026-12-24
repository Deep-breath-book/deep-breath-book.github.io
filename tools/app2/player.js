/* صدای کتاب: فایل‌های آمادهٔ هر تکه از Release گیت‌هاب. یک عنصر صدا برای کل کتاب، تا با صفحهٔ خاموش هم پشت سر هم پخش شود */
const AUB='https://github.com/Deep-breath-book/deep-breath-book.github.io/releases/download/';
const au=document.getElementById('au'),plB=document.getElementById('pl'),plT=document.getElementById('plT'),plP=document.getElementById('plP'),plS=document.getElementById('plS'),plC=document.getElementById('plC');
const sayB=document.getElementById('say');/* سافاری فایل Release را (octet-stream) پخش نمی‌کند؛ کپی با نوع audio/mpeg در refs/audio/fa-vXX است (audio-serve.yml) */
const APL=/iP(hone|ad|od)/.test(navigator.userAgent)||/^((?!chrome|chromium|android|crios|fxios).)*safari/i.test(navigator.userAgent),auU=(two,vv,f)=>two!==APL?'https://raw.githubusercontent.com/Deep-breath-book/deep-breath-book.github.io/refs/audio/fa-'+vv+'/'+f:AUB+'audio-'+vv+'/'+f;
let AP=null,seekTo=null,auTry=0;
const ICO={play:'<svg viewBox="0 0 24 24" width="26" height="26" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>',pause:'<svg viewBox="0 0 24 24" width="26" height="26" fill="currentColor" aria-hidden="true"><path d="M7 5h4v14H7zM13 5h4v14h-4z"/></svg>'};
const plain=s=>s.replace(/\*\*/g,'').replace(/\*(.+?)\*/g,'$1');
function offs(C){if(C._o)return C._o;let s=0;C._o=C.b.map(b=>{const x=s;s+=plain(b[1]).length;return x});C._o.push(s);return C._o}
function crange(C,k){const o=offs(C);return[o[C.a[k]],k+1<C.a.length?o[C.a[k+1]]:o[o.length-1]]}
const sameCh=()=>AP&&VOL&&!readV.hidden&&AP.v===curV&&AP.c===ch;
const auName=(v,key,k)=>{const vv=v>9?'s0'+(v-9):'v'+String(v+1).padStart(2,'0');return[vv,vv+'-'+key+'-p'+String(k+1).padStart(2,'0')+'-farid.mp3']};
function auLoad(v,c,k,frac,t){getVol(v+1).then(vol=>{const C=vol[c];if(!C||!C.a||k>=C.a.length)return;AP={v,c,k,pg:null,C,n:vol.length};auTry=0;seekTo=t!=null?{t}:frac?{f:frac}:null;
    const [vv,f]=auName(v,C.k,k);au.src=auU(false,vv,f);au.defaultPlaybackRate=au.playbackRate=+ST.sp||1;const p=au.play();if(p)p.catch(()=>{});
    document.body.classList.toggle('nb',!!document.querySelector('body>iframe,iframe[title*=etlify]'));if(plB.hidden){plB.hidden=false;document.body.classList.add('pl');repag()}
    plT.textContent=V[v][0]+' · '+C.t;auMeta();auSave()})}
function auMeta(){if(!('mediaSession' in navigator)||!AP)return;const M=navigator.mediaSession;
  try{M.metadata=new MediaMetadata({title:AP.C.t,artist:'نفس عمیق',album:'جلد '+ORD[AP.v]+': '+V[AP.v][0],artwork:[{src:'/app/icon-512.png?v=2',sizes:'512x512',type:'image/png'}]});
    M.setActionHandler('play',()=>au.play());M.setActionHandler('pause',()=>au.pause());
    M.setActionHandler('seekbackward',()=>auJump(-10));M.setActionHandler('seekforward',()=>auJump(10))}catch(e){}}
function auJump(d){if(!AP||!isFinite(au.duration))return;const t=au.currentTime+d;if(t<0&&AP.k>0){auLoad(AP.v,AP.c,AP.k-1,.985);return}if(t>=au.duration){auNext();return}au.currentTime=Math.max(0,t)}
function auNext(){if(!AP)return;const follow=sameCh();if(AP.k+1<AP.C.a.length){auLoad(AP.v,AP.c,AP.k+1);return}
  if(AP.c+1<AP.n){const v=AP.v,c=AP.c+1;auLoad(v,c,0);if(follow)location.hash=HV(v)+'-r'+c;return}
  if(AP.v<9){const v=AP.v+1;auLoad(v,0,0);if(follow)location.hash=HV(v)+'-r0'}}
const auSave=()=>{if(AP)LS.set('nafas-aud',{v:AP.v,c:AP.c,k:AP.k,t:Math.floor(au.currentTime||0)})};
const mmss=s=>{s=Math.max(0,Math.floor(s||0));return fa(Math.floor(s/60))+':'+fa(String(s%60).padStart(2,'0'))};
/* صفحه همراه صدا ورق می‌خورد؛ اگر خواننده خودش جای دیگری رفته باشد، کاری به او نداریم */
function auFollow(){if(!sameCh()||!isFinite(au.duration)||!pages.length||!PO.length)return;const [a,b]=crange(AP.C,AP.k),e=a+(b-a)*au.currentTime/au.duration;let p=0;for(let i=0;i<PO.length;i++)if(PO[i]<=e+4)p=i;
  if(p===AP.pg)return;const with_=AP.pg==null||pi===AP.pg;AP.pg=p;if(with_&&pi!==p){pi=p;moved();document.getElementById('where').setAttribute('aria-live','off');drawPage('l')}}
let lastS=0;
au.addEventListener('loadedmetadata',()=>{if(seekTo){au.currentTime=seekTo.t!=null?Math.min(seekTo.t,au.duration-1):seekTo.f*au.duration;seekTo=null}});
au.addEventListener('timeupdate',()=>{if(isFinite(au.duration)){plS.value=au.currentTime/au.duration*1000;plC.textContent=mmss(au.currentTime)+' از '+mmss(au.duration)}auFollow();if(Math.abs(au.currentTime-lastS)>5){lastS=au.currentTime;auSave()}});
au.addEventListener('ended',auNext);
au.addEventListener('play',()=>{plP.innerHTML=ICO.pause;plP.setAttribute('aria-label','مکث');sayUI();if(mus)fade(mus,.18,.8);try{navigator.mediaSession.playbackState='playing'}catch(e){}});
au.addEventListener('pause',()=>{plP.innerHTML=ICO.play;plP.setAttribute('aria-label','پخش');sayUI();auSave();if(mus&&!au.ended)fade(mus,1,1);try{navigator.mediaSession.playbackState='paused'}catch(e){}});
au.addEventListener('waiting',()=>{plC.textContent='در حال آوردن صدا…'});
/* اگر مرورگر فایل را مستقیم نپذیرفت، یک بار از راه خود سایت بگیر */
au.addEventListener('error',()=>{if(!AP||!au.getAttribute('src'))return;if(auTry++){plC.textContent='صدا باز نشد. اینترنت را ببین و دوباره بزن.';return}
  const [vv,f]=auName(AP.v,AP.C.k,AP.k);plC.textContent='در حال آوردن صدا…';
  const keep=au.currentTime;if(!seekTo&&keep)seekTo={t:keep};au.src=auU(true,vv,f);auRate();au.play().catch(()=>{})});
function sayUI(){const on=sameCh()&&!au.paused;sayB.setAttribute('aria-pressed',on?'true':'false');sayB.textContent=on?'مکث صدا':'گوش کن'}
function auFromPage(){const C=VOL[ch],o=PO[pi]||0;let k=0;C.a.forEach((_,i)=>{if(crange(C,i)[0]<=o+1)k=i});const [a,b]=crange(C,k),f=(o-a)/(b-a);auLoad(curV,ch,k,f>.02?f:0)}
sayB.onclick=()=>{if(!VOL||NA(curV))return;if(sameCh()&&!au.paused){au.pause();return}if(sameCh()&&AP.pg===pi){au.play();return}auFromPage()};
plP.onclick=()=>{if(au.paused)au.play().catch(()=>{});else au.pause()};
document.getElementById('plB').onclick=()=>auJump(-10);document.getElementById('plF').onclick=()=>auJump(10);
document.getElementById('plX').onclick=()=>{au.pause();auSave();AP=null;au.removeAttribute('src');au.load();plB.hidden=true;document.body.classList.remove('pl');sayUI();repag();deskUp()};
plT.onclick=()=>{if(!AP)return;const h=HV(AP.v)+'-r'+AP.c;if(location.hash.slice(1)!==h)location.hash=h;AP.pg=null;auFollow()};
plS.addEventListener('input',()=>{if(isFinite(au.duration))au.currentTime=plS.value/1000*au.duration});
function auRate(){au.defaultPlaybackRate=au.playbackRate=+ST.sp||1}
addEventListener('pagehide',auSave);

const {chromium}=require('playwright');const fs=require('fs');
let s=7;const R=()=>(s=(s*16807)%2147483647)/2147483647;
const stars=(w,h)=>{let o='';for(let i=0;i<w*h/7000;i++){const r=R();o+=`<circle cx="${R()*w}" cy="${R()*h}" r="${.5+r*r*1.5}" fill="#fff" opacity="${.15+R()*.55}"/>`}return `<svg width="${w}" height="${h}">${o}</svg>`};
const css=`@font-face{font-family:Ar;src:url(node_modules/@fontsource-variable/archivo/files/archivo-latin-standard-normal.woff2);font-weight:100 900;font-stretch:62% 125%}
*{box-sizing:border-box;margin:0}body{background:#07070a;color:#f6f5f3;font-family:Ar;overflow:hidden;position:relative}
svg,.j,.t{position:absolute}svg{left:0;top:0}.k{font-weight:900;font-stretch:125%;letter-spacing:-.045em;line-height:.86}
.l{font-weight:800;font-stretch:112%;letter-spacing:-.02em;line-height:1.06}
.b{background:#ff4b2b;color:#fff;font-weight:800;font-stretch:108%;line-height:1.16;letter-spacing:-.01em;position:absolute;box-shadow:0 18px 50px rgba(0,0,0,.55)}`;
const P={
avatar:[600,600,`<div style="position:absolute;inset:0;background:#ff4b2b"></div><img class=j src=jup.png style="width:760px;left:-80px;top:235px"><div class="t k" style="left:42px;top:92px;font-size:120px" data-fit=520>KOMETA</div>`],
vertical:[720,1040,`<img class=j src=jup.png style="width:1120px;left:-150px;top:350px">
<div class="t k" style="left:44px;top:64px;font-size:142px" data-fit=632>KOMETA</div><div class="t l" style="left:48px;top:206px;font-size:50px">Tu idea,<br>convertida en reel.</div>
<div class=b style="right:44px;bottom:64px;width:500px;font-size:40px;padding:30px 34px;border-radius:38px 38px 10px 38px">Kometa, hazme un reel sobre…</div>`],
horizontal:[1280,720,`<img class=j src=jup.png style="width:940px;left:690px;top:-80px">
<div class="t k" style="left:72px;top:112px;font-size:170px" data-fit=600>KOMETA</div><div class="t l" style="left:78px;top:262px;font-size:56px">Tu idea,<br>convertida en reel.</div>
<div class=b style="left:76px;bottom:84px;font-size:38px;padding:28px 36px;border-radius:36px 36px 36px 10px">Kometa, hazme un reel sobre…</div>`],
banner:[1920,640,`<img class=j src=jup.png style="width:1140px;left:1060px;top:-170px">
<div class="t k" style="left:120px;top:120px;font-size:90px" >KOMETA</div><div class="t l" style="left:116px;top:236px;font-size:120px;font-weight:900;line-height:.98;letter-spacing:-.035em">Tu primer reel<br>empieza aquí.</div>`],
banner_sin_texto:[1920,640,`<img class=j src=jup.png style="width:1140px;left:1060px;top:-170px">`]};
(async()=>{const b=await chromium.launch();for(const [n,[w,h,x]] of Object.entries(P)){s=7;const f=`${n}.html`;fs.writeFileSync(f,`<meta charset=utf-8><style>${css}body{width:${w}px;height:${h}px}</style>${stars(w,h)}${x}`);
const p=await b.newPage({viewport:{width:w,height:h}});await p.goto('file://'+process.cwd()+'/'+f);await p.evaluate(async()=>{await document.fonts.ready;document.querySelectorAll('[data-fit]').forEach(e=>{const z=parseFloat(getComputedStyle(e).fontSize);e.style.fontSize=z*e.dataset.fit/e.getBoundingClientRect().width+'px'})});
await p.waitForTimeout(200);await p.screenshot({path:`kometa_${n}.png`})}await b.close()})()

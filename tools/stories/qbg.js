const {chromium}=require('playwright');const fs=require('fs');const N=__dirname+'/nasa/';
const P={earth:['as17-148-22727','left:-200px;top:1060px;width:1480px'],ocean:['as17-148-22727','left:-900px;top:1050px;width:2600px'],earthdot:['PIA17171','left:-200px;top:900px;width:1480px'],pluto:['PIA19952','left:-180px;top:1060px;width:1440px'],sun:['PIA03149','left:-260px;top:1040px;width:1600px'],jupiter:['PIA22946','left:-200px;top:1060px;width:1480px'],mars:['PIA00407','left:-200px;top:1060px;width:1480px'],venus:['PIA00271','left:-200px;top:1060px;width:1480px'],saturn:['PIA21046','left:-520px;top:1060px;width:2120px'],moon:['PIA00405','left:-160px;top:1060px;width:1400px'],moon2:['as11-44-6667','left:-200px;top:1040px;width:1480px'],galaxy:['PIA12348','left:-1400px;top:600px;height:1700px']};
const Q=JSON.parse(fs.readFileSync(__dirname+'/quizzes.json','utf8'));
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const [id,[q,ph,dark]] of Object.entries(Q)){const [img,pos]=P[ph];const src='data:image/jpeg;base64,'+fs.readFileSync(N+img+'.jpg').toString('base64');const fz=q.length>48?84:q.length>36?96:110;
await p.setContent(`<html><body style="margin:0;background:#000"><div style="position:relative;width:1080px;height:1920px;overflow:hidden;background:#000;font-family:'Inter Display',Inter,sans-serif;color:#fff">
<img src="${src}" style="position:absolute;${pos};filter:saturate(1.05) contrast(1.08);-webkit-mask-image:linear-gradient(180deg,transparent 0,#000 22%)">
${dark?'<div style="position:absolute;inset:0;background:linear-gradient(100deg,rgba(0,0,0,0) 30%,rgba(0,0,0,.96) 58%)"></div>':''}
<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.95) 0%,rgba(0,0,0,.7) 35%,rgba(0,0,0,.1) 62%,rgba(0,0,0,.3) 85%,rgba(0,0,0,.85) 100%)"></div>
<div style="position:absolute;inset:0;box-shadow:inset 0 0 260px rgba(0,0,0,.9)"></div>
<div style="position:absolute;left:96px;top:200px;right:96px">
 <div style="display:flex;align-items:center;gap:22px;font-family:'JetBrains Mono',monospace;font-size:30px;letter-spacing:8px;color:rgba(255,255,255,.75)"><span style="width:64px;height:2px;background:rgba(255,255,255,.75)"></span>PREGUNTA DEL DÍA</div>
 <div style="font-size:${fz}px;font-weight:700;line-height:1.02;letter-spacing:-2px;margin-top:40px">${q}</div>
</div>
<div style="position:absolute;left:96px;right:96px;bottom:150px;display:flex;justify-content:space-between;font-family:'JetBrains Mono',monospace;font-size:24px;letter-spacing:6px;color:rgba(255,255,255,.6)"><span>Y SI TE TOCARÁ</span><span>IMAGEN: NASA</span></div>
</div></body></html>`);await p.waitForTimeout(250);await p.screenshot({path:`qbg/quiz_${id}.png`});}
await b.close()})();

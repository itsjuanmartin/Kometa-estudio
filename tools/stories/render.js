const {chromium}=require('playwright');const {spawnSync}=require('child_process');const fs=require('fs');
const V=JSON.parse(fs.readFileSync(__dirname+'/variants.json','utf8'));const only=process.argv[2];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const [id,cfg] of Object.entries(V)){if(only&&id!==only)continue;const dir=__dirname+'/f_'+id;fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir);
 await p.goto('file://'+__dirname+'/story.html#'+encodeURIComponent(JSON.stringify(cfg)));await p.reload();await p.waitForFunction('window.READY');
 const fps=30,N=Math.round(cfg.dur*fps);
 for(let i=0;i<N;i++){await p.evaluate(t=>frame(t),i/fps);await p.screenshot({path:`${dir}/${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:90});}
 spawnSync('ffmpeg',['-v','error','-y','-framerate',String(fps),'-i',dir+'/%04d.jpg','-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-movflags','+faststart',__dirname+'/out/'+id+'.mp4']);fs.rmSync(dir,{recursive:true,force:true});console.log('ok',id);}
await b.close()})();

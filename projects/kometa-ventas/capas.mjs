// node capas.mjs loop|urano|torpedo|veinte prueba t1 t2 … · node capas.mjs loop|urano render (4 navegadores en paralelo, solo lo que falta)
import {createRequire} from 'module';import fs from 'fs';import path from 'path';const {chromium}=createRequire('/opt/node22/lib/node_modules/')('playwright');
const D=path.dirname(new URL(import.meta.url).pathname),[v,modo,...ts]=process.argv.slice(2),FPS=30,N=Math.round(({loop:15,urano:36.6,torpedo:48.3,veinte:43.8}[v])*FPS);
const b=await chromium.launch({args:['--allow-file-access-from-files']});
const abre=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+D+'/escena.html');await p.evaluate(()=>document.fonts.ready);await p.evaluate(async()=>{for(const f of ['800 40px B','700 40px B','700 40px C','600 40px C'])await document.fonts.load(f)});return p};
const hace=async(p,t,q)=>{await p.evaluate(([v,t])=>pinta(v,t),[v,t]);await p.screenshot({path:q,type:'jpeg',quality:96})};
if(modo=='prueba'){const p=await abre();for(const t of ts)await hace(p,+t,`${D}/build/t_${v}_${(+t).toFixed(2)}.jpg`)}
else{const dir=`${D}/build/${v}`;fs.mkdirSync(dir,{recursive:true});let n=0;await Promise.all([0,1,2,3].map(async()=>{const p=await abre();for(let i;(i=n++)<N;){const q=`${dir}/${String(i).padStart(4,'0')}.jpg`;if(!fs.existsSync(q))await hace(p,i/FPS,q)}}))}
await b.close();

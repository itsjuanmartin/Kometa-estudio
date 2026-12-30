const {chromium}=require('playwright'); const http=require('http'),fs=require('fs'),path=require('path');
const srv=http.createServer((q,s)=>{const f=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){s.statusCode=404;return s.end();}s.setHeader('Content-Type',f.endsWith('.wasm')?'application/wasm':f.endsWith('.js')?'text/javascript':f.endsWith('.html')?'text/html':'application/octet-stream');s.end(d);});}).listen(8766);
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:1080,height:1920}}); await p.goto('http://localhost:8766/escena.html'); await p.waitForFunction('window.ready',null,{timeout:120000});
const [a,z,out]=[+process.argv[2],+process.argv[3],process.argv[4]]; fs.mkdirSync(out,{recursive:true}); const meta={};
for(let n=a;n<=z;n++){const T=n/24; const m=await p.evaluate(t=>window.frame(t),T); meta[n]=m; await (await p.$('canvas')).screenshot({path:`${out}/${String(n).padStart(4,'0')}.png`,omitBackground:true});}
fs.writeFileSync(`${out}/meta_${a}.json`,JSON.stringify(meta)); await b.close(); srv.close();})();

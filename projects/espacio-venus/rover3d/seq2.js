const {chromium}=require('playwright'); const http=require('http'),fs=require('fs'),path=require('path');
const port=8770+(+process.argv[4]||0);
const srv=http.createServer((q,s)=>{const f=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){s.statusCode=404;return s.end();}s.setHeader('Content-Type',f.endsWith('.wasm')?'application/wasm':f.endsWith('.js')?'text/javascript':f.endsWith('.html')?'text/html':'application/octet-stream');s.end(d);});}).listen(port);
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:1080,height:1920}}); await p.goto(`http://localhost:${port}/escena2.html`); await p.waitForFunction('window.ready',null,{timeout:180000});
const J=JSON.parse(fs.readFileSync(process.argv[2])); const out=process.argv[3]; const parte=+process.argv[4]||0, nparts=+process.argv[5]||1; fs.mkdirSync(out,{recursive:true}); const meta={};
const ks=Object.keys(J).map(Number).sort((a,b)=>a-b).filter((k,i)=>i%nparts===parte);
for(const n of ks){ const f=`${out}/${String(n).padStart(4,'0')}.png`; const m=await p.evaluate(d=>window.frame(d),J[n]); meta[n]=m; await (await p.$('canvas')).screenshot({path:f,omitBackground:true}); }
fs.writeFileSync(`${out}/meta_${parte}.json`,JSON.stringify(meta)); await b.close(); srv.close();})();

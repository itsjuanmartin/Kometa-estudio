const {chromium}=require('playwright'); const http=require('http'),fs=require('fs'),path=require('path');
const srv=http.createServer((q,s)=>{const f=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){s.statusCode=404;return s.end();}s.setHeader('Content-Type',f.endsWith('.wasm')?'application/wasm':f.endsWith('.js')?'text/javascript':f.endsWith('.html')?'text/html':'application/octet-stream');s.end(d);});}).listen(8765);
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const jobs=JSON.parse(process.argv[2]);
for(const j of jobs){const p=await b.newPage({viewport:{width:j.w,height:j.h}}); await p.goto(`http://localhost:8765/index.html?w=${j.w}&h=${j.h}&fov=${j.fov||22}`); await p.waitForFunction('window.ready');
 const names=await p.evaluate(a=>window.go(...a),[j.file,j.yaw,j.el,j.sunaz,j.sunel,j.spin||0]); if(j.names) console.log(JSON.stringify(names));
 await (await p.$('canvas')).screenshot({path:j.out,omitBackground:true}); await p.close();}
await b.close(); srv.close();})();

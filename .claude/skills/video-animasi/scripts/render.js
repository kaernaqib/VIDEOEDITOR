// node render.js <folder job> stills 0,1.5,3 | frames <a> <b>
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),http=require('http');
const [,,J,mode,x,y]=process.argv,job=path.resolve(J);
const srv=http.createServer((q,r)=>{const p=q.url.split('?')[0]=='/'?'/index.html':q.url;for(const d of [job,__dirname]){const f=path.join(d,p);if(fs.existsSync(f)){r.setHeader('Content-Type',{'.html':'text/html','.js':'text/javascript','.png':'image/png'}[path.extname(f)]||'font/woff2');return r.end(fs.readFileSync(f))}}r.statusCode=404;r.end()});
srv.listen(0,async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e);process.exit(1)});
 await p.goto(`http://localhost:${srv.address().port}/`);await p.evaluate(()=>window.ready);
 const shot=async(t,f)=>{await p.evaluate(t=>{seek(t)},t);await p.screenshot({path:f,type:'jpeg',quality:94})};
 if(mode=='stills')for(const t of x.split(','))await shot(+t,`${job}/st_${(+t).toFixed(2).padStart(5,'0')}.jpg`);
 else{fs.mkdirSync(`${job}/fr`,{recursive:true});for(let i=+x;i<+y;i++)await shot(i/30,`${job}/fr/${String(i).padStart(5,'0')}.jpg`)}
 fs.writeFileSync(`${job}/sfx.json`,JSON.stringify(await p.evaluate(()=>SFX)));await b.close();srv.close()});

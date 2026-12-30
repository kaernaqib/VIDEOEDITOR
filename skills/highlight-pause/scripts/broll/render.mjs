// node render.mjs  (dijalankan oleh reel.py dari folder projek; baca broll/babak.json, tulis broll/<nama>.mp4)
import {spawn} from 'child_process';import fs from 'fs';import os from 'os';import path from 'path';import {fileURLToPath} from 'url';
const K=path.dirname(fileURLToPath(import.meta.url)),b=(p,m)=>`data:${m};base64,`+fs.readFileSync(p).toString('base64');
const {babak:J,gambar}=JSON.parse(fs.readFileSync('broll/babak.json','utf8'));
const CH=[process.env.CHROME,'C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe','/usr/bin/google-chrome','/usr/bin/chromium'].find(p=>p&&fs.existsSync(p));if(!CH)throw new Error('Chrome tiada; set env CHROME');
const prof=fs.mkdtempSync(path.join(os.tmpdir(),'broll-'));
const ch=spawn(CH,['--headless=new','--remote-debugging-port=0','--no-first-run','--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows','--user-data-dir='+prof,'about:blank'],{stdio:['ignore','ignore','pipe']});
const url=await new Promise(r=>{let s='';ch.stderr.on('data',d=>{s+=d;const m=s.match(/ws:\/\/\S+/);m&&r(m[0])})});
const port=new URL(url).port;
async function page(){const t=await(await fetch(`http://127.0.0.1:${port}/json/new?about:blank`,{method:'PUT'})).json(),w=new WebSocket(t.webSocketDebuggerUrl);await new Promise(r=>w.onopen=r);let id=0;const P={};w.onmessage=e=>{const m=JSON.parse(e.data);P[m.id]?.(m)};
 const ev=x=>new Promise((r,j)=>{P[++id]=m=>m.result?.exceptionDetails?j(new Error(JSON.stringify(m.result.exceptionDetails).slice(0,600))):r(m.result.result.value);w.send(JSON.stringify({id,method:'Runtime.evaluate',params:{expression:x,awaitPromise:true,returnByValue:true}}))});
 const css=`@font-face{font-family:Mont;font-weight:100 900;src:url(${b(path.join(K,'../../fonts/Montserrat-VF.ttf'),'font/ttf')})}`;
 await ev(`{const s=document.createElement('style');s.textContent=${JSON.stringify(css)};document.head.append(s)}`);await ev(fs.readFileSync(path.join(K,'scenes.js'),'utf8')+(fs.existsSync('broll/scenes.js')?'\n'+fs.readFileSync('broll/scenes.js','utf8'):'')+';0');
 const im={};for(const k in gambar)im[k]=b(gambar[k],/png$/i.test(gambar[k])?'image/png':'image/jpeg');await ev(`init(${JSON.stringify(im)})`);return ev}
try{await Promise.all(J.map(async s=>{const ev=await page(),N=s.frame,d=N/30;
 const t0=Date.now();
 const f=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-vf','scale=out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','14','-preset','fast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','broll/'+s.n+'.mp4'],{stdio:['pipe','inherit','inherit']});
 for(let i=0;i<N;i++){if(!f.stdin.write(Buffer.from(await ev(`frame('${s.babak}',${i/30},${d},${JSON.stringify(s.o||{})})`),'base64')))await new Promise(r=>f.stdin.once('drain',r))}
 f.stdin.end();await new Promise(r=>f.on('close',r));console.log(s.n,N)}))}
catch(e){console.error(e);process.exitCode=1}finally{ch.kill();ch.on('exit',()=>{try{fs.rmSync(prof,{recursive:true,force:true,maxRetries:5,retryDelay:200})}catch{}process.exit()})}

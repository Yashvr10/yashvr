// Draw the reel.   node render.mjs <reel folder> <what> [...]
//   info                      length, sound cues and layers (writes out/info.json, needed by mix.py)
//   stills 0.5,1.2,3          single pictures      -> out/still-00.500.jpg ...
//   sheet 0 6 [12]            12 pictures between second 0 and 6 on one sheet -> out/sheet.jpg
//   draft                     quick half-size video, 30 fps      -> out/frames-draft
//   final [2]                 every picture, 60 fps (2 = 4K size) -> out/frames
import http from 'http';import fs from 'fs';import path from 'path';import os from 'os';import {createRequire} from 'module';import {fileURLToPath} from 'url';
const [root0,what='info',a,b,c]=process.argv.slice(2);if(!root0){console.log('Give the reel folder first.');process.exit(1)}
const root=path.resolve(root0),out=path.join(root,'out');fs.mkdirSync(out,{recursive:true});
const here=path.dirname(fileURLToPath(import.meta.url));let pw;
for(const p of [root,process.cwd(),here,path.join(os.homedir(),'.cache/reel-maker'),...(process.env.NODE_PATH||'').split(path.delimiter).filter(Boolean)])try{pw=createRequire(p+'/')('playwright');break}catch{}
if(!pw){console.log('Playwright is missing. Run setup.sh first.');process.exit(1)}
const MIME={html:'text/html',js:'text/javascript',png:'image/png',jpg:'image/jpeg',ttf:'font/ttf',otf:'font/otf'};
// a tiny server that only this computer can reach, and only for files inside the reel folder
const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(new URL(q.url,'http://x').pathname));if(!f.startsWith(root+path.sep)||!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':MIME[f.split('.').pop()]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});
await new Promise(r=>srv.listen(0,'127.0.0.1',r));const port=srv.address().port;
const gpu=process.platform==='darwin'?['--use-angle=metal','--enable-gpu']:process.platform==='win32'?['--use-angle=d3d11','--enable-gpu']:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'];
const args=[...gpu,'--ignore-gpu-blocklist'];let br;
for(const o of [{},{channel:'chrome'},{channel:'msedge'},{executablePath:'/usr/bin/chromium'}])try{br=await pw.chromium.launch({args,...o});break}catch{}
if(!br){console.log('No browser found. Run setup.sh install, or install Google Chrome.');process.exit(1)}let failed=false;
const open=async dpr=>{const pg=await br.newPage();pg.on('pageerror',e=>{failed=true;console.log('ERROR',e.message||e)});pg.on('console',m=>{if(!/GPU stall|GL Driver/.test(m.text()))console.log(m.text())});
 await pg.goto(`http://127.0.0.1:${port}/index.html?dpr=${dpr}`);const ok=await pg.evaluate(async()=>{if(!window.ready)return 'reel.js did not reach start()';try{await window.ready;return ''}catch(e){return 'Could not load: '+(e.message||e)}});if(ok){console.log(ok);await br.close();srv.close();process.exit(1)}return pg};
const shot=async(pg,t,f,q=.95)=>fs.writeFileSync(f,Buffer.from((await pg.evaluate(([t,q])=>grab(t,q),[t,q])).slice(23),'base64'));
const time=t=>t.toFixed(3).padStart(6,'0');
if(what==='info'){const pg=await open(.25);const i=await pg.evaluate(()=>({END,W,H,CUES,LINES,scenes:scenes.map(s=>[s.t0,s.t1])}));fs.writeFileSync(path.join(out,'info.json'),JSON.stringify(i));console.log(`${i.END.toFixed(2)} seconds, ${i.scenes.length} scenes, ${i.CUES.length} sound cues`)}
else if(what==='stills'){const pg=await open(1);for(const t of a.split(','))await shot(pg,+t,path.join(out,`still-${time(+t)}.jpg`));console.log('Saved in out/')}
else if(what==='sheet'){const pg=await open(.5),A=+a,B=+b,n=+(c||12);const u=await pg.evaluate(async([A,B,n])=>{const col=W>H?4:6,s=W>H?480/W:300/W,w=Math.round(W*s),h=Math.round(H*s),k=document.createElement('canvas');k.width=col*(w+8);k.height=Math.ceil(n/col)*(h+30);const x=k.getContext('2d');x.fillStyle='#222';x.fillRect(0,0,9999,9999);x.font='18px sans-serif';for(let i=0;i<n;i++){const t=A+(B-A)*i/Math.max(1,n-1);seek(t);const X=i%col*(w+8)+4,Y=Math.floor(i/col)*(h+30)+24;x.drawImage(cv,X,Y,w,h);x.fillStyle='#fff';x.fillText(t.toFixed(2)+' s',X,Y-6)}return k.toDataURL('image/jpeg',.9)},[A,B,n]);fs.writeFileSync(path.join(out,'sheet.jpg'),Buffer.from(u.slice(23),'base64'));console.log('Look at out/sheet.jpg')}
else if(what==='draft'||what==='final'){const fps=what==='draft'?30:60,dpr=what==='draft'?.5:+(a||1),dir=path.join(out,what==='draft'?'frames-draft':'frames');fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});
 const n0=Math.min(4,Math.max(1,os.cpus().length-1)),pages=await Promise.all(Array.from({length:n0},()=>open(dpr))),N=Math.round(await pages[0].evaluate(()=>END)*fps);let next=0,done=0;const s=Date.now();
 await Promise.all(pages.map(async pg=>{while(next<N){const f=next++;await shot(pg,f/fps,path.join(dir,`f${String(f).padStart(5,'0')}.jpg`));if(++done%150===0)console.log(`${done} of ${N} pictures, about ${Math.ceil((Date.now()-s)/done*(N-done)/60000)} min left`)}}));
 fs.writeFileSync(path.join(dir,'fps.txt'),String(fps));console.log(`${N} pictures in ${((Date.now()-s)/60000).toFixed(1)} min`)}
else console.log('Unknown: '+what);
await br.close();srv.close();process.exit(failed?1:0);

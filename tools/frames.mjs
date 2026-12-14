import { chromium, webkit } from 'playwright';
import fs from 'node:fs';
import assert from 'node:assert/strict';
import vm from 'node:vm';
const read=path=>fs.readFileSync(path,'utf8');
const data=path=>JSON.parse(read('data/'+path+'.json'));
const {covered}=await import('../playback-coverage.js');
assert(!covered({duration:100,currentTime:99,played:{length:1,start:()=>0,end:()=>12}}));
assert(covered({duration:100,played:{length:2,start:i=>[0,50][i],end:i=>[40,90][i]}}));
const clips={...data('recorded-studies').lessons,...data('published-lesson-films').lessons};
const times=data('caption-times'),scenes=data('solution-scenes');
const sandbox={};
vm.runInNewContext(read('captions.js').split('  const attached=')[0]+'globalThis.test={byCount,parseVtt};})();',sandbox);
assert.equal(Object.keys(times).length,277);
assert.equal(Object.keys(scenes).length,42);
let count=0;
const all=[];
for(const [id,clip] of Object.entries(clips)){
 const meta=times[id];
 assert(clip.sha256.startsWith(meta.hash),id);
 const spoken=clip.transcript.join(' ').trim().replace(/\s+/g,' ');
 const cues=sandbox.test.byCount(spoken,meta.cues);
 assert.equal(cues.map(c=>c[2]).join(' '),spoken,id);
 assert(cues.every(([a,b],i)=>a>=0&&a<b&&(!i||a>=cues[i-1][1]-0.01)),id);
 assert(cues.at(-1)[1]<=1000*clip.seconds+750,id);
 all.push(...cues);
 count++;
}
for(const vtt of fs.readdirSync('media').filter(x=>/^(S00[1-6]-Intro|T\d\d\.[\dE]|AMCIntroduction|AMC2025Q17-voice-c)\.vtt$/.test(x))){
 const cues=sandbox.test.parseVtt(read('media/'+vtt));
 assert(cues.length>2&&cues.every(([a,b,line])=>a>=0&&b>a&&line),vtt);
 all.push(...cues);
 count++;
}
assert.equal(count,357);
for (const row of Object.values(scenes)) assert(row.timing.every(([seconds,n])=>seconds>0&&n>0&&Number.isInteger(n)));
console.log('Timing checks passed',count,'public films',all.length,'cues and 42 scene records');
import path from 'node:path';
import http from 'node:http';
const root=process.cwd();
// Match byte range behaviour of the production host for seek tests.
const mime={'.mjs':'application/javascript','.js':'application/javascript','.css':'text/css','.json':'application/json','.mp4':'video/mp4','.jpg':'image/jpeg','.html':'text/html','.svg':'image/svg+xml','.vtt':'text/vtt','.woff2':'font/woff2','.mp3':'audio/mpeg'};
const server=http.createServer((req,res)=>{
 const url=new URL(req.url,'http://localhost');const file=path.resolve(root,'.'+(url.pathname==='/'?'/index.html':url.pathname));
 if(!file.startsWith(root+path.sep)){res.writeHead(403);res.end();return}
 try{
  const size=fs.statSync(file).size;res.setHeader('Content-Type',mime[path.extname(file)]||'text/plain');res.setHeader('Accept-Ranges','bytes');
  const m=/bytes=(\d+)-(\d*)/.exec(req.headers.range||'');const start=m?Number(m[1]):0,end=m&&m[2]?Math.min(Number(m[2]),size-1):size-1;
  if(m){res.writeHead(206,{'Content-Range':`bytes ${start}-${end}/${size}`,'Content-Length':end-start+1})}else res.setHeader('Content-Length',size);
  fs.createReadStream(file,{start,end}).pipe(res);
 }catch{res.writeHead(404);res.end()}
});await new Promise(r=>server.listen(8765,'127.0.0.1',r));
const ROOT='http://127.0.0.1:8765/';

const browser=await chromium.launch();
const page=await browser.newPage({viewport:{width:940,height:795},serviceWorkers:'block'});
page.setDefaultTimeout(12000);
await page.route('**/*',r=>r.request().url().startsWith(ROOT)||r.request().resourceType()==='media'||r.request().resourceType()==='image'?r.continue():r.abort());
try{
 for (const p of ['watch-intro-s001.html','watch-t02-1.html','welcome.html','watch-amc-2025-q17.html', ...[8,11,55,66,92,102,139,159,300,370].map(n=>'watch-lesson-intro.html?slot='+n)]){
  try {
  await page.goto(ROOT+p,{waitUntil:'domcontentloaded'});
  if(p==='welcome.html')await page.locator('#watchWelcome').click();
  await page.locator('.s1-line').waitFor();
  await page.locator('video').evaluate(v=>{v.pause();v.currentTime=35.9});
  await page.waitForFunction(()=>{let v=document.querySelector('video');return !v.seeking&&v.readyState>=2});
  const shot=await page.locator('.s1-ready').screenshot({type:'jpeg',quality:60,timeout:6000});
  console.log('CAPTURE '+p+' '+shot.toString('base64')+' FIN');
  } catch (e){console.log('REPORT',p,e.message.slice(0,160),await page.evaluate(()=>{let v=document.querySelector('video');return [v?.currentSrc,v?.duration,v?.error?.message]}))}
 }
}finally{await browser.close();server.close()}

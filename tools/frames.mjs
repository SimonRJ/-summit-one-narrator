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
vm.runInNewContext(read('captions.js').split('  const attached=')[0]+'globalThis.test={byCount,parseVtt,readable};})();',sandbox);
assert.equal(Object.keys(times).length,277);
assert.equal(Object.keys(scenes).length,42);
let count=0;
const all=[];
for(const [id,clip] of Object.entries(clips)){
 const meta=times[id];
 assert(clip.sha256.startsWith(meta.hash),id);
 const spoken=clip.transcript.join(' ').trim().replace(/\s+/g,' ');
 const cues=sandbox.test.readable(sandbox.test.byCount(spoken,meta.cues),clip.seconds*1000);
 assert.equal(cues.map(c=>c[2]).join(' '),spoken,id);
 assert(cues.every(([a,b],i)=>a>=0&&a<b&&(!i||a>=cues[i-1][1]-0.01)),id);
 assert(cues.at(-1)[1]<=1000*clip.seconds+750,id);
 all.push(...cues);
 count++;
}
for(const vtt of fs.readdirSync('media').filter(x=>/^(S00[1-6]-Intro|T\d\d\.[\dE]|AMCIntroduction|AMC2025Q17-voice-c)\.vtt$/.test(x))){
 const raw=sandbox.test.parseVtt(read('media/'+vtt));
 const cues=sandbox.test.readable(raw,raw.at(-1)[1]);
 assert.equal(cues.map(c=>c[2]).join(' '),raw.map(c=>c[2]).join(' '));
 assert(cues.length>2&&cues.every(([a,b,line])=>a>=0&&b>a&&line),vtt);
 all.push(...cues);
 count++;
}
assert.equal(count,357);
assert(all.every(([a,b,line])=>b-a>=700 && line.length*1000/(b-a)<=32));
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
const page=await browser.newPage({viewport:{width:1366,height:768},serviceWorkers:'block'});
page.setDefaultTimeout(14000);
await page.route('**/*',r=>{
 const u=r.request().url();
 if(u.includes('supabase-client.js'))return r.fulfill({contentType:'application/javascript',body:read('tools/browser_fixture.js')});
 if(u.startsWith(ROOT)||u.startsWith('https://github.com/')||u.includes('githubusercontent.com/'))return r.continue();
 return r.abort();
});
const fixture={counter:0,exam_catalog:[],exam_questions_student:[],exam_sittings:[],progress_state:[{user_id:'fixture-learner',completed_sessions:0,rank:0,xp:0,state:{}}],session_records:[],problem_attempts:[],learning_repairs:[],investigation_reviews:[],content_problems_student:data('lesson-challenges').items.map(x=>({id:x.id,source_type:'original_authored',title:'An original learning challenge',prompt:'A test fixture asks you to recognise a useful structure.'}))};
await page.addInitScript(f=>window.__fixture=f,fixture);
async function capture(sel,tag){
 await page.waitForFunction(()=>{let v=document.querySelector('video');return !v.seeking&&v.readyState>=2});
 const shot=await page.locator(sel).screenshot({type:'jpeg',quality:64,timeout:6000});
 console.log('CAPTURE '+tag+' '+shot.toString('base64')+' FIN');
}
try{
 await page.goto(ROOT);
 await page.locator('#continue').click();
 await page.getByRole('button',{name:'Watch video',exact:true}).click();
 await page.locator('.s1-line').waitFor();
 await page.locator('video').evaluate(v=>{v.pause();v.currentTime=35.9});
 for (const [width,height] of [[1366,768],[390,844],[768,1024],[844,390]]){
  await page.setViewportSize({width,height});
  await page.evaluate(async()=>{await document.fonts.ready; await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))});
  await capture('body','lesson-'+width);
 }
 await page.locator('.s1-expand').click();
 await page.waitForFunction(()=>document.fullscreenElement||document.querySelector('.s1-theatre'));
 await capture('.s1-ready','landscape-full');
 await page.locator('.s1-expand').click();
 await page.setViewportSize({width:850,height:745});
 for(const [slot,time] of [[11,13.1],[55,72.8],[66,100.4],[300,68.4]]){
  await page.goto(ROOT+'watch-lesson-intro.html?slot='+slot,{waitUntil:'domcontentloaded'});
  await page.locator('.s1-line').waitFor();
  await page.locator('video').evaluate((v,t)=>{v.pause();v.currentTime=t},time);
  await capture('.s1-ready','film-'+slot);
 }
}finally{await browser.close();server.close()}

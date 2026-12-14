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
const mobile=[320,390,768,1366];
const browser=await (process.argv[2]==='webkit'?webkit:chromium).launch();
try {
 const page=await browser.newPage({serviceWorkers:'block'});
 page.setDefaultTimeout(12000);
 const errors=[];
 const sizes=new Map();
 page.on('pageerror',e=>{console.log('pageerror',e.message);errors.push(e.message)});
 page.on('dialog',d=>{console.log('dialog',d.message());d.dismiss()});
 await page.route('**/*',r=>{
   if(!r.request().url().startsWith(ROOT))return r.abort();
   if(r.request().url().includes('/supabase-client.js'))return r.fulfill({contentType:'application/javascript',body:read('tools/browser_fixture.js')});
   return r.continue();
 });
 await page.addInitScript(()=>{
   window.__fixture=JSON.parse(sessionStorage.getItem('study-fixture')||'null')||{counter:0,exam_catalog:[],exam_questions_student:[],exam_sittings:[],progress_state:[{user_id:'fixture-learner',completed_sessions:6,rank:0,xp:0,state:{}}],session_records:[],problem_attempts:[],learning_repairs:[],investigation_reviews:[],content_problems_student:[]};
 });
 await page.goto(ROOT);
 await page.locator('#continue').click();
 await page.locator('[data-stage="2"]').click();
 await page.locator('.mawa-paper-hint summary').click();
 await page.waitForFunction(()=>document.querySelector('.mawa-paper-hint').open);
 await page.locator('#recordMawa').click();
 await page.waitForFunction(()=>document.querySelector('#mawaMsg')?.innerText.includes('saved'));
 await page.locator('#nextStage').click();
 await page.locator('#recordExt').click();
 await page.waitForFunction(()=>document.querySelector('#mawaExtMsg')?.innerText.includes('saved'));
 await page.locator('#nextStage').click();
 await page.locator('#rResult').fill('0');
 await page.locator('#rProof').fill('2');
 await page.waitForFunction(()=>window.__fixture.session_records[0]?.summary?.mawa_self_scores?.rProof===2);
 await page.evaluate(()=>sessionStorage.setItem('study-fixture',JSON.stringify(window.__fixture)));
 await page.reload();
 await page.locator('#continue').click();
 assert.equal(await page.locator('#rProof').inputValue(),'2');
 assert.equal(await page.locator('#rResult').inputValue(),'0');
 assert.equal(await page.locator('#rMethod').inputValue(),'');
 assert(await page.evaluate(()=>window.__fixture.session_records[0]?.evidence.mawa_hint?.used));
 const study=await page.evaluate(async()=>{
   const {repairTiming,repairWait}=await import('./learning-support.js');
   const {nextPractice}=await import('./learning-ui.js');
   const clock=Date.now();
   const end=repairTiming(372,clock);
   const delayed={stage:3,due_after_session:end.due,evidence:{recall_after_ms:end.after}};
   return [repairTiming(369,clock).due,end.due,repairWait(delayed,372,clock),repairWait(delayed,372,end.after),
    repairWait({stage:3,due_after_session:375,updated_at:new Date(clock-4*86400000).toISOString()},372,clock),
    nextPractice([{summary:{type:'MAWA',rubric:{result:3,method:3,proof:1,clarity:1}}}],[{exam_id:'summit-amc-speed-original-01',score:61,max_score:70}])];
 });
 assert.deepEqual(study.slice(0,2),[372,372]);
 assert(study[2].includes('Perth'));
 assert.deepEqual(study.slice(3,5),['','']);
 assert(study[5].includes('61/70')&&study[5].includes('break your argument'));
 console.log('MAWA reopen, zero score, hint, repair scheduling and personal practice passed');
 const plan=await page.evaluate(async()=>{
   const {nextPractice,revisionPriorities}=await import('./learning-ui.js');
   const last={session_number:7,summary:{type:'MAWA',rubric:{result:3,method:3,proof:3,clarity:1}}};
   const marked={session_number:7,rubric:{result:3,method:3,proof:0,clarity:1}};
   const records=['DIG-01','ALG-01','DIG-02'].map((id,i)=>({session_number:i+1,summary:{type:'LESSON',skill_id:id},evidence:{}}));
   records.push({session_number:5,evidence:{answer:{kind:'retrieval',skill_id:'ALG-01',correct:false,independent:true}}});
   return [nextPractice([last],[],[marked]),nextPractice([last],[],[{...marked,session_number:1}]),
     revisionPriorities(records,['DIG-01','ALG-01','DIG-02'].map(id=>({id})),7).map(x=>x.id)];
 });
 assert(plan[0].includes('parent or tutor review')&&plan[0].includes('break your argument'));
 assert(plan[1].includes('notebook self-review')&&!plan[1].includes('break your argument'));
 assert.deepEqual(plan[2],['ALG-01','DIG-01','DIG-02']);
 console.log('Revision ranking and MAWA review selection passed');
 for(const path of ['watch-intro-s001.html','watch-t02-1.html','watch-amc-2025-q17.html','welcome.html']){
   await page.goto(ROOT+path,{waitUntil:'domcontentloaded'});
   if(path==='welcome.html')await page.locator('#watchWelcome').click();
   await page.locator('.s1-line').waitFor();
   const v=page.locator('video');
   await v.evaluate(v=>{v.pause();v.currentTime=1.1});
   await page.waitForFunction(()=>document.querySelector('.s1-line').textContent.length>0);
   for(const width of mobile){
     await page.setViewportSize({width,height:width>800?768:844});
     await page.evaluate(async()=>{await document.fonts.ready; await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))});
     const view=await page.evaluate(()=>{
       const box=s=>document.querySelector(s).getBoundingClientRect();
       const cc=document.querySelector('.s1-line'),bar=document.querySelector('.s1-bar');
       const t=box('video'),l=box('.s1-line'),b=box('.s1-bar');
       return [getComputedStyle(cc).fontFamily,parseFloat(getComputedStyle(cc).fontSize),t.width,t.height,t.bottom-l.top,l.bottom-b.top,bar.scrollWidth-bar.clientWidth,document.documentElement.scrollWidth-innerWidth];
     });
     console.log(path,width,JSON.stringify(view));
     if(sizes.has(width)) assert(Math.abs(sizes.get(width)-view[1])<.1);
     sizes.set(width,view[1]);
     assert(view[0].includes('Summit Subtitles')&&view[1]>=16&&view[2]>125&&view[3]>65&&view.slice(4).every(n=>n<2));
   }
   await v.evaluate(v=>{v.currentTime=13});
   await page.waitForFunction(()=>!document.querySelector('video').seeking);
   await page.locator('.s1-repeat').click();
   await page.waitForFunction(()=>{const v=document.querySelector('video');return !v.paused&&!v.seeking&&v.readyState>=2});
   const landing=await v.evaluate(v=>v.currentTime);
   console.log('Phrase replay',path,landing);
   assert(landing>7 && landing<13.4);
   await page.waitForFunction(t=>document.querySelector('video').currentTime>t+.15,landing);
   await v.evaluate(v=>v.pause());
   await page.locator('.s1-mode').click();
   assert(await page.locator('.s1-line').isHidden());
   await page.locator('.s1-mode').click();
   await page.locator('.s1-play').click();
   await page.waitForFunction(t=>{const v=document.querySelector('video');return !v.paused&&v.currentTime>t+.25},landing);
   await page.locator('.s1-play').click();
   assert(await v.evaluate(v=>v.paused));
   await page.locator('video').click();
   await page.waitForFunction(()=>!document.querySelector('video').paused);
   await page.locator('video').click();
   await page.waitForFunction(()=>document.querySelector('video').paused);
   await page.locator('.s1-audio').click();
   assert(await v.evaluate(v=>v.muted));
   await page.locator('.s1-bar select').selectOption('1.25');
   assert.equal(await v.evaluate(v=>v.playbackRate),1.25);
   await page.locator('.s1-bar input').press('End');
   await page.waitForFunction(()=>{const v=document.querySelector('video');return v.currentTime>=v.duration-.5});
 }
 // A protected player's text must be supplied by the attempt-gated response.
 // Exercise both scene formats using invented text only, with no remote calls.
 for(const current of [true,false]){
   const [id,row]=Object.entries(scenes).find(([,v])=>v.current===current);
   const n=row.timing.reduce((a,c)=>a+c[1],0);
   await page.evaluate(({id,n})=>{
     const el=document.createElement('div');
     el.className='s1-player';
     const v=document.createElement('video');
     v.summitNarration={id,text:Array(n).fill('example').join(' ')};
     v.controls=true;v.playsInline=true;
     el.append(v);
     document.body.replaceChildren(el);
     v.src='media/AMC2025Q17-voice-c.mp4';
   },{id,n});
   await page.waitForFunction(()=>document.querySelector('.s1-line')?.textContent.includes('example'));
   const shown=await page.locator('.s1-line').innerText();
   assert(/^example( example)*$/.test(shown));
   const style=await page.locator('.s1-line').evaluate(el=>[getComputedStyle(el).fontFamily,parseFloat(getComputedStyle(el).fontSize)]);
   assert(style[0].includes('Summit Subtitles')&&Math.abs(style[1]-sizes.get(1366))<.1);
 }
 assert.deepEqual(errors,[]);
 console.log('Student film controls, layout and caption tests passed');
} catch(e) {
 throw e;
} finally{await browser.close();server.close()}

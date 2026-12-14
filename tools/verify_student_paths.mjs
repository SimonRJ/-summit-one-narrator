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
 const skill=data('taxonomy-52').categories.flatMap(c=>c.subskills).find(s=>s.name===data('sessions-372').sessions[0].focus)?.id||'NUM-01';
 await page.evaluate(id=>{
   const db=window.__fixture;
   db.progress_state[0].completed_sessions=7;
   const base={user_id:'fixture-learner',immutable:true,completed_at:'2026-11-15',answers:{},working:{},evidence:{}};
   db.session_records=[{...base,session_number:1,summary:{type:'LESSON',skill_id:id}},
      {...base,session_number:7,summary:{type:'MAWA',rubric:{proof:3,method:3,result:3,clarity:1}}}];
   db.investigation_reviews=[{user_id:'fixture-learner',session_number:7,reviewed_at:'2026-12-01',rubric:{proof:1,method:3,result:3,clarity:1}}];
   sessionStorage.setItem('study-fixture',JSON.stringify(db));
 },skill);
 await page.setViewportSize({width:390,height:844});
 await page.goto(ROOT+'index.html?view=roadmap');
 await page.locator('.roadmap').waitFor();
 assert((await page.locator('.roadmap').innerText()).includes('break your argument'));
 await page.getByRole('link',{name:'Review session 1',exact:true}).click();
 await page.locator('.technique-review').waitFor();
 assert.equal(await page.evaluate(()=>window.__fixture.session_records.length),2);
 await page.getByRole('link',{name:'Back to Readiness'}).click();
 await page.locator('.roadmap').waitFor();
 console.log('PASS: Completed review link, return path and tutor priorities');
 await page.route('**/supabase-client.js*',r=>r.fulfill({contentType:'application/javascript',body:"export const usernameToEmail=x=>x,currentUser=async()=>null,supabase={auth:{signInWithPassword:async()=>({error:{code:'invalid_credentials'}})}};"}));
 await page.goto(ROOT+'login.html');
 await page.locator('#loginName').fill('fixture');
 await page.locator('#password').fill('testonly');
 await page.locator('#showPassword').check();
 assert(await page.locator('#password').evaluate(v=>v.type==='text'));
 await page.locator('#signIn').click();
 await page.waitForFunction(()=>document.querySelector('#message').textContent.includes('Check your login'));
 assert(await page.locator('#password').evaluate(v=>v.type==='password'));
 assert(!await page.locator('#showPassword').isChecked());
 assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 assert.deepEqual(errors,[]);
 console.log('PASS: Mobile login feedback and automatic PIN concealment');
}finally{await browser.close();server.close()}
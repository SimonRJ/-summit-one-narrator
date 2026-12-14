import {chromium} from 'playwright';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const ROOT='https://simonrj.github.io/-summit-one-narrator/';
for(let i=0;i<25;i++){
 const r=await fetch(ROOT+'index.html?deploy='+Date.now());
 if(r.ok&&(await r.text()).includes('captions.js?v=study-20261214c'))break;
 await new Promise(resolve=>setTimeout(resolve,12000));
}
const files=['index.html','login.html','app-main.js','login.js','learning-support.js','learning-ui.js','curriculum.js','captions.css','captions.js','sw.js'];
for(const p of files){
 const r=await fetch(ROOT+p+'?check='+Date.now());
 assert(r.ok,p);
 assert.equal((await r.text()).trim()===fs.readFileSync(p,'utf8').trim(),true,p);
}
console.log('LIVE assets match published commit');
const browser=await chromium.launch();
try{
 const p=await browser.newPage({serviceWorkers:'block'});
 await p.goto(ROOT+'login.html',{waitUntil:'domcontentloaded'});
 await p.locator('#showPassword').waitFor();
 assert(await p.locator('#password').evaluate(el=>el.type==='password'));
 console.log('LIVE login and PIN concealment');
 for(const name of ['watch-intro-s001.html','watch-lesson-intro.html?slot=159','watch-t02-1.html','welcome.html','watch-amc-2025-q17.html']){
   await p.goto(ROOT+name,{waitUntil:'domcontentloaded'});
   if(name==='welcome.html')await p.locator('#watchWelcome').click();
   await p.locator('.s1-repeat').waitFor();
   const v=p.locator('video');
   await v.evaluate(v=>{v.muted=true;v.pause();v.currentTime=13});
   await p.waitForFunction(()=>!document.querySelector('video').seeking);
   await p.locator('.s1-repeat').click();
   await p.waitForFunction(()=>{let v=document.querySelector('video');return v.currentTime<13&&!v.paused&&!v.seeking});
   const here=await v.evaluate(el=>el.currentTime);
   await p.waitForFunction(t=>document.querySelector('video').currentTime>t+.3,here);
   const line=await p.locator('.s1-line').evaluate(e=>[getComputedStyle(e).fontFamily,getComputedStyle(e).fontSize]);
   assert(line[0].includes('Summit Subtitles')&&line[1]==='24px');
   console.log('LIVE',name,here,line);
 }
}finally{await browser.close()}

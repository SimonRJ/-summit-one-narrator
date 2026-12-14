import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import fs from 'node:fs';
const ROOT='https://simonrj.github.io/-summit-one-narrator/';
const match=['captions.js','captions.css','sw.js','app-main.js','learning-ui.js','learning-support.js','data/caption-times.json','data/solution-scenes.json'];
for (let attempt=0;attempt<24;attempt++) {
 const current=await fetch(ROOT+'index.html?release='+Date.now());
 if(current.ok&&(await current.text()).includes('captions.js?v=study-20261214b'))break;
 await new Promise(r=>setTimeout(r,12000));
}
await Promise.all(match.map(async p=>{
 const r=await fetch(ROOT+p+'?release='+Date.now());
 assert(r.ok,p);
 assert.equal(await r.text().then(t=>t.trim()===fs.readFileSync(p,'utf8').trim()),true,p);
}));
console.log('LIVE build and caption assets matched');
const browser=await chromium.launch();
try{
 const page=await browser.newPage({viewport:{width:1366,height:768}});
 await page.goto(ROOT+'login.html',{waitUntil:'domcontentloaded'});
 assert((await page.title()).includes('Summit One'));
 console.log('LIVE login',await page.title());
 for(const path of ['watch-intro-s001.html','watch-lesson-intro.html?slot=159','watch-lesson-intro.html?slot=12','watch-t02-1.html','welcome.html']){
  await page.goto(ROOT+path,{waitUntil:'domcontentloaded'});
  if(path==='welcome.html')await page.locator('#watchWelcome').click();
  await page.locator('.s1-bar').waitFor();
  await page.locator('video').evaluate(v=>{v.muted=true;return v.play()});
  await page.waitForFunction(()=>document.querySelector('.s1-line').textContent && document.querySelector('video').currentTime>1);
  const caption=await page.locator('.s1-line').evaluate(el=>[getComputedStyle(el).fontFamily,getComputedStyle(el).fontSize,el.textContent.length]);
  assert(caption[0].includes('Summit Subtitles')&&caption[1]==='24px'&&caption[2]>0);
  console.log('LIVE playback',path,caption.join(' '));
  await page.locator('.s1-play').click();
 }
}finally{await browser.close()}

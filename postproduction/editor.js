'use strict';
const $=id=>document.getElementById(id), v=$('movie');
let rows=[], saved={}, current, url, serial=0, viewing=false, finished=false, loaded=false, sending=false;
let elapsed=0, started=0, first=-1, last=0, gap=0, frames=0, ticket=0;
function message(s){$('status').textContent=s}
function clock(t){return Math.floor(t/60)+'m '+String(Math.floor(t%60)).padStart(2,'0')+'s'}
function buttons(){
  const valid=loaded && !viewing && !sending && $('notes').value.trim() && $('reviewer').value.trim();
  $('start').disabled=!loaded||viewing||sending;
  $('stop').disabled=!viewing;
  $('attest').disabled=!finished||sending;
  $('accept').disabled=!(valid&&finished&&$('attest').checked);
  $('revise').disabled=!valid;
  for(const k of ['film','group','next']) $(k).disabled=viewing||sending;
}
function list(){
  const choices=rows.filter(f=>!$('group').value||$('group').value===f.group);
  $('film').replaceChildren(...choices.map(f=>new Option((saved[f.id]?.decision==='accepted'?'✓ ':saved[f.id]?'↻ ':'')+f.id+' · '+f.title,f.id)));
  const n=Object.values(saved).filter(r=>r.decision==='accepted').length, m=Object.keys(saved).length;
  $('state').textContent=n+' accepted · '+(m-n)+' for revision · '+(rows.length-m)+' undecided';
}
function resetView(){
  viewing=false; finished=false; $('attest').checked=false; v.pause();
  if(ticket)v.cancelVideoFrameCallback(ticket);
  ticket=0; elapsed=0; buttons();
}
async function selectFilm(){
  const id=$('film').value, nonce=++serial;
  loaded=false; resetView();
  if(url)URL.revokeObjectURL(url);
  v.removeAttribute('src'); v.load();
  current=rows.find(f=>f.id===id);
  $('notes').value=saved[id]?.notes||'';
  $('saved').textContent=saved[id]?'Previous decision • '+saved[id].decision:'';
  $('progress').value=0; $('clock').textContent='';
  $('start').textContent='Start viewing';
  $('guide').textContent=current.note;
  $('title').textContent=current.id+' · '+current.title;
  $('hash').textContent='Edition '+current.sha256.slice(0,16);
  message('Checking the movie against its recorded SHA-256…');
  try{
    const response=await fetch('film/'+id);
    if(!response.ok)throw Error();
    const bytes=await response.arrayBuffer();
    const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),x=>x.toString(16).padStart(2,'0')).join('');
    if(nonce!==serial)return;
    if(digest!==current.sha256)throw Error();
    url=URL.createObjectURL(new Blob([bytes],{type:'video/mp4'}));
    v.src=url;
  }catch{if(nonce===serial)message('Could not verify this edition. Check the file or private access. No decision can be saved.')}
}
v.onloadeddata=()=>{
  if(v.currentSrc!==url)return;
  loaded=true; $('clock').textContent=clock(v.duration);
  message('Edition verified. Turn on sound before starting.'); buttons();
};
function interrupt(why){
  if(!viewing)return;
  resetView(); $('start').textContent='Restart from beginning'; message(why+' Restart for full credit.');
}
function draw(_,q){
  if(!viewing)return;
  if(first<0)first=q.mediaTime;
  gap=Math.max(gap,q.mediaTime-last); last=q.mediaTime; frames++;
  ticket=v.requestVideoFrameCallback(draw);
}
$('start').onclick=async()=>{
  if(!loaded||viewing)return;
  resetView();
  if(v.currentTime>0||v.ended){
    loaded=false; buttons(); message('Rewinding…'); v.load(); return;
  }
  if(document.hidden||!v.requestVideoFrameCallback){message('Use a visible tab in a current desktop browser.');return}
  v.muted=false; v.volume=1; v.playbackRate=1;
  viewing=true; first=-1; last=gap=frames=0; started=performance.now();
  ticket=v.requestVideoFrameCallback(draw); buttons(); message('Viewing at 1× with sound.');
  try{await v.play()}catch{interrupt('The browser could not play this film.')}
};
$('stop').onclick=()=>interrupt('Stopped.');
v.onpause=()=>{if(!v.ended)interrupt('Playback paused.')};
v.onseeking=()=>interrupt('The playhead moved.');
v.onratechange=()=>{if(v.playbackRate!==1)interrupt('The speed changed.')};
v.onvolumechange=()=>{if(v.muted||v.volume===0)interrupt('The film was muted.')};
v.onwaiting=()=>{if(v.currentTime>.05)interrupt('Playback stalled.')};
v.onerror=()=>{if(v.hasAttribute('src')){loaded=false;resetView();message('This movie could not be decoded.')}};
document.addEventListener('visibilitychange',()=>{if(document.hidden)interrupt('The tab was hidden.')});
window.addEventListener('blur',()=>interrupt('The window lost focus.'));
v.ontimeupdate=()=>{
  if(!loaded)return;
  $('progress').value=v.currentTime/v.duration;
  $('clock').textContent=clock(v.currentTime)+' / '+clock(v.duration);
};
v.onended=()=>{
  if(!viewing)return;
  elapsed=(performance.now()-started)/1000;
  if(!v.ended||v.seeking||v.muted||v.volume===0||v.playbackRate!==1||document.hidden||
     elapsed<v.duration-.4||elapsed>v.duration+2||frames<2||first<0||first>.25||gap>.5||last<v.duration-.5){
    interrupt('The full viewing could not be verified.');return;
  }
  viewing=false; finished=true; v.cancelVideoFrameCallback(ticket);
  $('start').textContent='Rewind'; message('Playback complete. Record your observations before deciding.'); buttons();
};
async function record(decision){
  if((decision==='accepted'?$('accept'):$('revise')).disabled)return;
  const rec={id:current.id,sha256:current.sha256,editor:$('reviewer').value,notes:$('notes').value,
             attest:$('attest').checked,duration:v.duration,elapsed,decision};
  sending=true; buttons();
  try{
    const r=await fetch('record',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(rec)});
    if(!r.ok)throw Error();
    saved[rec.id]=await r.json(); list(); $('film').value=rec.id;
    $('saved').textContent='Saved • '+decision; loaded=false; resetView();
    message('Decision saved for this edition only. Select another film to continue.');
  }catch{$('saved').textContent='Could not save. Check the private log and reload this film.'}
  sending=false; buttons();
}
$('accept').onclick=()=>record('accepted'); $('revise').onclick=()=>record('revision');
for(const k of ['notes','reviewer','attest'])$(k).oninput=buttons;
$('film').onchange=selectFilm;
$('group').onchange=()=>{list();selectFilm()};
$('next').onclick=()=>{
  const ids=Array.from($('film').options,o=>o.value),i=ids.indexOf(current.id);
  const id=ids.slice(i+1).concat(ids.slice(0,i+1)).find(k=>!saved[k]);
  if(id){$('film').value=id;selectFilm()}else message('All editions in this group have a decision.');
};
(async()=>{
  const data=await (await fetch('queue')).json(); rows=data.rows; saved=data.saved;
  for(const opt of [...$('group').options])if(opt.value&&!rows.some(f=>f.group===opt.value))opt.remove();
  list(); $('film').value=(rows.find(f=>!saved[f.id])||rows[0]).id; selectFilm();
})().catch(()=>message('Could not open the review queue.'));

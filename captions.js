// Cue positions are tied to the released audio. Never fetch or cache a solution script here.
(() => {
  const files = new Map();
  function read(path, type='json') {
    if (!files.has(path)) files.set(path, fetch(path).then(r=>{
      if (!r.ok) throw Error('Caption file unavailable');
      return r[type]();
    }).catch(e=>{files.delete(path);throw e}));
    return files.get(path);
  }

  const words = line => line.trim().split(/\s+/);
  function chunks(from,to,line) {
    // Keep groups of spoken numbers together where possible and bound the line length on phones.
    const parts=[], list=words(line);
    let offset=0;
    while(offset<list.length){
      let end=offset+1, stop=0;
      while(end<list.length && list.slice(offset,end+1).join(' ').length<=51){
        if(end-offset>=4 && /[,.?!;:]$/.test(list[end-1])) stop=end;
        end++;
      }
      if(end<list.length && stop && list.length-stop>=3 && stop-offset>3) end=stop;
      if(end<list.length && list.length-end<=2 && end-offset>=5)end=offset+Math.ceil((list.length-offset)/2);
      const at=n=>from+(to-from)*(list.slice(0,n).join(' ').length/line.length);
      parts.push([at(offset),at(end),list.slice(offset,end).join(' ')]);
      offset=end;
    }
    return parts;
  }
  function byCount(script,spans) {
    const list=words(script);
    let i=0;
    if(spans.reduce((n,c)=>n+c[2],0)!==list.length) return [];
    return spans.flatMap(([a,b,n])=>chunks(a,b,list.slice(i,i+=n).join(' ')));
  }
  const millis=s=>s.split(':').reduce((t,p)=>t*60+Number(p),0)*1000;
  function parseVtt(text) {
    return text.trim().split(/\r?\n\r?\n/).flatMap(block=>{
      const lines=block.trim().split(/\r?\n/), i=lines.findIndex(l=>l.includes(' --> '));
      if(i<0) return [];
      const [a,,b]=lines[i].split(/\s+/);
      return chunks(millis(a),millis(b),lines.slice(i+1).join(' '));
    });
  }
  async function timing(video,url) {
    const name=new URL(url,location.href).pathname.split('/').pop().replace(/\.mp4$/i,'');
    const privateFilm=video.summitNarration;
    if(privateFilm?.text) {
      const scene=(await read('data/solution-scenes.json?v=1'))[privateFilm.id];
      if(!scene) return;
      const ms=scene.timing.map(([seconds])=>scene.current?Math.ceil((seconds+.375)*30)*1000/30:seconds*1000);
      const scale=video.duration*1000/ms.reduce((n,t)=>n+t,0);
      let pos=0;
      const spans=scene.timing.map(([seconds,count],i)=>{
        const t=pos;
        pos+=ms[i]*scale;
        return [t,t+seconds*1000*scale,count];
      });
      return [byCount(privateFilm.text,spans),scene.current ? .79 : .835];
    }
    if(/^(S00[1-6]-Intro|T\d\d\.[\dE]|AMCIntroduction|AMC2025Q17-voice-c)$/.test(name)){
      return [parseVtt(await read('media/'+name+'.vtt?v=study-20261214','text')),name.includes('Q17') ? 1 : name.startsWith('S00') ? .815 : .835];
    }
    const id=name.match(/^S\d{3}/)?.[0];
    if(!id) return;
    const [editions,base,index]=await Promise.all([
      read('data/published-lesson-films.json'),read('data/recorded-studies.json?v=lesson-films-20261203l'),
      read('data/caption-times.json?v=1')
    ]);
    const film=editions.lessons[id]||base.lessons[id], info=index[id];
    if(!info || name!==(film?.fileStem||id) || !film?.sha256?.startsWith(info.hash) || Math.abs(video.duration-film.seconds)>1.5) return;
    return [byCount(film.transcript.join(' '),info.cues),name.includes("Illustrated") ? .825 : .85];
  }

  // Borrow short silences first. When two phrases touch, rebalance the shared
  // boundary locally so a short number or sentence doesn't flash past.
  function readable(cues,limit) {
    const result=[];
    for(const [a,b,text] of cues) {
      const prior=result.at(-1);
      if(prior && a-prior[1]<260 && b-prior[0]<4200 &&
          (prior[1]-prior[0]<720 || b-a<720) && prior[2].length+text.length<53) {
        prior[1]=b; prior[2]+=' '+text;
      } else result.push([a,b,text]);
    }
    const need=c=>Math.max(770,c[2].length*41);
    for(let i=0;i<result.length;i++){
      const c=result[i], p=result[i-1], n=result[i+1];
      const min=need(c);
      let deficit=()=>Math.max(0,min-(c[1]-c[0]));
      c[1]+=Math.min(deficit(),Math.max(0,(n?.[0]??limit)-c[1]));
      c[0]-=Math.min(deficit(),Math.max(0,c[0]-(p?.[1]??0)));
      if(p && deficit()>0) {
        const take=Math.min(deficit(),Math.max(0,p[1]-p[0]-need(p)));
        p[1]-=take;c[0]-=take;
      }
      if(n && deficit()>0) {
        const take=Math.min(deficit(),Math.max(0,n[1]-n[0]-need(n)));
        c[1]+=take;n[0]+=take;
      }
    }
    return result;
  }
  const attached=new WeakMap();
  const fmt=t=> Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
  function present(v,host,cues,visible) {
    const panel=document.createElement('div');
    panel.className='s1-tools';
    panel.innerHTML='<div class="s1-line" lang="en-AU"></div>'+
      '<div class="s1-bar" role="group" aria-label="Film controls">'+
      '<button type="button" class="s1-play"></button>'+
      '<input type="range" min="0" step="0.1" value="0" aria-label="Film position">'+
      '<span class="s1-time"></span>'+
      '<button type="button" class="s1-audio"></button>'+
      '<select aria-label="Playback speed"><option value="0.75">¾×</option><option value="1" selected>1×</option><option value="1.25">1¼×</option><option value="1.5">1½×</option><option value="2">2×</option></select>'+
      '<button type="button" class="s1-mode" aria-pressed="true">CC</button>'+
      '<button type="button" class="s1-expand">⛶</button></div>';
    const find=s=>panel.querySelector(s);
    const caption=find('.s1-line'),play=find('.s1-play'),seek=find('input'),time=find('.s1-time');
    const audio=find('.s1-audio'),speed=find('select'),mode=find('.s1-mode'),expand=find('.s1-expand');
    const label=(b,s)=>{b.title=s;b.setAttribute('aria-label',s)};
    const controller=new AbortController();
    // A separate button leaves tap-to-pause on the picture and the CC toggle intact.
    const repeat=document.createElement('button');
    repeat.type='button';
    repeat.className='s1-repeat';
    repeat.textContent='↶';
    label(repeat,'Replay the last phrase (R)');
    repeat.onclick=replayPhrase;
    play.after(repeat);
    const on=(el,event,fn)=>el.addEventListener(event,fn,{signal:controller.signal});
    const full=()=>document.fullscreenElement===host||host.classList.contains('s1-theatre');
    function size() {
      const area=host.clientHeight-panel.offsetHeight;
      const fraction=caption.hidden?1:visible;
      const ratio=v.videoWidth/v.videoHeight/fraction;
      const width=Math.min(host.clientWidth,Math.max(0,area)*ratio);
      v.style.setProperty('--s1-width',width+'px');
      v.style.setProperty('--s1-height',width/ratio+'px');
      v.style.setProperty('--s1-top',Math.max(0,(area-width/ratio)/2)+'px');
      label(expand,full()?'Exit full screen':'Full screen');
    }
    function cueAt(t){
      let lo=0,hi=cues.length;
      while(lo<hi){
        const mid=(lo+hi)>>>1;
        if(cues[mid][0]<=t)lo=mid+1;
        else hi=mid;
      }
      return cues[lo-1];
    }
    function update() {
      const t=v.currentTime*1000;
      const cue=cueAt(t);
      const line=cue&&t<cue[1]?cue[2]:'';
      if(caption.textContent!==line) caption.textContent=line;
      seek.max=v.duration;
      seek.value=v.currentTime;
      const timer=fmt(v.currentTime)+' / '+fmt(v.duration);
      if(time.textContent!==timer) {
        time.textContent=timer;
        seek.setAttribute('aria-valuetext',fmt(v.currentTime)+' of '+fmt(v.duration));
      }
    }
    function state() {
      play.textContent=v.paused?'▶':'Ⅱ';
      label(play,v.paused?'Play film':'Pause film');
      audio.textContent=v.muted?'🔇':'🔊';
      label(audio,v.muted?'Unmute':'Mute');
      speed.value=String(v.playbackRate);
      update();
    }
    function toggle() {
      if(v.paused) v.play().catch(()=>{ if(v.error) dispose() });
      else v.pause();
    }
    function replayPhrase(){
      const cue=cueAt(v.currentTime*1000)||cues[0];
      // Start within the user gesture before seeking. Mobile WebKit can undo
      // a seek if play() is requested immediately after the new position.
      if(v.paused)toggle();
      v.currentTime=cue[0]/1000;
      update();
    }
    function switchMode() {
      caption.hidden=!caption.hidden;
      mode.setAttribute('aria-pressed',String(!caption.hidden));
      label(mode,caption.hidden?'Show modern subtitles':'Show original frame');
      size();
    }
    function theatre(active) {
      host.classList.toggle('s1-theatre',active);
      size();
    }
    async function fullscreen() {
      if(document.fullscreenElement===host) return document.exitFullscreen();
      if(full()) return theatre(false);
      if(host.requestFullscreen) try{await host.requestFullscreen();return}catch{}
      theatre(true);
    }
    play.onclick=toggle;
    audio.onclick=()=>{v.muted=!v.muted};
    seek.oninput=()=>{v.currentTime=Number(seek.value); update()};
    speed.onchange=()=>{v.playbackRate=Number(speed.value)};
    mode.onclick=switchMode;
    label(mode,'Show original frame');
    expand.onclick=fullscreen;
    const resize=new ResizeObserver(size);
    const savedTab=v.getAttribute('tabindex');
    const tracks=Array.from(v.textTracks,t=>[t,t.mode]);
    const controls=v.controls;
    function dispose(){
      controller.abort();
      resize.disconnect();
      attached.delete(v);
      panel.remove();
      host.classList.remove('s1-ready','s1-theatre');
      v.controls=controls;
      if(savedTab===null) v.removeAttribute('tabindex'); else v.setAttribute('tabindex',savedTab);
      for(const [track,mode] of tracks) track.mode=mode;
    }
    for(const [track] of tracks) track.mode='hidden';
    host.append(panel);
    host.classList.add('s1-ready');
    // WebKit also handles taps behind a hidden native controls layer.
    // Hand taps to one player only, restoring the native player on any error.
    if(!/Chrome\/|Chromium\/|Edg\//.test(navigator.userAgent)) v.controls=false;
    v.tabIndex=0;
    const oldKeys=v.getAttribute('aria-keyshortcuts');
    v.setAttribute('aria-keyshortcuts','Space Enter ArrowLeft ArrowRight R C F');
    controller.signal.addEventListener('abort',()=>{
      if(oldKeys===null)v.removeAttribute('aria-keyshortcuts');
      else v.setAttribute('aria-keyshortcuts',oldKeys);
    },{once:true});
    on(v,'click',e=>{e.preventDefault();toggle()});
    on(v,'keydown',e=>{
      if(e.altKey||e.metaKey||e.ctrlKey||![' ','Enter','ArrowRight','ArrowLeft','r','c','f'].includes(e.key))return;
      e.preventDefault();
      if(e.key==='r')replayPhrase();
      else if(e.key==='c')switchMode();
      else if(e.key==='f')fullscreen();
      else if(e.key.startsWith('Arrow'))v.currentTime=Math.max(0,Math.min(v.duration,v.currentTime+(e.key==='ArrowLeft'?-5:5)));
      else toggle();
    });
    on(host,'keydown',e=>{if(e.key==='Escape'&&full())fullscreen()});
    for(const name of ['timeupdate','seeking','seeked'])on(v,name,update);
    for(const name of ['play','pause','ended','ratechange','volumechange'])on(v,name,state);
    for(const name of ['error','emptied'])on(v,name,dispose);
    on(host,'fullscreenchange',size);
    // On some WebKit builds a ready inline player can report "playing" but stop
    // advancing just after its first frame. Only touch a genuinely stalled decoder.
    let probe,attempts=0;
    function stopProbe(){clearTimeout(probe)}
    function checkStart(){
      stopProbe();
      if(v.paused||v.ended||v.error||attempts>=2||!v.isConnected||v.currentTime>=4)return;
      const before=v.currentTime;
      probe=setTimeout(()=>{
        if(v.paused||v.ended||v.error||v.seeking||!v.isConnected||document.hidden)return;
        if(v.readyState>=3&&Math.abs(v.currentTime-before)<.02&&v.playbackRate>0){
          attempts++;
          // Seeking to the exact same timestamp is ignored by WebKit. Ten
          // milliseconds is less than one frame in the course recordings.
          v.currentTime=Math.min(v.duration,v.currentTime+.01);
        }
        checkStart();
      },800);
    }
    if(host.matches('.lesson-replay-video,.opening-video-wrap')){
      on(v,'playing',checkStart);
      for(const name of ['pause','ended','waiting','seeking'])on(v,name,stopProbe);
      controller.signal.addEventListener('abort',stopProbe,{once:true});
      checkStart();
    }
    resize.observe(host);
    resize.observe(panel);
    state();
    size();
    return dispose;
  }
  async function setup(v){
    if(!(v instanceof HTMLVideoElement)||!v.currentSrc||!v.videoWidth||!Number.isFinite(v.duration))return;
    const url=v.currentSrc,host=v.parentElement;
    if(!host?.matches('.s1-player,.opening-video-wrap,.lesson-replay-video,.player-shell')||attached.has(v))return;
    const pending={};
    attached.set(v,pending);
    try{
      const data=await timing(v,url);
      if(!v.isConnected||v.currentSrc!==url||v.error||!data?.[0]?.length)return;
      const dispose=present(v,host,readable(data[0],v.duration*1000),data[1]);
      attached.set(v,dispose);
    }catch{ /* Keep controls, the original picture and the written transcript available. */ }
    finally{
      if(attached.get(v)===pending){
        attached.delete(v);
        if(v.isConnected && v.currentSrc!==url)setup(v);
      }
    }
  }
  document.addEventListener('loadedmetadata',e=>setup(e.target),true);
  document.addEventListener('play',e=>setup(e.target),true);
  document.querySelectorAll('video').forEach(setup);
  new MutationObserver(changes=>{
    for(const change of changes)for(const node of change.removedNodes){
      if(node.nodeType!==1||node.isConnected)continue;
      for(const v of node.matches('video')?[node]:node.querySelectorAll('video')){
        const dispose=attached.get(v);
        if(typeof dispose==='function')dispose();
      }
    }
  }).observe(document.body,{subtree:true,childList:true});
})();

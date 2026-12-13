"""Current delivery hashes, full-speed, unmuted Chromium playback, no editorial writes."""
import hashlib,json,os,sys,time,shutil,asyncio
from pathlib import Path
WORK=Path(os.environ['RUNNER_TEMP'])/'private-history'
def prepare():
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from check_current_editions import films,access,read
    inventory=[]
    for k,url,sha in films():
        data=read(url) if url.startswith('https:') else access(url,raw=True)
        assert hashlib.sha256(data).hexdigest()==sha
        (WORK/(k+'.mp4')).write_bytes(data)
        inventory.append([k,sha])
    (WORK/'inputs.json').write_text(json.dumps(inventory))
    print('Verified current delivery hashes',len(inventory),flush=True)

watch="""async () => {
 const v=document.querySelector('video'), a=new AudioContext(), stream=a.createMediaElementSource(v);
 const meter=a.createAnalyser();
 meter.fftSize=4096; stream.connect(meter); meter.connect(a.destination);
 const samples=new Float32Array(meter.fftSize);
 const file=document.querySelector('input').files[0], url=URL.createObjectURL(file);
 v.src=url; v.defaultMuted=false; v.muted=false; v.volume=1; v.playbackRate=1;
 let tick=0, active=0, peak=0, pictures=0, lastTime=0, maxGap=0, firstTime=null, seeks=0, changes=0;
 const draw=(_,q)=>{
   if(firstTime===null) firstTime=q.mediaTime;
   maxGap=Math.max(maxGap,q.mediaTime-lastTime);lastTime=q.mediaTime;
   pictures++;if(!v.ended)v.requestVideoFrameCallback(draw);
 };
 const id=setInterval(()=>{
   if(!v.paused && !v.ended) {
     meter.getFloatTimeDomainData(samples);
     let hi=0;
     for(let i=0;i<samples.length;i++) hi=Math.max(hi,Math.abs(samples[i]));
     tick++; if(hi>.003)active++; peak=Math.max(peak,hi);
   }
 },80);
 v.onseeking=()=>seeks++;
 v.onratechange=()=>{if(v.playbackRate!==1)changes++};
 const ended=new Promise((resolve,reject)=>{
   v.onended=resolve; v.onerror=()=>reject(Error('Playback error'));
 });
 await a.resume();
 const start=performance.now();
 v.requestVideoFrameCallback(draw);
 await v.play(); await ended; clearInterval(id);
 const elapsed=(performance.now()-start)/1000;
 const q=v.getVideoPlaybackQuality();
 const report=[v.duration,elapsed,v.currentTime,v.ended,!v.muted&&v.volume===1&&a.state==='running',v.playbackRate,seeks,changes,tick,active,peak,pictures,q.totalVideoFrames,q.droppedVideoFrames,firstTime,lastTime,maxGap];
 await a.close(); URL.revokeObjectURL(url);
 return report.map(x=>typeof x==='number'?Math.round(x*1000)/1000:x);
}"""
async def play(p,rows):
    chrome=await p.chromium.launch(channel='chrome',headless=True,ignore_default_args=['--mute-audio'],args=['--autoplay-policy=no-user-gesture-required','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows','--disable-renderer-backgrounding','--disable-dev-shm-usage'])
    failed=[]
    try:
        for k,sha in rows:
            for attempt in range(2):
                page=await chrome.new_page(viewport={'width':960,'height':540})
                try:
                    path=WORK/(k+'.mp4')
                    assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
                    await page.set_content('<input type="file"><video width="800" playsinline></video>')
                    await page.locator('input').set_input_files(path)
                    r=await asyncio.wait_for(page.evaluate(watch),timeout=720)
                    duration,elapsed,at,ended,loud,rate,seeks,changes,ticks,active,peak,pictures,frames,dropped,first,last,gap=r
                    print('PLAY',json.dumps([k,sha,*r],separators=(',',':')),flush=True)
                    assert ended and loud and rate==1 and seeks==0 and changes==0
                    assert abs(at-duration)<.1 and abs(elapsed-duration)<max(2,duration*.04)
                    assert active>2*duration and peak>.04 and frames>10*duration
                    assert pictures>3*duration and first<.6 and last>duration-.6
                    break
                except Exception as e:
                    print('Playback flag',k,attempt,type(e).__name__,flush=True)
                    if attempt:failed.append(k)
                finally:await page.close()
    finally:await chrome.close()
    return failed
async def main():
    assert 'SUPABASE_SERVICE_ROLE_KEY' not in os.environ
    from playwright.async_api import async_playwright
    rows=json.loads((WORK/'inputs.json').read_text())
    async with async_playwright() as p:
        # Separate audio graphs. Keep each player at 1x from the first frame to ended.
        parts=await asyncio.gather(*(play(p,rows[j::2]) for j in range(2) if rows[j::2]))
        assert not any(parts)
if __name__=='__main__':
    os.umask(0o077)
    if sys.argv[1]=='prepare':prepare()
    else:asyncio.run(main())

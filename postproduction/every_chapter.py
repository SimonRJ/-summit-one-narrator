"""Check every chapter in the open public film review list in both phone orientations."""
import asyncio,hashlib,json,os,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_current_editions import films,read,SITE
from playwright.async_api import async_playwright

async def test(browser,k,url,sha,body):
    assert hashlib.sha256(body).hexdigest()==sha
    dest='welcome.html' if k=='welcome' else ('watch-lesson-intro.html?slot='+str(int(k[1:])) if k[0]=='S' else 'watch-'+k.replace('.','-').lower()+'.html')
    context=await browser.new_context(is_mobile=True,has_touch=True,viewport={'width':390,'height':844},reduced_motion='reduce',service_workers='block')
    try:
        page=await context.new_page()
        # Reuse the exact fetched MP4 over ranges. The page and controls come directly from Pages.
        async def route_media(route):
            req=route.request
            if req.url!=url:return await route.abort()
            bounds=req.headers.get('range')
            headers={'Content-Type':'video/mp4','Access-Control-Allow-Origin':'*','Accept-Ranges':'bytes'}
            if not bounds:return await route.fulfill(status=200,headers=headers,body=body)
            m=re.fullmatch(r'bytes=(\d+)-(\d*)',bounds)
            assert m
            lo=int(m[1]); hi=min(int(m[2]) if m[2] else len(body)-1,len(body)-1)
            if lo>hi:return await route.fulfill(status=416,headers={'Content-Range':f'bytes */{len(body)}'})
            headers['Content-Range']=f'bytes {lo}-{hi}/{len(body)}'
            await route.fulfill(status=206,headers=headers,body=body[lo:hi+1])
        await page.route(re.compile(r'[.]mp4(?:[?].*)?$'),route_media)
        await page.goto(SITE+dest,wait_until='domcontentloaded',timeout=45000)
        video=page.locator('video').first
        buttons=page.locator('button[data-time]')
        await buttons.first.wait_for(state='visible',timeout=23000)
        await video.evaluate('v=>{v.preload="auto";v.load()}')
        await page.wait_for_function('()=>document.querySelector("video").videoWidth>0',timeout=20000)
        actual,t=await video.evaluate('v=>[v.currentSrc,v.duration]')
        assert actual==url
        times=await buttons.evaluate_all('items => items.map(b=>Number(b.dataset.time))')
        assert len(times)>1 and len(times)==len(set(times)) and sorted(times)==times and 0<=times[0]<.2 and times[-1]<t
        visits=0
        for w,h in [(390,844),(844,390)]:
            await page.set_viewport_size({'width':w,'height':h})
            idx=list(reversed(range(len(times))))
            for i in idx:
                b=buttons.nth(i)
                await b.tap(timeout=8000)
                await page.wait_for_function("""t=>{
                    const v=document.querySelector('video');
                    return v && v.readyState>=2 && !v.paused && !v.seeking && !v.error &&
                        v.currentTime>=t+.1 && v.currentTime<t+3 && v.playbackRate===1 && !v.muted
                }""",arg=times[i],timeout=12500)
                await video.evaluate('v=>v.pause()')
                visits+=1
            assert await page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        print('JUMPS',json.dumps([k,sha,len(times),visits]),flush=True)
    finally:await context.close()
async def main():
    failures=[]
    async with async_playwright() as p:
        browser=await p.chromium.launch(channel='chrome',ignore_default_args=['--mute-audio'])
        try:
            for k,url,sha in films():
                for trial in range(2):
                    try:
                        body=await asyncio.to_thread(read,url)
                        await test(browser,k,url,sha,body)
                        break
                    except Exception as err:
                        import traceback
                        print('Jump flag',k,type(err).__name__,[t.lineno for t in traceback.extract_tb(err.__traceback__) if t.filename==__file__],flush=True)
                        if trial:failures.append(k)
        finally:await browser.close()
    assert not failures,failures
if __name__=='__main__':
    assert int(os.environ['LANE']) in range(6)
    asyncio.run(main())

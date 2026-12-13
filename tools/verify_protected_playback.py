"""Check only newly created, disposable accounts on the actual Pages release."""
import asyncio, hashlib, json, os, re, secrets, sys, time, traceback
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from uuid import UUID

SITE='https://simonrj.github.io/-summit-one-narrator/'
PROJECT='https://dyidjdagwdvsczudkryt.supabase.co'
PAGE=SITE+'index.html?view=challenges'
issued={}
def admin(method,path,data=None):
    token=os.environ['SUPABASE_SERVICE_ROLE_KEY']
    req=Request(PROJECT+path,method=method,headers={'apikey':token,'Authorization':'Bearer '+token,'Content-Type':'application/json'},
                data=json.dumps(data).encode() if data is not None else None)
    with urlopen(req,timeout=20) as response:
        body=response.read()
        return json.loads(body) if body else None

def create():
    name='film-check-'+secrets.token_hex(12)
    email=name+'@summit-one.local'
    password=secrets.token_urlsafe(28)+'1aB!'
    obj=admin('POST','/auth/v1/admin/users',dict(email=email,password=password,email_confirm=True))
    uid=str(UUID(obj['id']))
    assert obj['email']==email
    issued[uid]=email
    admin('POST','/rest/v1/profiles',dict(id=uid,learner_name=name))
    return name,password,uid

def clear(uid):
    assert uid in issued
    path='/auth/v1/admin/users/'+uid
    for i in range(3):
        try:
            user=admin('GET',path)
            assert user['id']==uid and user['email']==issued[uid]
            admin('DELETE',path)
            return
        except HTTPError as exc:
            if exc.code==404:return
        except OSError:pass
        time.sleep(2+i)
    raise RuntimeError('Disposable account cleanup failed')

def check():
    import subprocess
    try:
        users=[create(),create()]
        manifest=admin('GET','/rest/v1/protected_animation_boards?select=film_id,approved_export')
        exports={row['film_id']:row['approved_export'] for row in manifest}
        assert len(exports)==31 and all(re.fullmatch('[a-f0-9]{64}',v) for v in exports.values())
        # Only disposable credentials and expected hashes cross into the browser. No traces, signed URLs or screenshots.
        env={k:os.environ[k] for k in ['PATH','HOME','LANG','DISPLAY','LD_LIBRARY_PATH','PLAYWRIGHT_BROWSERS_PATH'] if k in os.environ}
        result=subprocess.run([sys.executable,__file__,'browser'],input=json.dumps([users,exports]).encode(),
                              env=env,stderr=subprocess.DEVNULL,timeout=1200)
        if result.returncode:raise RuntimeError('Learner interface check failed')
        for i,(_,_,uid) in enumerate(users):
            assert uid in issued
            rows=admin('GET','/rest/v1/problem_attempts?select=problem_id,evidence_level,independent_credit,solution_video_opened&user_id=eq.'+uid)
            if i==1:
                assert not rows
                continue
            answers=[r for r in rows if r['evidence_level']!='viewed']
            viewed=[r for r in rows if r['evidence_level']=='viewed']
            assert len(answers)==len(set(r['problem_id'] for r in answers))==42
            assert all(r['evidence_level']=='guided' and not r['independent_credit'] and not r['solution_video_opened'] for r in answers)
            assert len({r['problem_id'] for r in viewed if r['solution_video_opened']})==42
            assert all(not r['independent_credit'] for r in viewed)
        print('Verified 42 guided responses, separate playback evidence, no independent credit, and an untouched second learner.',flush=True)
    finally:
        failures=0
        for uid in issued:
            try:clear(uid)
            except Exception:failures+=1
        assert failures==0
        print('Disposable learners removed:',len(issued),flush=True)

async def sign_in(browser,account):
    name,password,_=account
    context=await browser.new_context(viewport={'width':390,'height':844},service_workers='block')
    page=await context.new_page()
    await page.goto(PAGE,wait_until='domcontentloaded')
    await page.locator('#loginName').wait_for()
    assert page.url.startswith(SITE+'login.html')
    await page.locator('#loginName').fill(name)
    await page.locator('#password').fill(password)
    await page.locator('#signIn').click()
    await page.locator('[data-choice]').wait_for()
    assert await page.locator('[data-choice] option').count()==42
    return context,page

async def denied(page,key):
    status=await page.evaluate(r"""async id=>{
      const {supabase}=await import(document.querySelector('script[src*="app-main"]').src.replace(/app-main[.]js[?].*$/, 'supabase-client.js?v=study-20261212'));
      const {data,error}=await supabase.functions.invoke('get-problem-solution',{body:{problem_id:id}});
      return data?0:error?.context?.status;
    }""",key)
    assert status==403

async def run_group(page,keys,group,exports):
    for index,key in enumerate(keys):
        await page.locator('[data-choice]').select_option(key)
        assert await page.locator('[data-replay]').is_hidden()
        assert not await page.locator('[data-solution] video').count()
        await page.locator('.challenge-study textarea').fill('0')
        await page.locator('.ch-help input').check()
        await page.locator('.challenge-study button[type=submit]').click()
        await page.locator('[data-replay]').click()
        await page.locator('[data-solution] .math-copy').wait_for()
        player=page.locator('[data-solution] video')
        await player.wait_for()
        # The unplayed view and the eventual playback marker are different events.
        assert await player.evaluate("""v=>v.paused && v.preload==='none' && v.currentTime===0 &&
          new URL(v.src).origin==='https://dyidjdagwdvsczudkryt.supabase.co'""")
        await player.evaluate("""async v=>{
            v.muted=false;
            v.volume=1;
            v.playbackRate=1;
            v.dataset.jumps='0';
            v.addEventListener('seeking',()=>v.dataset.jumps='1');
            await v.play();
        }""",timeout=30000)
        await page.wait_for_function("""()=>{const v=document.querySelector('[data-solution] video');
          return v && v.videoWidth>=960 && v.currentTime>.3 && v.duration>5 && v.duration<65}""",timeout=20000)
        await page.wait_for_function("""()=>document.querySelector('[data-solution] video').ended""",timeout=90000)
        if key in exports:
            signed=await player.evaluate('v=>v.currentSrc')
            assert signed.startswith(PROJECT+'/storage/v1/object/sign/')
            result=await page.request.get(signed,timeout=35000)
            assert result.ok and hashlib.sha256(await result.body()).hexdigest()==exports[key]
            await result.dispose()
        assert await player.evaluate("""v=>v.ended && !v.muted && v.volume===1 && v.playbackRate===1 &&
          v.dataset.jumps==='0' && v.getVideoPlaybackQuality().totalVideoFrames>v.duration*10""")
        if index==0:
            await player.evaluate("async v=>{v.currentTime=v.duration/2;await v.play()}")
            await page.wait_for_function("()=>{const v=document.querySelector('[data-solution] video');return v.currentTime>v.duration/2+.25}")
            await player.evaluate('v=>v.pause()')
        print('Playback ended. Lane',group,'count',index+1,flush=True)

async def check_install(browser):
    context=await browser.new_context()
    page=await context.new_page()
    await page.goto(SITE+'offline-reader.html',wait_until='domcontentloaded')
    installed=await asyncio.wait_for(page.evaluate("""async ()=>{
      await navigator.serviceWorker.register('./sw.js');
      await navigator.serviceWorker.ready;
      const scope=new URL('./',location.href);
      const cacheKey=scope.pathname+':summit-one-challenges-20261213';
      if(!(await caches.keys()).includes(cacheKey))return false;
      const entries=await (await caches.open(cacheKey)).keys();
      const paths=entries.map(r=>r.url);
      return paths.every(s=>s.startsWith(scope.href)&&!s.includes('.mp4')) &&
        ['challenge-study.css','notebook-challenges.js','course-menu-ui.js','app-main.js'].every(p=>
          paths.includes(new URL(p+'?v=challenges-20261213',scope).href));
    }"""),timeout=120)
    assert installed
    await context.close()
    print('Live installation cached all four new browser modules without private data.',flush=True)

async def live():
    from playwright.async_api import async_playwright
    users,exports=json.load(sys.stdin)
    async with async_playwright() as playwright:
        browser=await playwright.chromium.launch(channel='chrome',ignore_default_args=['--mute-audio'],args=['--autoplay-policy=no-user-gesture-required','--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows'])
        try:
            await check_install(browser)
            first,page=await sign_in(browser,users[0])
            second,other=await sign_in(browser,users[1])
            keys=await page.locator('[data-choice] option').evaluate_all('opts=>opts.map(o=>o.value)')
            assert len(set(keys))==42 and all(re.fullmatch(r'K\d{3}|N[1-4]\.(26|27|28|29|30)',key) for key in keys)
            assert set(exports)<=set(keys)
            await denied(page,keys[0])
            tabs=[page]
            for i in range(5):
                tab=await first.new_page()
                await tab.goto(PAGE,wait_until='domcontentloaded')
                await tab.locator('[data-choice]').wait_for()
                tabs.append(tab)
            print('Temporary learner login and pre-attempt denial passed.',flush=True)
            await asyncio.gather(*(run_group(p,keys[i::6],i+1,exports) for i,p in enumerate(tabs)))
            await denied(other,keys[0])
            await page.reload(wait_until='domcontentloaded')
            await page.locator('[data-choice]').select_option(keys[0])
            assert await page.locator('form').is_hidden()
            assert (await page.locator('[data-saved] p').inner_text()).strip()=='0'
            await page.locator('[data-replay]').click()
            await page.locator('[data-solution] video').wait_for()
            print('Reload, original response, second learner denial and signed replay passed.',flush=True)
        finally: await browser.close()

if __name__=='__main__':
    try:
        if len(sys.argv)==2 and sys.argv[1]=='browser':asyncio.run(live())
        else:check()
    except Exception as exc:
        print('Verification failed',type(exc).__name__,getattr(exc,'code',''),
              [f.lineno for f in traceback.extract_tb(exc.__traceback__) if f.filename==__file__],flush=True)
        sys.exit(1)

"""Exercise the challenge menu and solution gate without connecting to an account."""
import asyncio
from playwright.async_api import async_playwright,expect
from browser_lesson_fixed import MOCK

from pathlib import Path
from urllib.parse import urlsplit
import mimetypes
BASE=Path(__file__).resolve().parents[1]
async def respond(route):
    name=urlsplit(route.request.url).path.lstrip('/') or 'index.html'
    path=(BASE/name).resolve()
    if BASE not in path.parents or not path.is_file():
        return await route.fulfill(status=404,body='')
    mime='text/javascript' if path.suffix in ['.js','.mjs'] else mimetypes.guess_type(name)[0]
    await route.fulfill(body=path.read_bytes(),content_type=mime or 'application/octet-stream')

SHELL=MOCK+"""
problems.push(...Array.from({length:42},(_,i)=>({id:i<22?'K'+String(i+1).padStart(3,'0'):'N'+(1+Math.floor((i-22)/5))+'.'+(26+(i-22)%5),title:i?'Example '+(i+1):'A long title for a new mathematical investigation on a small screen',prompt:'How many different ways can you choose two colours from five?',source_type:'original_authored'})));
window.checks={opens:0,attempts:0,played:0};
supabase.functions.invoke=async(name,{body})=>{
 if(name==='submit-problem-attempt'){
    window.checks.attempts++;
    if(window.failOnce){window.failOnce=false;return {error:{message:'Offline'}};}
    return {data:{ok:true,correct:null,independent_credit:false}};
 }
 if(body.played_view_id){window.checks.played++; return {data:{ok:true}}}
 window.checks.opens++;
 return {data:{ok:true,solution_text:'A short test explanation.',spoken_script:'Read the narration here.',video_url:'/fixture.mp4',video_view_id:'00000000-0000-4000-a000-000000000001'}};
};
"""
async def exercise(browser, width):
    context=await browser.new_context(viewport={'width':width,'height':851},has_touch=True,service_workers='block')
    await context.route("http://127.0.0.1:8765/**",respond)
    await context.route('https://**/*',lambda route:route.abort())
    await context.route('**/supabase-client.js*',lambda route:route.fulfill(content_type='application/javascript',body=SHELL))
    page=await context.new_page()
    page.set_default_timeout(8000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(e.name))
    await page.goto('http://127.0.0.1:8765/index.html?view=challenges', wait_until='domcontentloaded')
    select=page.locator('[data-choice]')
    await expect(select.locator('option')).to_have_count(42)
    await expect(page.locator('#summitBoot')).to_be_hidden()
    await expect(page.locator('[data-replay]')).to_be_hidden()
    assert await page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    field=page.locator('.challenge-study textarea')
    await field.fill('draft')
    await page.locator('.challenge-study input').check()
    await page.locator('[data-next]').tap()
    await expect(select).to_have_value('K002')
    await expect(field).to_have_value('')
    await select.select_option('K001')
    await expect(field).to_have_value('draft')
    await expect(page.locator('.challenge-study input')).to_be_checked()
    submit=page.locator('.challenge-study button[type=submit]')
    await page.evaluate('window.failOnce=true')
    await submit.tap()
    await expect(submit).to_be_enabled()
    await expect(field).to_have_value('draft')
    await expect(page.locator('[data-replay]')).to_be_hidden()
    await submit.tap()
    await expect(page.locator('.ch-count')).to_have_text('1 of 42 answered')
    await expect(page.locator('form')).to_be_hidden()
    assert await page.evaluate('checks.opens===0 && checks.played===0')
    await page.locator('[data-replay]').tap()
    await expect(page.locator('[data-solution]')).to_contain_text('A short test explanation')
    film=page.locator('.worked-solution-film')
    assert await page.evaluate('checks.opens===1 && checks.played===0')
    await film.dispatch_event('error')
    await page.get_by_role('button',name='Reload film').tap()
    assert await page.evaluate('checks.opens===2 && checks.played===0')
    for _ in range(2): await film.dispatch_event('playing')
    assert await page.evaluate('checks.played===1 && checks.attempts===2')
    assert await page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    await select.select_option('N4.30')
    await expect(page.locator('[data-replay]')).to_be_hidden()
    await expect(page.locator('[data-solution]')).to_be_empty()
    await select.select_option('K001')
    await expect(page.locator('[data-saved]')).to_contain_text('draft')
    await expect(page.locator('form')).to_be_hidden()
    await page.locator('#menuToggle').tap()
    await page.locator('[data-menu-action=review]').tap()
    await page.get_by_text('Extra challenge practice',exact=True).tap()
    await select.select_option('K001')
    await expect(page.locator('[data-saved]')).to_contain_text('draft')
    await page.locator('#menuToggle').tap()
    await page.locator('[data-menu-action=challenges]').tap()
    await expect(page.get_by_role('heading',name='Extra challenges')).to_be_visible()
    await expect(select).to_have_value('K002')
    assert await page.evaluate('fixture.progress.completed_sessions===0 && fixture.records.length===0')
    assert not errors, errors
    await context.close()
    print('PASS',browser.browser_type.name,width,flush=True)

async def main():
    async with async_playwright() as pw:
        for engine in [pw.chromium,pw.webkit]:
            browser=await engine.launch(**({'channel':'chrome'} if engine==pw.chromium else {}))
            try:
                for width in [320,390,768,1366]:await exercise(browser,width)
            finally: await browser.close()
if __name__=='__main__':asyncio.run(main())

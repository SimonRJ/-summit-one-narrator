"""Read-only release smoke tests through GitHub Pages."""
from playwright.sync_api import sync_playwright,expect
import re
site='https://simonrj.github.io/-summit-one-narrator/'
with sync_playwright() as pw:
    for engine,width,height in [('chromium',1366,768),('webkit',390,844),('webkit',768,1024)]:
        b=(pw.chromium.launch(channel='chrome') if engine=='chromium' else pw.webkit.launch())
        p=b.new_page(viewport={'width':width,'height':height},has_touch=True,is_mobile=engine=='webkit')
        p.set_default_timeout(35000)
        p.goto(site,wait_until='domcontentloaded')
        expect(p.locator('#signIn')).to_be_enabled(timeout=30000)
        expect(p.locator('#loginName')).to_be_visible()
        expect(p.locator('#password')).to_be_visible()
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
        p.goto(site+'review/course-progress.html',wait_until='domcontentloaded')
        expect(p.locator('#completion')).to_have_attribute('aria-valuetext', re.compile(r'64% .*745 of 1154'),timeout=20000)
        p.goto(site+'lesson-introduction-videos.html',wait_until='domcontentloaded')
        expect(p.locator('#introProgress')).to_have_text('283 of 283 lesson introductions available',timeout=20000)
        assert p.locator('#introGallery li').count()==283
        for n in [6,11,79,209,274,370]:
            p.locator('#filmSearch').fill(str(n))
            expect(p.locator('#introGallery li:visible')).to_have_count(1)
            p.locator('#introGallery li:visible a').click()
            p.wait_for_selector('[data-time]')
            v=p.locator('#introFilm')
            v.evaluate('e=>{e.muted=true}')
            button=p.locator('button[data-time]').nth(2)
            t=float(button.get_attribute('data-time'))
            button.tap()
            p.wait_for_function("t=>{let v=document.querySelector('#introFilm');return !v.paused && !v.seeking && v.videoWidth>0 && v.currentTime>t+.15 && v.currentTime<t+12}",arg=t)
            v.evaluate('e=>e.pause()')
            p.locator('.transcript summary').click()
            expect(p.locator('.transcript p').first).to_be_visible()
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            print(engine,width,'lesson',n,'chapter jump and transcript passed',flush=True)
            p.go_back(wait_until='domcontentloaded')
            expect(p.locator('#filmSearch')).to_have_value(str(n),timeout=15000)
        b.close()

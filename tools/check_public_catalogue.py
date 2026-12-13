"""Verify catalogue availability, direct links and recovery at touch and desktop widths."""
import argparse
import asyncio
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlparse

from playwright.async_api import async_playwright, expect
from public_film_catalogue import load_published_studies


ROOT = Path(__file__).resolve().parents[1]
CATALOGUE = load_published_studies(ROOT / 'data')
GUIDES = CATALOGUE['lessons']
ALTERNATE = 'https://github.com/SimonRJ/-summit-one-narrator/releases/download/test-edition/'
# Exercise a pending and an external-only film even after all 283 films ship.
# Omit these two real lesson slots only in the isolated browser fixture.
PENDING_ID, VERIFIED_ID = 'S109', 'S117'
OMITTED = {PENDING_ID, VERIFIED_ID, 'S209'}
VISIBLE_RECORDED_IDS = set(GUIDES) - OMITTED
COURSE = json.loads((ROOT / 'data/sessions-372.json').read_text(encoding='utf8'))['sessions']
LESSON_SLOTS = [row['slot'] for row in COURSE if row['type'] == 'LESSON']
RECORDED_ID = 'S102' if 'S102' in GUIDES else next(iter(GUIDES))
PENDING_SLOT, VERIFIED_SLOT = int(PENDING_ID[1:]), int(VERIFIED_ID[1:])


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


async def exercise(page, base):
    mode = 'healthy'
    external_release = asyncio.Event()
    loads = []
    gallery = page.locator('#introGallery')
    film = page.locator('#introFilm')
    status = page.locator('#introStatus')
    retry = page.get_by_role('button', name='Reload lesson')
    async def fixture(route):
        req = route.request
        url = urlparse(req.url)
        if url.path.endswith(('/data/recorded-studies.json', '/data/published-lesson-films.json')):
            response = await route.fetch()
            data = await response.json()
            guides = data['lessons']
            if mode == 'full-library':
                if url.path.endswith('/data/published-lesson-films.json'):
                    # The first six lessons have standalone players. Create only
                    # the remaining catalogue rows needed for this gallery test.
                    for slot in LESSON_SLOTS:
                        key = f'S{slot:03}'
                        if slot > 6 and key not in GUIDES:
                            guides[key] = {'title': f'Catalogue example {slot}', 'seconds': 90,
                                           'release': 'https://example.invalid/study/'}
            else:
                for key in OMITTED:
                    guides.pop(key, None)
            if mode == 'separate-release' and 'S137' in guides:
                guides['S137']['release'] = ALTERNATE
            return await route.fulfill(json=data)
        if url.hostname == 'raw.githubusercontent.com':
            if mode == 'slow-external':
                await external_release.wait()
            if mode == 'offline' or not url.path.endswith('/lesson-intros-live.json'):
                return await route.abort()
            return await route.fulfill(json={'version':1, 'entries':[
                {'id':PENDING_ID,'title':'Under review','seconds':80,'status':'checking'},
                {'id':VERIFIED_ID,'title':'Verified example','seconds':125,'status':'verified'},
                {'id':RECORDED_ID,'title':'Older external edition','seconds':125,'status':'verified'}
            ]})
        if req.resource_type == 'media':
            loads.append(url.path)
            return await route.abort()
        if url.hostname != '127.0.0.1':
            return await route.abort()
        await route.continue_()

    async def visit(path):
        await page.goto(base+path, wait_until='domcontentloaded')
    async def fits():
        assert await page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1')
        for rect in await page.locator('main a:visible, main button:visible, summary:visible').evaluate_all(
                'elements => elements.map(e=>[e.getBoundingClientRect().left,e.getBoundingClientRect().right])'):
            assert -1 <= rect[0] and rect[1] <= page.viewport_size['width']+1, rect
    await page.route('**/*',fixture)
    await visit('lesson-introduction-videos.html')
    await expect(gallery.locator(f'li[data-intro-slot="{VERIFIED_SLOT}"]')).to_contain_text('Verified example')
    await expect(gallery.locator(f'li[data-intro-slot="{PENDING_SLOT}"]')).to_contain_text("Technique guide")
    recorded_row = gallery.locator(f'li[data-intro-slot="{int(RECORDED_ID[1:])}"]')
    await expect(recorded_row).to_contain_text(GUIDES[RECORDED_ID]['title'])
    await expect(recorded_row).not_to_contain_text('Older external edition')
    local_count = 6 + len(VISIBLE_RECORDED_IDS)
    await expect(page.locator('#introProgress')).to_have_text(f'{local_count+1} of 283 lesson introductions available')
    await fits()
    await visit(f'watch-lesson-intro.html?slot={PENDING_SLOT}')
    await expect(status).to_contain_text('No lesson introduction is published')
    await expect(film).to_be_hidden()
    await expect(retry).to_be_hidden()
    alternative = page.locator('#introStudyGuide')
    await expect(alternative).to_contain_text('A route keeps some history')
    openings = {item['slot']: item['example'] for filename in ('read-watch-practise', 'read-watch-practise-later')
                for item in json.loads((ROOT / 'data' / (filename + '.json')).read_text())['lessons']}
    opening = openings[PENDING_SLOT]
    await expect(alternative).to_contain_text(opening['prompt'])
    await alternative.get_by_text('Show the working', exact=True).click()
    await expect(alternative.locator('details[open] li')).to_have_text(opening['steps'])
    await expect(alternative.locator('a[href^="offline-reader"]')).to_have_count(0)
    await expect(alternative.locator('a')).to_have_attribute('href', 'watch-t14-2.html')
    await alternative.locator('a').click()
    await expect(page.locator('h1')).to_be_visible()
    await page.evaluate('slot => localStorage.setItem("summit-one-reading:" + slot, "1")', PENDING_SLOT)
    await visit(f'watch-lesson-intro.html?slot={PENDING_SLOT}')
    reading = alternative.get_by_role('link', name='Read this session’s worked example')
    await expect(reading).to_have_attribute('href', f'offline-reader.html?slot={PENDING_SLOT}')
    await reading.click()
    await expect(page.locator('#readerLesson')).to_have_value(str(PENDING_SLOT))
    await expect(page.locator('#reading')).to_contain_text('A route keeps some history')
    assert not any(PENDING_ID in url for url in loads)
    # Simulate a missing S209 with the original S094 fallback. Never present
    # the earlier film as S209's own, or unlock the S209 offline reading.
    await visit('watch-lesson-intro.html?slot=209')
    figure = openings[209]['figure']
    await expect(alternative.locator('img')).to_have_attribute('src', figure['src'])
    await expect(alternative.locator('img')).to_have_attribute('alt', figure['alt'])
    await expect(alternative.locator('a[href*="slot=94"]')).to_contain_text('related film')
    await expect(alternative.locator('a[href^="offline-reader"]')).to_have_count(0)
    # The recorded film and transcript must be usable while the secondary
    # catalogue request is still outstanding. Navigation can finish afterwards.
    mode = 'slow-external'
    await visit(f'watch-lesson-intro.html?slot={int(RECORDED_ID[1:])}')
    try:
        await expect(page.locator('#introTitle')).to_have_text(GUIDES[RECORDED_ID]['title'], timeout=3000)
        await expect(page.locator('#introContents')).to_be_visible(timeout=3000)
    finally:
        external_release.set()
    await expect(page.locator('#introNavigation a[rel="next"]')).to_be_visible()
    mode = 'healthy'
    recorded_release = GUIDES[RECORDED_ID].get('release') or CATALOGUE['release']
    await expect(film.locator('source')).to_have_attribute('src', f'{recorded_release}{RECORDED_ID}.mp4')
    await visit(f'watch-lesson-intro.html?slot={VERIFIED_SLOT}')
    await expect(page.locator('#introTitle')).to_have_text('Verified example')
    await expect(page.locator('#introGuideStatus')).to_be_visible()
    await expect(alternative).to_be_visible()
    await expect(retry).to_be_visible()
    mode='offline'
    await visit('lesson-introduction-videos.html')
    await expect(page.locator('#introProgress')).to_contain_text('The full catalogue could not be loaded.')
    await expect(gallery.locator('li')).to_have_count(len(LESSON_SLOTS))
    await visit(f'watch-lesson-intro.html?slot={VERIFIED_SLOT}')
    await expect(status).to_contain_text('Reconnect')
    await expect(film).to_be_hidden()
    await expect(retry).to_be_visible()
    await fits()
    mode='healthy'
    await retry.click()
    await expect(page.locator('#introTitle')).to_have_text('Verified example')
    mode = 'separate-release'
    for slot, release in [(137, ALTERNATE), (138, GUIDES['S138'].get('release') or CATALOGUE['release'])]:
        await visit(f'watch-lesson-intro.html?slot={slot}')
        await expect(film.locator('source')).to_have_attribute('src', f'{release}S{slot}.mp4')
        await expect(film).to_have_attribute('poster', f'{release}S{slot}-poster.jpg')
    mode = 'full-library'
    await visit('lesson-introduction-videos.html')
    await expect(page.locator('#introProgress')).to_have_text('283 of 283 lesson introductions available')
    await expect(gallery.locator('li')).to_have_count(len(LESSON_SLOTS))
    slots = await gallery.locator('li a[href]').evaluate_all(
        """links => links.map(a => {
          const url = new URL(a.href);
          const standalone = url.pathname.match(/watch-intro-s(\\d+)\\.html$/);
          return Number(standalone ? standalone[1] : url.searchParams.get('slot'));
        })""")
    assert slots == LESSON_SLOTS
    await fits()
    finder = page.get_by_label('Find a lesson')
    await finder.fill('S209')
    await expect(gallery.locator('li:visible')).to_have_count(1)
    await expect(gallery.locator('li:visible')).to_contain_text(GUIDES['S209']['title'])
    await finder.fill('divisibility')
    await expect(gallery.locator('li:visible').first).to_contain_text('Divisibility')
    await finder.fill('room with no results')
    await expect(gallery.locator('li:visible')).to_have_count(0)
    await expect(page.locator('#introProgress')).to_contain_text('No matches')
    await page.locator('#clearSearch').click()
    await expect(gallery.locator('li:visible')).to_have_count(283)
    await visit('watch-lesson-intro.html?slot=209')
    await expect(page.locator('#introTitle')).to_have_text(GUIDES['S209']['title'])
    await expect(page.locator('#introNavigation a[rel="next"]')).to_have_attribute('href','watch-lesson-intro.html?slot=211')
    await visit('watch-lesson-intro.html?slot=0')
    await expect(status).to_contain_text('Choose a lesson')
    await expect(alternative).to_be_hidden()
    for slot in range(1,7):
        # Allow the module to replace this entry before the initial DOM has loaded.
        await page.goto(base+f'watch-lesson-intro.html?slot={slot:03}', wait_until='commit')
        await expect(page).to_have_url(base+f'watch-intro-s{slot:03}.html')
        await expect(page.locator('button[data-time]')).to_have_count(7)
        await expect(page.locator('video[controls][playsinline]')).to_be_visible()
        await page.locator('.transcript summary').click()
        await expect(page.locator('.transcript p').first).to_be_visible()
        await fits()

async def main(engine):
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=ROOT))
    Thread(target=server.serve_forever,daemon=True).start()
    try:
        async with async_playwright() as playwright:
            browser=await (playwright.chromium.launch(channel='chrome') if engine=='chromium' else playwright.webkit.launch())
            try:
                for width,height in ((320,720),(390,844),(1024,768)):
                    page=await browser.new_page(viewport={'width':width,'height':height},has_touch=True,service_workers='block')
                    await exercise(page,f'http://127.0.0.1:{server.server_port}/')
                    await page.close()
                    print(engine,width,'catalogue and player recovery passed',flush=True)
            finally:
                await browser.close()
    finally:
        server.shutdown()
        server.server_close()

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--engine',choices=['chromium','webkit'],required=True)
    asyncio.run(main(parser.parse_args().engine))

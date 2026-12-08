"""Verify a reviewed film on its public, active and completed learner routes."""
import argparse
import asyncio
import hashlib
import json
import re
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urljoin

from playwright.async_api import async_playwright, expect

from browser_lesson_fixed import MOCK
from content.recorded_practice import apply_recorded_film
from public_film_catalogue import load_published_studies

ROOT = Path(__file__).resolve().parents[1]
PROFILES = {
    'iphone-portrait': ('iPhone 13', False),
    'iphone-landscape': ('iPhone 13', True),
    'ipad-portrait': ('iPad (gen 7)', False),
    'ipad-landscape': ('iPad (gen 7)', True),
    'pc': ('Desktop Chrome', False),
}


async def fits(page):
    dims = await page.evaluate("""() => {
      const el = document.querySelector('.lesson-screen-stage');
      const footer = document.querySelector('.lesson-screen-footer');
      const r = footer?.getBoundingClientRect();
      return {overflow: document.documentElement.scrollWidth - innerWidth,
        stageOverflow: el ? el.scrollWidth - el.clientWidth : 0,
        footerBottom: r ? r.bottom : 0, footerTop: r ? r.top : 0, height: innerHeight};
    }""")
    assert dims['overflow'] <= 2 and dims['stageOverflow'] <= 2, dims
    assert dims['footerTop'] >= -2 and dims['footerBottom'] <= dims['height'] + 2, dims


AUTHORED_TEXT = """node => {
    const copy = node.cloneNode(true);
    for (const math of copy.querySelectorAll('[data-math-source]')) {
      const source = math.dataset.mathSource;
      const annotation = math.querySelector('.katex-mathml annotation[encoding="application/x-tex"]');
      if (math.getAttribute('aria-label') !== source ||
          (annotation ? annotation.textContent !== math.dataset.tex :
            !math.classList.contains('math-fallback') || math.textContent !== source))
        throw Error('Rendered mathematics differs from its preserved source');
      // KaTeX contains both accessible MathML and visual HTML. Compare the one
      // exact authored expression, rather than their combined textContent.
      math.replaceWith(document.createTextNode(source));
    }
    return copy.textContent;
  }"""


async def expect_bridge(page, bridge):
    await page.wait_for_function("""expected => {
      const node = document.querySelector('.rwl-bridge');
      if (!node) return false;
      const authoredText = """ + AUTHORED_TEXT + """;
      return authoredText(node).trim() === 'As you watch: ' + expected.trim();
    }""", arg=bridge, timeout=20000)


async def verify_media(page, player, movie, seconds):
    await player.wait_for()
    await page.wait_for_function("""([id, url]) => {
      const v = document.getElementById(id);
      return v?.currentSrc === url && !v.error && v.readyState >= 1;
    }""", arg=[await player.get_attribute('id'), movie], timeout=60000)
    actual = await player.evaluate('v => [v.videoWidth, v.videoHeight, v.duration, v.controls]')
    assert actual[:2] == [1920, 1080] and abs(actual[2] - seconds) < .15 and actual[3], actual


async def verify_progress(page, player, start):
    await page.wait_for_function("""([id, t]) => {
      const v = document.getElementById(id);
      return !v.error && !v.paused && !v.seeking && v.readyState >= 2
        && v.currentTime > t + .65 && v.currentTime < t + 5;
    }""", arg=[await player.get_attribute('id'), start], timeout=30000)


async def full_frame(player):
    # An advancing, decoded movie can still be clipped by a scrolling parent.
    frame = await player.evaluate("""v => {
      const r = v.getBoundingClientRect();
      let left = 0, right = innerWidth, top = 0, bottom = innerHeight;
      for (let p = v.parentElement; p; p = p.parentElement) {
        const style = getComputedStyle(p), box = p.getBoundingClientRect();
        if (style.overflowX !== 'visible') { left = Math.max(left, box.left); right = Math.min(right, box.right); }
        if (style.overflowY !== 'visible') { top = Math.max(top, box.top); bottom = Math.min(bottom, box.bottom); }
      }
      return {width:r.width, height:r.height, horizontal:Math.max(0,left-r.left,r.right-right),
        vertical:Math.max(0,top-r.top,r.bottom-bottom)};
    }""")
    assert frame['width'] > 0 and frame['height'] > 0, frame
    assert frame['horizontal'] <= 2 and frame['vertical'] <= 2, frame
    return frame


async def play_inline(page, player):
    await player.evaluate('async v => { v.muted = true; await v.play(); }')
    await verify_progress(page, player, 0)
    await player.evaluate('v => v.pause()')


async def capture_worked_example(player, guide, output):
    # Capture a decoded teaching frame at the learner's actual inline size.
    chapter = guide['chapters'][-2]
    end = guide['chapters'][-1]['start']
    span = end - chapter['start']
    target = chapter['start'] + .62 * span
    settle = min(2.6, .18 * span)
    await player.evaluate('v => v.play()')
    for _ in range(2):
        stamp = await player.evaluate("""(v, [target, settle, end]) => new Promise(resolve => {
          let handle;
          // A remote seek can start a redirected byte-range request even when
          // WebKit reports the whole movie buffered. Match metadata's allowance.
          const timer = setTimeout(() => { v.cancelVideoFrameCallback(handle); resolve(null); }, 60000);
          function frame(now, metadata) {
            const t = metadata.mediaTime;
            if (!v.seeking && t >= target + settle && t < end) {
              clearTimeout(timer);
              resolve(t);
            } else {
              handle = v.requestVideoFrameCallback(frame);
            }
          }
          handle = v.requestVideoFrameCallback(frame);
          v.currentTime = target;
        })""", [target, settle, end])
        if stamp is not None:
            break
    assert stamp is not None, f"Could not decode the selected frame for {chapter['title']}"
    await player.screenshot(path=output / 'worked-example.png')
    await player.evaluate('v => v.pause()')
    return {'chapter':chapter['title'], 'decoded_media_time':stamp}


async def verify(site, lesson, profile, digest, output, *, consumer_slot=None):
    gallery_slot = int(lesson[1:])
    slot = gallery_slot if consumer_slot is None else consumer_slot
    catalog = load_published_studies(ROOT / 'data')
    guide = catalog['lessons'][lesson]
    bridge = guide['bridge']
    if slot != gallery_slot:
        consumers = [row for filename in ('read-watch-practise.json', 'read-watch-practise-later.json')
                     for row in json.loads((ROOT/'data'/filename).read_text())['lessons']
                     if row['slot'] == slot]
        assert len(consumers) == 1, f'Unknown or ambiguous consumer slot {slot}'
        consumer = consumers[0]
        earlier = consumer['movie']
        apply_recorded_film(consumer,catalog)
        assert consumer['videoId'] == lesson and consumer['filmUse'] == 'technique'
        bridge = guide['bridge'] if earlier != consumer['movie'] else consumer['bridge']
    base = guide.get('release') or catalog['release']
    stem = guide.get('fileStem', lesson)
    movie = urljoin(site, base + stem + '.mp4')
    poster = urljoin(site, base + stem + '-poster.jpg')
    digest = digest or guide.get('sha256')
    assert digest and re.fullmatch('[0-9a-f]{64}', digest), 'Supply the exact SHA-256 of the reviewed master'
    with urlopen(movie, timeout=90) as response:
        delivered = hashlib.file_digest(response, 'sha256').hexdigest()
    assert delivered == digest, (delivered, digest)
    output.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as pw:
        name, landscape = PROFILES[profile]
        device = dict(pw.devices[name])
        engine = device.pop('default_browser_type')
        if profile == 'pc':
            device['viewport'] = {'width': 1440, 'height': 900}
            device['screen'] = dict(device['viewport'])
        if landscape:
            for key in ('viewport', 'screen'):
                if key in device:
                    rect = device[key]
                    device[key] = {'width': rect['height'], 'height': rect['width']}
        browser = await (pw.webkit.launch() if engine == 'webkit' else pw.chromium.launch(channel='chrome'))
        context = await browser.new_context(**device, service_workers='block')
        # A measured public-route trace took 40 s to reach DOM readiness:
        # HTML and the imported font stylesheet each took about 20 s.
        # Keep action, grading and playback deadlines independent of navigation.
        context.set_default_navigation_timeout(60000)
        # Use the existing in-memory course backend. Test both outcomes using dummy responses.
        fixture = MOCK.replace("correct:true,independent_credit:", "correct:body.answer_text!=='fixture-miss',independent_credit:")
        assert fixture != MOCK
        await context.route('**/supabase-client.js*', lambda r: r.fulfill(body=fixture, content_type='application/javascript'))
        await context.route('https://*.supabase.co/**', lambda r: r.abort())
        await context.add_init_script("""
          const args = new URLSearchParams(location.search);
          const slot = Number(args.get('fixtureSlot') || 1);
          const replay = args.get('view') === 'review';
          const done = replay ? slot : slot-1;
          window.fixture = {
            records: replay ? [{session_number:slot, immutable:true, completed_at:'2026-01-01T00:00:00Z',
              answers:{}, evidence:{}, working:{}, summary:{}}] : [], attempts:[], exams:[], writes:[], fail:false,
            progress:{completed_sessions:done, current_session:done+1, xp:0, rank:0, state:{}}
          };
        """)
        page = await context.new_page()
        try:
            await page.goto(site + 'lesson-introduction-videos.html', wait_until='domcontentloaded')
            row = page.locator(f'li[data-intro-slot="{gallery_slot}"] a')
            await expect(row).to_contain_text(guide['title'], timeout=20000)
            await row.click()
            await expect(page.locator('#introTitle')).to_have_text(guide['title'], timeout=20000)
            await expect(page.locator('#introTranscript p')).to_have_text(guide['transcript'])
            player = page.locator('#introFilm')
            assert await player.evaluate('v=>v.poster') == poster
            await verify_media(page, player, movie, guide['seconds'])
            chapters = page.locator('#introChapters button')
            await expect(chapters).to_have_count(len(guide['chapters']))
            await fits(page)
            for i, chapter in enumerate(guide['chapters']):
                button = chapters.nth(i)
                await expect(button).to_contain_text(chapter['title'])
                await button.click()
                await verify_progress(page, player, chapter['start'])
            full = profile == 'iphone-portrait' and slot == gallery_slot
            if full:
                await chapters.first.click()
                await verify_progress(page, player, 0)
                assert await player.evaluate('v => !v.muted && v.volume > 0 && v.playbackRate === 1')
                await page.wait_for_function("document.getElementById('introFilm').ended",
                                             timeout=(guide['seconds'] + 40) * 1000)
            await page.goto(site + f'?fixtureSlot={slot}', wait_until='domcontentloaded')
            await page.locator('#continue').click()
            await expect_bridge(page, bridge)
            diagram = page.locator('.rwl-opening-figure')
            if await diagram.count():
                await diagram.evaluate('async figure => { await figure.decode(); }')
                await expect(diagram).to_be_visible()
                assert await diagram.evaluate('figure => figure.naturalWidth > 0 && figure.naturalHeight > 0')
            await fits(page)
            await page.screenshot(path=output / 'read.png')
            cue = page.locator('.rwl-bridge')
            if profile.startswith('iphone'):
                await cue.scroll_into_view_if_needed()
            if lesson == 'S008':
                await full_frame(cue)
            forward = page.locator('[data-screen-next]')
            await forward.click()
            player = page.locator('#openingVideo')
            await verify_media(page, player, movie, guide['seconds'])
            assert await player.evaluate('v=>v.poster') == poster
            active_frame = await full_frame(player)
            await play_inline(page, player)
            worked_example = await capture_worked_example(player, guide, output)
            await fits(page)
            await page.screenshot(path=output / 'watch.png')
            await forward.click()
            for answer, correct in [('fixture-answer', True), ('fixture-miss', False)]:
                form = page.locator('.rwl-form')
                await form.wait_for()
                await expect(page.locator('.rwl-solution')).to_be_hidden()
                await expect(forward).to_be_disabled()
                await form.locator('input').fill(answer)
                await form.locator('button').click()
                await expect(forward).to_be_enabled()
                await expect(form.locator('input')).to_be_disabled()
                saved = await page.evaluate("Object.values(fixture.records[0].answers).at(-1).correct")
                assert saved == correct, (answer, saved)
                if not correct:
                    await page.locator('.rwl-rethink summary').click()
                    await expect(page.locator('.rwl-rethink p')).to_be_visible()
                await fits(page)
                if correct:
                    await forward.click()
            await page.screenshot(path=output / 'practice.png')
            await page.goto(site + f'?fixtureSlot={slot}&view=review', wait_until='domcontentloaded')
            row = page.locator(f'[data-review-session="{slot}"]')
            await row.locator(':scope > summary').click()
            before = await page.evaluate('JSON.stringify([fixture.records, fixture.progress, fixture.writes])')
            await row.locator(f'button[data-video-session="{slot}"]').click()
            player = page.locator('#replayIntroVideo')
            await verify_media(page, player, movie, guide['seconds'])
            assert await player.evaluate('v=>v.poster') == poster
            notebook_frame = await full_frame(player)
            await play_inline(page, player)
            assert await page.evaluate('JSON.stringify([fixture.records, fixture.progress, fixture.writes])') == before
            await page.screenshot(path=output / 'replay.png')
            result = {'slot':slot, 'profile':profile, 'engine':engine, 'viewport':device['viewport'], 'site':site,
                      'sha256':digest, 'film':movie, 'duration':guide['seconds'], 'chapters':len(guide['chapters']),
                      'normal_speed_unmuted_to_ended':full, 'practice_grading':'isolated fixture',
                      'immutable_replay':True, 'active_frame_css_pixels':active_frame,
                      'notebook_frame_css_pixels':notebook_frame, 'worked_example':worked_example}
            (output / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
            print(json.dumps(result), flush=True)
        except Exception as error:
            # Diagnostics must never replace the original failed assertion.
            failure = {'type': type(error).__name__, 'error': str(error), 'url': page.url,
                       'lesson': lesson, 'slot': slot, 'profile': profile}
            try:
                failure['videos'] = await asyncio.wait_for(page.locator('video').evaluate_all(
                    'videos => videos.map(v => ({src: v.currentSrc, time: v.currentTime, ready: v.readyState, '
                    'paused: v.paused, seeking: v.seeking, ended: v.ended, error: v.error?.code}))'
                ), timeout=5)
            except Exception as diagnostic_error:
                failure['video_diagnostic_error'] = str(diagnostic_error)
            try:
                await page.screenshot(path=output / 'failure.png', timeout=5000)
            except Exception as diagnostic_error:
                failure['screenshot_error'] = str(diagnostic_error)
            print('Stopped at', json.dumps(failure), flush=True)
            try:
                (output / 'failure.json').write_text(json.dumps(failure, indent=2) + '\n')
            except OSError as diagnostic_error:
                print('Could not save failure diagnostic:', diagnostic_error, flush=True)
            raise
        finally:
            await browser.close()


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--lesson', required=True)
    p.add_argument('--site', required=True)
    p.add_argument('--profile', required=True, choices=PROFILES)
    p.add_argument('--sha256')
    p.add_argument('--consumer-slot', type=int, help='Check a later lesson assigned this film as a technique example')
    p.add_argument('--output', required=True, type=Path)
    args = p.parse_args()
    asyncio.run(verify(args.site.rstrip('/') + '/', args.lesson, args.profile, args.sha256, args.output,
                       consumer_slot=args.consumer_slot))

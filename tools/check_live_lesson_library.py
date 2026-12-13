"""Read-only deployment check. Run from the reviewed Pages commit."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib, json, sys, time
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://simonrj.github.io/-summit-one-narrator/'
GITHUB = 'https://github.com/SimonRJ/-summit-one-narrator/releases/download/'
def read(url, start=None):
    assert url.startswith((SITE, GITHUB))
    headers = {'User-Agent':'Summit-One-release-check'}
    if start is not None:
        headers['Range'] = f'bytes={start}-{start+31}'
    for attempt in range(4):
        try:
            with urlopen(Request(url, headers=headers), timeout=65) as response:
                data = response.read()
                if start is None:
                    assert response.status == 200
                else:
                    assert response.status == 206
                    assert response.headers['Content-Range'].startswith(f'bytes {start}-{start+31}/')
                return data
        except Exception:
            if attempt == 3:
                raise
            time.sleep(3 * (attempt + 1))

def checked_file(path):
    data = read(SITE + path + '?release=' + sys.argv[1])
    assert data == (ROOT / path).read_bytes(), path + ' does not match the release'
    return data

def check_movie(item):
    key, url, expected = item
    data = read(url)
    assert data[4:8] == b'ftyp' and hashlib.sha256(data).hexdigest() == expected, key
    middle = len(data) // 2
    assert read(url,middle) == data[middle:middle+32], key
    return len(data)

if __name__ == '__main__':
    for path in ['index.html','app-main.js','sw.js','course-menu-ui.js','notebook-challenges.js','challenge-study.css',
                 'lesson-introduction-media.js',
                 'lesson-introduction-library.js','watch-lesson-intro.html','lesson-introduction-videos.html',
                 'docs/lesson-introduction-review-register-20261116.csv','lesson-video-review-list.html']:
        checked_file(path)
    release=json.loads(checked_file('review/lesson-library-20261213.json'))
    catalog=json.loads(checked_file('data/recorded-studies.json'))
    catalog['lessons'].update(json.loads(checked_file('data/published-lesson-films.json'))['lessons'])
    sessions=json.loads(checked_file('data/sessions-372.json'))['sessions']
    movies=[]
    for s in sessions:
        if s['type']!='LESSON':
            continue
        k=f"S{s['slot']:03d}"
        if s['slot']<=6:
            movies.append((k, SITE+'media/'+k+'-Intro.mp4', release['standalone_sha256'][k]))
            continue
        g=catalog['lessons'][k]
        stem=g.get('release') or catalog['release']
        movies.append((k,stem+g.get('fileStem', k)+'.mp4',g['sha256']))
    assert len(movies) == len({m[2] for m in movies}) == 283
    print('Pages files match. Checking 283 lesson films, 72 companions and the welcome.', flush=True)
    assert len(release['companions']) == 72
    for key, info in release['companions'].items():
        assert info['path'].startswith('media/'+key+'.mp4')
        movies.append((key,SITE+info['path'],info['sha256']))
    movies.append(('welcome', SITE+release['welcome']['path'],release['welcome']['sha256']))
    with ThreadPoolExecutor(max_workers=5) as pool:
        size=0
        for index, count in enumerate(pool.map(check_movie, movies),1):
            size+=count
            if index%20==0: print(index,'movie hashes and seeks checked',flush=True)
    print('All 356 current movies passed SHA-256 and streaming checks.',size,'bytes')

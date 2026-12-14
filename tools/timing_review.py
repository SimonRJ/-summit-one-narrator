"""Resolve authored phrases in public lesson films. Only times and word counts are emitted."""
import json, sys, os, re, tempfile, hashlib, subprocess, time
from pathlib import Path
from urllib.request import Request,urlopen
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher
import numpy as np
from faster_whisper import WhisperModel
root=Path.cwd()
sys.path.insert(0,str(root/'production/t01-studio'))
from prepare_audio import align,caption_cues

def read(name):return json.loads((root/name).read_text())
reg=read('data/recorded-studies.json')
reg['lessons'].update(read('data/published-lesson-films.json')['lessons'])
ids=read('review/timing-queue.json')
assert len(ids)==len(set(ids))<=200
shard=int(os.environ["LANE"])
keys=sorted(ids)[shard::10]
def fetch(url):
    assert url.startswith(('https://github.com/SimonRJ/-summit-one-narrator/releases/download/','https://simonrj.github.io/-summit-one-narrator/media/'))
    for i in range(3):
        try:
            with urlopen(Request(url,headers={'User-Agent':'SummitOne-Timed-Text'}),timeout=60) as r:
                return r.read()
        except Exception as e:
            if getattr(e,'code',0)==404 or i==2:raise
            time.sleep(2)
def get(key):
    g=reg['lessons'][key]
    url=(g.get('release') or reg['release'])+g.get('fileStem',key)
    text=' '.join(' '.join(g['transcript']).split())
    try:
        data=fetch(url+'.vtt').decode('utf8').replace('\r','')
        times=lambda s:sum([3600,60,1][i]*float(p) for i,p in enumerate(s.split(':')))
        spans=[(round(times(a)*1000),round(times(b)*1000),t.strip()) for a,b,t in re.findall(r'([0-9:.]+) --> ([0-9:.]+)\n(.+)',data)]
        if text==' '.join(x[2] for x in spans) and spans[-1][1]<=g['seconds']*1000+50 and spans[-1][1]>=g['seconds']*1000-9000:
            return [key,'authored',[[a,b,len(t.split())] for a,b,t in spans]]
    except Exception:pass
    movie=fetch(url+'.mp4')
    assert hashlib.sha256(movie).hexdigest()==g['sha256']
    with tempfile.TemporaryDirectory() as d:
        f=Path(d)/'guide.mp4';f.write_bytes(movie)
        pcm=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-i',str(f),'-map','0:a','-ac','1','-ar','16000','-f','f32le','-'])
    return key,'speech',np.frombuffer(pcm,dtype=np.float32)
def transcribe(key,wave,model):
    g=reg['lessons'][key]
    text=' '.join(g['transcript'])
    result,_=model.transcribe(wave,language='en',word_timestamps=True,condition_on_previous_text=False,beam_size=3)
    heard=[w for s in result for w in s.words or []]
    words,match=align(text,heard,0,g['seconds'])
    assert match>80,match
    # Keep the authored text in sequence. Interpolate a clipped or inaudible boundary only.
    cues=caption_cues(words)
    if ' '.join(' '.join(c['text'] for c in cues).split())!=' '.join(text.split()):
        from prepare_audio import caption_phrases
        groups=[];sentence=[]
        for w in words:
            sentence.append(w)
            if w['text'].endswith(('.','?','!')):
                groups.extend(caption_phrases(sentence));sentence=[]
        if sentence:groups.extend(caption_phrases(sentence))
        cues=[dict(start=z[0]['start'],end=z[-1]['end'],text=' '.join(w['text'] for w in z)) for z in groups]
    assert sum(len(c['text'].split()) for c in cues)==len(text.split())
    return [key,match,[[round(x['start']*1000),round(x['end']*1000),len(x['text'].split())] for x in cues]]
model=None
with ThreadPoolExecutor(max_workers=3) as pool:
    tasks={k:pool.submit(get,k) for k in keys}
    for k in keys:
        try:
            item=tasks[k].result()
            if item[1]=='speech':
                if model is None:model=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=3)
                item=transcribe(k,item[2],model)
            print('TIME_MAP',json.dumps(item,separators=(',',':')),flush=True)
        except Exception as e: print('UNAVAILABLE',k,type(e).__name__,str(e)[:120],flush=True)

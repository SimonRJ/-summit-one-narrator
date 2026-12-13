"""Record and draw staged editions. No learner release, exam writes or public media."""
import base64,hashlib,json,os,re,sys,subprocess,tempfile,traceback,time
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request,urlopen
ROOT=Path(__file__).resolve().parents[1]
WORK=Path(os.environ['RUNNER_TEMP'])/'private-history'
WORK.mkdir(mode=0o700,exist_ok=True)
BUCKET='summit-one-challenge-review'
def digest(b):return hashlib.sha256(b).hexdigest()
def access(route,data=None,raw=False):
    assert route.startswith(('/rest/v1/','/storage/v1/'))
    secret=os.environ['SUPABASE_SERVICE_ROLE_KEY']
    headers={'apikey':secret,'Content-Type':'application/json'}
    if secret.startswith('ey'):headers['Authorization']='Bearer '+secret
    if isinstance(data,bytes):
        headers.update({'Content-Type':'video/mp4','x-upsert':'false'})
    elif data is not None:data=json.dumps(data).encode()
    for i in range(4):
        try:
            req=Request('https://dyidjdagwdvsczudkryt.supabase.co'+route,headers=headers,data=data)
            with urlopen(req,timeout=90) as res:
                content=res.read()
                return content if raw else json.loads(content) if content else None
        except HTTPError as exc:
            if i==3 or exc.code<500:raise RuntimeError('Transfer rejected') from None
        except OSError:
            if i==3:raise
        time.sleep(2**i)
def fetch(film):
    payload=access('/rest/v1/rpc/read_history_cut',{'code':film})
    assert len(payload)==1
    item=payload[0]
    assert item['film']==film and re.fullmatch('[a-f0-9]{64}',item['edition'])
    if access('/rest/v1/protected_history_renders?select=sha&film=eq.'+film+'&edition=eq.'+item['edition']):
        print(film,'already verified',flush=True)
        return
    guide=item['guide']
    (WORK/(film+'.json')).write_text(json.dumps(item))
    print(film,'source verified',flush=True)
def record(film):
    sys.path.insert(0,str(ROOT/'production/t01-studio'))
    import synth
    from animate_challenge import produce
    item=json.loads((WORK/(film+'.json')).read_text())
    words=item['guide']['speech']
    assert len(words)==4
    private=WORK/film
    private.mkdir(exist_ok=True)
    synth.BUILD=private
    path=ROOT/'production/scripts/PRIVATE.json'
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps({'scenes':[{'narration':s} for s in words]}))
    synth.record_scenes([('PRIVATE',j) for j in range(1,5)],threads=4)
    takes=[]
    raw=hashlib.sha256()
    for j,word in enumerate(words,1):
        stem=private/('PRIVATE-%02d'%j)
        meta=json.loads(stem.with_suffix('.json').read_text())
        assert meta['reference_sha256']==synth.VOICE_SHA and meta['model_revision']==synth.MODEL_REVISION
        assert meta['narration_sha256']==digest(word.encode()) and meta['natural_speed']
        clip=stem.with_suffix('.wav').read_bytes()
        raw.update(clip)
        takes.append((word,clip,meta['duration_seconds']))
    movie,preview,seconds=produce(item['guide']['scenes'],takes,private)
    receipt={'film':film,'edition':item['edition'],'sha':digest(movie),'sound_sha':raw.hexdigest(),
        'seconds':seconds,'sheet':'\\x'+preview.hex()}
    (private/'receipt.json').write_text(json.dumps(receipt))
    path.unlink()
def verify(film):
    private=WORK/film
    if not (WORK/(film+'.json')).exists():return
    if not (private/'receipt.json').exists():raise ValueError('No export')
    proof=json.loads((private/'receipt.json').read_text())
    bucket=access('/storage/v1/bucket/'+BUCKET)
    assert bucket['id']==BUCKET and bucket['public'] is False
    assert proof['film']==film and 10<proof['seconds']<60
    b=(private/'clip.mp4').read_bytes()
    assert digest(b)==proof['sha']
    path='/storage/v1/object/'+BUCKET+'/'+film+'/'+digest(b)+'.mp4'
    try:access(path,b)
    except RuntimeError:pass
    assert digest(access(path,raw=True))==digest(b)
    access('/rest/v1/protected_history_renders',proof)
    print(film,'verified private movie',round(proof['seconds'],2),'s',flush=True)
def main():
    os.umask(0o077)
    phase=sys.argv[1]
    assert phase in ('fetch','record','verify')
    todo=json.loads((ROOT/'production/history-queue.json').read_text())
    lane=int(os.environ['LANE'])
    queue=todo['films'][lane::todo['lanes']]
    failed=0
    for film in queue:
        assert re.fullmatch(r'A[0-9]{3}',film)
        try:
            if phase=='fetch':fetch(film)
            if phase=='record' and (WORK/(film+'.json')).is_file():
                print('Recording',film,flush=True)
                os.environ['HF_HUB_DOWNLOAD_TIMEOUT']='120'
                os.environ['HF_HUB_ETAG_TIMEOUT']='45'
                for attempt in range(3):
                    start=time.monotonic()
                    with (WORK/(film+'.log')).open('wb') as f:
                        result=subprocess.run([sys.executable,'-u',str(Path(__file__).resolve()),'one',film],stdout=f,stderr=f,timeout=3450)
                    if not result.returncode or time.monotonic()-start>130 or attempt==2:break
                    print('Retrying startup',film,result.returncode,flush=True)
                    time.sleep(15+attempt*25)
                if result.returncode:
                    for line in (WORK/(film+'.log')).read_text(errors='ignore').splitlines()[-4:]:
                        status=re.match(r'([a-zA-Z.]{1,60}(?:Error|Exception)):',line)
                        if status:print('Recording status',status.group(1),flush=True)
                    for line in (WORK/(film+'.log')).read_text(errors='ignore').splitlines()[-20:]:
                        pos=re.search(r'/(history_studio|animate_challenge|synth)\.py", line (\d+)',line)
                        if pos:print('Location',*pos.groups(),flush=True)
                    raise RuntimeError('Incomplete recording')
                print('Encoded',film,flush=True)
            if phase=='verify':verify(film)
        except Exception as e:
            print('Stage failed',phase,film,type(e).__name__,[t.lineno for t in traceback.extract_tb(e.__traceback__) if t.filename==__file__],flush=True)
            failed+=1
    if failed:sys.exit(1)
if __name__=='__main__':
    if sys.argv[1]=='one':
        assert 'SUPABASE_SERVICE_ROLE_KEY' not in os.environ
        record(sys.argv[2])
    else:main()

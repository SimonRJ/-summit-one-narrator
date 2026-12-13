"""Rebuild private audio from identified source takes while retaining the full picture stream."""
import base64,json,sys,os,re,hashlib,array,subprocess,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from history_studio import access,digest,WORK,BUCKET
from urllib.request import Request,urlopen
OLD={"K007":"3467a78c99fece91931027274b126a56ed2d32fdc608456ecb20c8eec237909b","K013":"a0a21b8350765243b41efd63e001be52e7b4a6f6851fb63474b68becc561fbe7","N4.29":"565f1dc64dfc310f95b4f107703c0e54a3101a8cdcaf5da7fdf250878a80d440"}
LIVE='summit-one-protected-video'
def obj(bucket,file):
    return '/storage/v1/object/'+bucket+'/'+file
def read_movie(bucket,file,sha):
    b=access(obj(bucket,file),raw=True)
    assert digest(b)==sha
    return b
def board(k):
    row,=access('/rest/v1/protected_animation_boards?select=film_id,edition,approved_export,frames&film_id=eq.'+k)
    return row
def proof(k,edition,sha):
    one,=access('/rest/v1/protected_animation_proofs?select=edition,sha,duration,preview&film_id=eq.'+k+'&edition=eq.'+edition+'&sha=eq.'+sha)
    return one
def ff(*args,pcm=None):
    return subprocess.run(['ffmpeg','-v','error','-xerror','-nostdin',*args],input=pcm,check=True,capture_output=True).stdout
def frames(name):
    return ff('-i',str(name),'-map','0:v:0','-c','copy','-f','hash','-hash','sha256','pipe:1')
def fetch(k):
    b=board(k)
    assert b['approved_export']==OLD[k]
    src=read_movie(BUCKET,k+'/'+OLD[k]+'.mp4',OLD[k])
    assert read_movie(LIVE,k+'.mp4',OLD[k])==src
    (WORK/(k+'.mp4')).write_bytes(src)
    for i in range(1,1+len(b['frames'])):
        row,=access('/rest/v1/rpc/studio_animation_scene',{'p_film':k,'p_scene':i})
        take=base64.b64decode(row['recording'])
        assert digest(take)==row['digest']
        (WORK/(k+'-'+str(i)+'.flac')).write_bytes(take)
def remaster(k):
    assert 'SUPABASE_SERVICE_ROLE_KEY' not in os.environ and sys.byteorder=='little'
    signal=array.array('h')
    for i,take in enumerate(sorted(WORK.glob(k+'-*.flac')),1):
        a=array.array('h',ff('-i',str(take),'-ar','48000','-ac','1','-f','s16le','pipe:1'))
        n=math.ceil((len(a)+18000)/1600)*1600
        if k=='K007' and i==5:
            assert len(a)==445440
            # Give the first item of the list a clear onset. Preserve the pace of every word.
            cut=3000*48
            fade=20*48
            left,right=a[:cut+fade],a[cut-fade:]
            for j in range(2*fade):
                w=(1+math.cos(math.pi*j/(2*fade-1)))/2
                left[-2*fade+j]=round(left[-2*fade+j]*w)
                right[j]=round(right[j]*(1-w))
            a=left+array.array('h',[0])*(14400-2*fade)+right
        assert n>len(a)
        signal.extend(a)
        signal.extend([0]*(n-len(a)))
    src=WORK/(k+'.mp4')
    dst=WORK/(k+'-revised.mp4')
    assert digest(src.read_bytes())==OLD[k]
    ff('-i',str(src),'-f','s16le','-ar','48000','-ac','1','-i','pipe:0','-map','0:v:0','-map','1:a:0','-af','volume=-1.5dB','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(dst),pcm=signal.tobytes())
    assert frames(src)==frames(dst)
    ff('-i',str(dst),'-f','null','-')
    audio=array.array('f',ff('-i',str(dst),'-map','0:a:0','-f','f32le','pipe:1'))
    peak=max(map(abs,audio))
    assert .45<peak<.98
    assert abs(len(signal)-len(audio))<=1024
    streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(dst)]))['streams']
    assert abs(float(streams[0]['duration'])-float(streams[1]['duration']))<.04 and int(streams[0]['nb_frames'])*1600==len(signal)
    print('Measured',k,digest(dst.read_bytes()),round(peak,5),len(signal)//1600,flush=True)
def stage(k):
    b=board(k)
    assert b['approved_export']==OLD[k]
    prev=proof(k,b['edition'],OLD[k])
    new=(WORK/(k+'-revised.mp4')).read_bytes()
    sha=digest(new)
    name=k+'/'+sha+'.mp4'
    try:access(obj(BUCKET,name),new)
    except RuntimeError:pass
    assert read_movie(BUCKET,name,sha)==new
    try:access('/rest/v1/protected_animation_proofs',{**prev,'film_id':k,'sha':sha})
    except RuntimeError:pass
    assert proof(k,b['edition'],sha)['duration']==prev['duration']
def deliver(k,sha):
    assert re.fullmatch('[a-f0-9]{64}',sha) and sha!=OLD[k]
    b=board(k)
    assert b['approved_export']==sha
    assert proof(k,b['edition'],sha)['duration']==proof(k,b['edition'],OLD[k])['duration']
    original=read_movie(BUCKET,k+'/'+OLD[k]+'.mp4',OLD[k])
    new=read_movie(BUCKET,k+'/'+sha+'.mp4',sha)
    path=obj(LIVE,k+'.mp4')
    current=access(path,raw=True)
    if current==new:return
    assert current==original
    token=os.environ['SUPABASE_SERVICE_ROLE_KEY']
    headers={'apikey':token,'Content-Type':'video/mp4','Cache-Control':'max-age=60'}
    if token.startswith('ey'):headers['Authorization']='Bearer '+token
    req=Request('https://dyidjdagwdvsczudkryt.supabase.co'+path,headers=headers,data=new,method='PUT')
    with urlopen(req,timeout=100) as result:assert 200<=result.status<300
    assert read_movie(LIVE,k+'.mp4?version='+sha,sha)==new
    print('Matched reviewed file',k,sha,flush=True)
def verify(plan):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
    from check_current_editions import inspect
    rows=[]
    assert set(plan['reviewed'])==set(OLD)
    for k,sha in plan['reviewed'].items():
        assert board(k)['approved_export']==sha
        path=obj(LIVE,k+'.mp4?version='+sha)
        (WORK/(k+'.mp4')).write_bytes(read_movie(LIVE,k+'.mp4?version='+sha,sha))
        print('METRIC',json.dumps(inspect(k,path,sha),separators=(',',':')),flush=True)
        rows.append([k,sha])
    (WORK/'inputs.json').write_text(json.dumps(rows))
def main():
    os.umask(0o077)
    plan=json.loads((Path(__file__).resolve().parents[1]/'production/sound-finish.json').read_text())
    if sys.argv[1]=='process':
        if plan['step']=='review':
            for k in OLD:remaster(k)
        return
    for bucket in [BUCKET,LIVE]:assert access('/storage/v1/bucket/'+bucket)['public'] is False
    if sys.argv[1]=='verify':
        if plan['step']=='release':verify(plan)
        return
    if plan['step']=='review':
        for k in OLD:(fetch if sys.argv[1]=='fetch' else stage)(k)
    elif sys.argv[1]=='upload' and plan['step']=='release':
        assert set(plan['reviewed'])==set(OLD)
        for k in OLD:deliver(k,plan['reviewed'][k])
if __name__=='__main__':
    try:main()
    except Exception as error:
        import traceback
        print(type(error).__name__,[t.lineno for t in traceback.extract_tb(error.__traceback__) if t.filename==__file__])
        sys.exit(1)

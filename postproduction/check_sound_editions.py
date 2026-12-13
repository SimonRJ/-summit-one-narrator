"""Measure sample peaks and transcribe full editions with no text prompt. No approval writes."""
import base64,difflib,hashlib,itertools,json,os,re,subprocess,sys,contextlib,traceback
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from check_current_editions import films,access,read,root
work=Path(os.environ['RUNNER_TEMP'])/'private-history'
def fetch():
    ids=[]
    if os.environ['LANE']=='6':
        scripts={}
        for r in access('/rest/v1/protected_animation_boards?select=film_id,frames'):
            k=r['film_id']
            assert re.fullmatch('[KN][0-9.]+',k)
            scripts[k]=[access('/rest/v1/rpc/studio_animation_scene?select=speech',{'p_film':k,'p_scene':n+1})[0]['speech'] for n in range(len(r['frames']))]
    for k,url,sha in films():
        if k.startswith('S') and k!='S051':continue
        b=read(url) if url.startswith('https:') else access(url,raw=True)
        assert hashlib.sha256(b).hexdigest()==sha
        (work/(k+'.mp4')).write_bytes(b)
        if k.startswith('T'):
            src=root/'production/scripts'/(k+'.json')
            lines=[s['narration'] for s in json.loads(src.read_text())['scenes']] if src.exists() else []
        elif k.startswith(('N','K')):
            lines=scripts[k]
            assert len(lines) in (4,5)
        else:lines=[]
        ids.append([k,lines])
    (work/'input.json').write_text(json.dumps(ids))
def measure(k):
    def ff(*args):
        return subprocess.check_output(['ffmpeg','-nostdin','-loglevel','error','-i',str(work/(k+'.mp4')),*args,'pipe:1'],stderr=subprocess.DEVNULL)
    import numpy as np
    pcm=np.frombuffer(ff('-vn','-f','f32le'),dtype='<f4')
    peaks=np.flatnonzero(np.abs(pcm)>=1)
    longest=max(map(len,np.split(peaks,np.where(np.diff(peaks)!=1)[0]+1)),default=0)
    print('HEADROOM',k,round(float(np.max(np.abs(pcm))),5),len(peaks),longest,flush=True)
    if k=='welcome':
        p=subprocess.run(['ffmpeg','-nostdin','-i',str(work/(k+'.mp4')),'-vf','scale=320:180,blackdetect=d=0.3:pix_th=0.035','-an','-f','null','-'],capture_output=True,text=True,check=True)
        for left,right in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)',p.stderr):
            print('DARK',left,right,flush=True)
            if float(right)-float(left)>1:
                for t in [float(left)-1,float(left)+.6,float(right)+1]:
                    img=ff('-ss',str(t),'-frames:v','1','-vf','scale=380:-2','-c:v','mjpeg','-f','image2pipe')
                    print('WELCOME_FRAME',base64.b64encode(img).decode(),flush=True)
def score(model,k,lines):
    import numpy as np
    pcm=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(work/(k+'.mp4')),'-vn','-ac','1','-ar','16000','-f','f32le','pipe:1'],stderr=subprocess.DEVNULL)
    its,_=model.transcribe(np.frombuffer(pcm,dtype='<f4').copy(),language='en',beam_size=3,condition_on_previous_text=False,word_timestamps=False)
    spans=list(its)
    def words(s):return re.findall('[a-z0-9]+',s.lower())
    actual=words(' '.join(s.text for s in spans))
    expected=words(' '.join(lines))
    matcher=difflib.SequenceMatcher(None,expected,actual,autojunk=False)
    size=sum(x.size for x in matcher.get_matching_blocks())
    lost=max((b-a for op,a,b,c,d in matcher.get_opcodes() if op!='equal'),default=0)
    print('SPEECH',json.dumps([k,len(actual),len(expected),size,lost,round(spans[0].start,2),round(spans[-1].end,2)]),flush=True)
    if k=='welcome':
        for s in spans:
            if s.end>78 and s.start<98:print('WELCOME_TIMING',s.start,s.end,s.text,flush=True)
def main():
    os.umask(0o077)
    if sys.argv[1]=='fetch':return fetch()
    assert 'SUPABASE_SERVICE_ROLE_KEY' not in os.environ
    rows=json.loads((work/'input.json').read_text())
    for k,_ in rows:measure(k)
    from faster_whisper import WhisperModel
    model=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=4)
    for k,lines in rows:score(model,k,lines)
if __name__=='__main__':
    try:main()
    except Exception as e:
        if os.environ.get('LANE')!='6':traceback.print_exc()
        print('Check failure',type(e).__name__,[t.lineno for t in traceback.extract_tb(e.__traceback__) if t.filename==__file__])
        sys.exit(1)

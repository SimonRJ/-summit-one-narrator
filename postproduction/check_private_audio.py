"""Hash-bound private transcription for inspection. No publication or approval here."""
import sys,os,re,json,hashlib,subprocess,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from history_studio import access,BUCKET,WORK,digest
CHECK='/rest/v1/protected_history_sound_checks'
ENGINE='faster-whisper-1.2.1-base.en-cpu-beam5-v1'
def fetch():
    done={r['sha'] for r in access(CHECK+'?select=sha&engine=eq.'+ENGINE)}
    rows=access('/rest/v1/protected_history_renders?select=film,edition,sha&order=film')
    lane=int(os.environ['LANE'])
    todo=[]
    seen=set()
    for r in rows:
        k,sha=r['film'],r['sha']
        assert re.fullmatch(r'A\d{3}',k) and re.fullmatch(r'[a-f0-9]{64}',sha)
        if sha in done or int(k[1:])%4!=lane:continue
        cut,=access('/rest/v1/rpc/read_history_cut?select=edition',{'code':k})
        if cut['edition']!=r['edition']:continue
        data=access('/storage/v1/object/'+BUCKET+'/'+k+'/'+sha+'.mp4',raw=True)
        assert digest(data)==sha
        (WORK/(sha+'.mp4')).write_bytes(data)
        todo.append(r)
    (WORK/'inventory.json').write_text(json.dumps(todo))
    print('New verified editions',len(todo))
def analyse(model,r):
    import numpy as np
    src=WORK/(r['sha']+'.mp4')
    assert digest(src.read_bytes())==r['sha']
    def pcm(rate):
        return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-nostdin','-xerror','-i',str(src),'-vn','-ac','1','-ar',str(rate),'-f','f32le','pipe:1'],stderr=subprocess.DEVNULL),dtype='<f4').copy()
    signal=pcm(48000)
    power=np.sqrt(np.mean(np.square(signal[:len(signal)//480*480].reshape((-1,480))),axis=1))
    quiet=np.where(power<.0015)[0]
    pause=max((len(run) for run in np.split(quiet,np.where(np.diff(quiet)!=1)[0]+1)),default=0)
    levels=[round(len(signal)/48000,4),round(float(10*np.log10(np.mean(signal**2))),3),
            round(float(np.abs(signal).max()),4),int(np.sum(np.abs(signal)>=1)),round(pause/100,2)]
    segments,_=model.transcribe(pcm(16000),beam_size=5,language='en',condition_on_previous_text=False,temperature=0)
    times=[[round(x.start,2),round(x.end,2),x.text.strip()] for x in segments]
    assert times and len(times)<251
    (WORK/(r['sha']+'.result')).write_text(json.dumps({'timings':times,'levels':levels}))
def attach(rows):
    for r in rows:
        path=WORK/(r['sha']+'.result')
        if not path.exists():continue
        data=json.loads(path.read_text())
        report={**r,'engine':ENGINE,'timings':data['timings'],'levels':data['levels']}
        if access(CHECK+'?select=sha&sha=eq.'+r['sha']+'&engine=eq.'+ENGINE):continue
        access(CHECK,report)
        print('Inspected',r['film'],flush=True)
def main():
    os.umask(0o077)
    mode=sys.argv[1]
    if mode=='fetch':return fetch()
    items=json.loads((WORK/'inventory.json').read_text())
    if mode=='attach':return attach(items)
    assert mode=='analyse' and 'SUPABASE_SERVICE_ROLE_KEY' not in os.environ
    if not items:return
    from faster_whisper import WhisperModel
    for attempt in range(3):
        try:
            model=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=4)
            break
        except Exception:
            if attempt==2:raise
            time.sleep(30)
    failed=0
    for r in items:
        try:analyse(model,r)
        except Exception as exc:
            print(r['film'],type(exc).__name__)
            failed+=1
    if failed:sys.exit(1)
if __name__=='__main__':
    try:main()
    except Exception as exc:
        import traceback
        print('Incomplete',type(exc).__name__,[t.lineno for t in traceback.extract_tb(exc.__traceback__) if t.filename==__file__])
        sys.exit(1)

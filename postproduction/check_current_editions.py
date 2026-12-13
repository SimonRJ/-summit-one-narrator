"""Check every audio sample and video frame. A screen for defects, never editorial approval."""
import csv,os,re,json,sys,hashlib,tempfile,subprocess
from pathlib import Path
from urllib.request import Request,urlopen
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from check_live_lesson_library import read,SITE
sys.path.insert(0,str(root/'postproduction'))
from history_studio import access,BUCKET
def listed(name,column):
    with (root/'docs'/(name+'-review-register-20261116.csv')).open(encoding='utf-8-sig') as f:
        return [r['id'] for r in csv.DictReader(f) if r[column]!='final editorial review complete']
def films():
    load=lambda x:json.loads((root/x).read_text())
    lib=load('review/lesson-library-20261213.json')
    reg=load('data/recorded-studies.json')
    reg['lessons'].update(load('data/published-lesson-films.json')['lessons'])
    rows=[]
    for k in listed('lesson-introduction','individual_review'):
        g=reg['lessons'][k]
        rows.append((k,(g.get('release') or reg['release'])+g.get('fileStem',k)+'.mp4',g['sha256']))
    assert len(rows)==186
    for k in listed('teaching-video','review_status')+['welcome']:
        g=lib['welcome'] if k=='welcome' else lib['companions'][k]
        rows.append((k,SITE+g['path'],g['sha256']))
    assert len(rows)==215
    if int(os.environ['LANE'])>=6:
        for rec in access('/rest/v1/protected_animation_boards?select=film_id,approved_export&order=film_id'):
            k,s=rec['film_id'],rec['approved_export']
            assert re.fullmatch('[KN][0-9.]+',k) and re.fullmatch('[a-f0-9]{64}',s)
            rows.append((k,'/storage/v1/object/'+BUCKET+'/'+k+'/'+s+'.mp4',s))
        assert len(rows)==246
        return rows[215:]
    return rows[int(os.environ['LANE'])::6]
def inspect(k,url,sha):
    clip=read(url) if url.startswith('https:') else access(url,raw=True)
    assert hashlib.sha256(clip).hexdigest()==sha
    with tempfile.TemporaryDirectory() as folder:
        name=str(Path(folder)/'source.mp4')
        Path(name).write_bytes(clip)
        env={'PATH':os.environ['PATH'],'LC_ALL':'C'}
        streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',name],env=env,stderr=subprocess.DEVNULL))['streams']
        v,=[s for s in streams if s['codec_type']=='video']
        a,=[s for s in streams if s['codec_type']=='audio']
        vf='scale=320:180,blackdetect=d=0.3:pix_th=0.035,freezedetect=n=-55dB:d=3'
        af='silencedetect=n=-48dB:d=1.5,volumedetect'
        p=subprocess.run(['ffmpeg','-nostdin','-nostats','-xerror','-i',name,'-vf',vf,'-af',af,'-fps_mode','passthrough','-progress','pipe:1','-f','null','-'],capture_output=True,text=True,check=True,env=env)
        frames=int(re.findall(r'(?m)^frame=\s*(\d+)',p.stdout)[-1])
        assert frames==int(v['nb_frames']) and 'progress=end' in p.stdout
        def numbers(key):
            return [float(x) for x in re.findall(key+r'[:=] *(-?[\d.]+)',p.stderr)]
        def longest(key):
            values=numbers(key+'_duration')
            starts=numbers(key+'_start')
            if len(starts)>len(values):values.append(float(v['duration'])-starts[-1])
            return round(max(values,default=0),2)
        diff=lambda x:float(v[x])-float(a[x])
        drift=max(abs(diff('start_time')),abs(diff('start_time')+diff('duration')))
        return [k,sha,frames,round(float(v['duration']),3),v['width'],v['height'],round(drift,4),numbers('mean_volume')[-1],numbers('max_volume')[-1],longest('black'),longest('freeze'),longest('silence')]
if __name__=='__main__':
    errs=[]
    for k,url,sha in films():
        try:print('METRIC',json.dumps(inspect(k,url,sha),separators=(',',':')),flush=True)
        except Exception as e:
            print('Failed',k,type(e).__name__,flush=True)
            errs.append(k)
    if errs:sys.exit(1)

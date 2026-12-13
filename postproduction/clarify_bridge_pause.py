from pathlib import Path
def fix(p,ms=99385,margin=15):
    import math,array
    # The text names vertex A. Let it finish before the next sentence starts with nine.
    s=48
    p=array.array('h',p)
    a,b,c,d,e=[x*s for x in (96980,97110,ms,100640,100800)]
    for lo,hi in [(a,b),(d,e)]:assert max(map(abs,p[lo:hi]))<330
    w=margin*s
    first,second=p[b:c+w],p[c-w:d]
    for i in range(2*w):
        t=(1+math.cos(math.pi*i/(2*w-1)))/2
        first[-2*w+i]=round(first[-2*w+i]*t)
        second[i]=round(second[i]*(1-t))
    return p[:a].tobytes()+first.tobytes()+bytes((b-a+e-d-2*w)*2)+second.tobytes()+p[e:].tobytes()
import json,sys,subprocess,hashlib
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from check_live_lesson_library import read,GITHUB
def ff(*args,pcm=None):
    return subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror',*args],input=pcm,check=True,stdout=subprocess.PIPE).stdout
def sha(data):return hashlib.sha256(data).hexdigest()
def picture(name):return ff('-i',name,'-map','0:v:0','-c','copy','-f','hash','-hash','sha256','pipe:1')
guide=json.loads((root/'data/published-lesson-films.json').read_text())['lessons']['S291']
src=GITHUB+'lesson-library-cb86ecbeb91f/S291'
dst=GITHUB+'lesson-291-bridge-spacing/'
original=read(src+'.mp4')
assert sha(original)=='6477c112bd4ea6f10c6d795583434dcd8d9ca3f6026c971b79fdabe773265e7e'
Path('source.mp4').write_bytes(original)
Path('bridge').mkdir()
for suffix in ['.vtt','-poster.jpg']:
    data=read(src+suffix)
    if suffix=='.vtt':assert b'Nine minus two gives seven distinct lost routes.' in data
    else:assert data.startswith(b'\xff\xd8')
    Path('bridge/S291'+suffix).write_bytes(data)
raw=ff('-i','source.mp4','-vn','-ac','1','-ar','48000','-f','s16le','pipe:1')
output=fix(raw)
assert len(output)==len(raw) and output[:96980*96]==raw[:96980*96] and output[100800*96:]==raw[100800*96:]
file='bridge/S291.mp4'
ff('-i','source.mp4','-f','s16le','-ar','48000','-ac','1','-i','pipe:0','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',file,pcm=output)
assert picture('source.mp4')==picture(file)
ff('-i',file,'-f','null','-')
streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',file]))['streams']
assert int(streams[0]['nb_frames'])==4262 and abs(float(streams[1]['duration'])-142.066667)<.05
guide.update(id='S291',release=dst,sha256=sha(Path(file).read_bytes()))
Path('bridge/S291-guide.json').write_text(json.dumps(guide,ensure_ascii=False,indent=2)+'\n')
print('Identical video packets and caption file. Complete decoding passed.',guide['sha256'])

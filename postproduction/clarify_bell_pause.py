from pathlib import Path
def fix(p):
    # Move two short parts of surrounding pauses to the comma.
    # All audible words retain their original speed. No changes outside this sentence.
    s=96
    a,b,c,d,e=[ms*s for ms in (76330,76465,78578,79485,79610)]
    for x,y in [(a,b),(d,e)]: assert max(map(abs,memoryview(p[x:y]).cast('h')))<330
    return p[:a]+p[b:c]+bytes(b-a+e-d)+p[c:d]+p[e:]
import json,sys,subprocess,hashlib
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from check_live_lesson_library import read,GITHUB
def ff(*args,pcm=None):
    return subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror',*args],input=pcm,check=True,stdout=subprocess.PIPE).stdout
def sha(data):return hashlib.sha256(data).hexdigest()
def picture(name):return ff('-i',name,'-map','0:v:0','-c','copy','-f','hash','-hash','sha256','pipe:1')
guide=json.loads((root/'data/published-lesson-films.json').read_text())['lessons']['S310']
src=GITHUB+'lesson-library-1b037148b2e6/S310'
dst=GITHUB+'lesson-310-bell-spacing/'
original=read(src+'.mp4')
assert sha(original)=='7a928638c962368b7c0d57be5666e281ba08f6b9198b3ead34537155174f5b57'
Path('source.mp4').write_bytes(original)
Path('bell').mkdir()
for suffix in ['.vtt','-poster.jpg']:
    data=read(src+suffix)
    if suffix=='.vtt':assert b'Bell marks run from twelve to thirty, four in all.' in data
    else:assert data.startswith(b'\xff\xd8')
    Path('bell/S310'+suffix).write_bytes(data)
raw=ff('-i','source.mp4','-vn','-ac','1','-ar','48000','-f','s16le','pipe:1')
output=fix(raw)
assert len(output)==len(raw) and output[:76330*96]==raw[:76330*96] and output[79610*96:]==raw[79610*96:]
file='bell/S310.mp4'
ff('-i','source.mp4','-f','s16le','-ar','48000','-ac','1','-i','pipe:0','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',file,pcm=output)
assert picture('source.mp4')==picture(file)
ff('-i',file,'-f','null','-')
streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',file]))['streams']
assert int(streams[0]['nb_frames'])==4272 and abs(float(streams[1]['duration'])-142.4)<.05
guide.update(id='S310',release=dst,sha256=sha(Path(file).read_bytes()))
Path('bell/S310-guide.json').write_text(json.dumps(guide,ensure_ascii=False,indent=2)+'\n')
print('Identical video packets and caption file. Complete decoding passed.',guide['sha256'])

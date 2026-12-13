"""Phrase captions on the four private chapters. Keep the recorded sound and its original timing."""
from pathlib import Path
import array,io,json,os,sys,subprocess,math,re,traceback,functools
sys.path.insert(0,str(Path(__file__).resolve().parent))
from history_studio import access,WORK,BUCKET,digest
DIRECTORY='/storage/v1/object/'+BUCKET+'/'
API='/rest/v1/'
TABLE='protected_history_masters'
def fetch():
    assert access('/storage/v1/bucket/'+BUCKET)['public'] is False
    done={(r['film'],r['edition'],r['sha']) for r in access(API+TABLE+'?select=film,edition,sha')}
    current={r['film']:r['edition'] for r in access(API+'protected_history_cuts?selected=eq.true&select=film,edition')}
    ready=access(API+'protected_history_sound_checks?select=film,edition,sha,levels&order=film')
    assert len(current)==152
    rows=[]
    for r in ready:
        k,h,s=r['film'],r['edition'],r['sha']
        assert re.fullmatch('A[0-9]{3}',k) and re.fullmatch('[0-9a-f]{64}',s)
        if int(k[1:])%8!=int(os.environ['LANE']) or current[k]!=h or (k,h,s) in done:continue
        one,=access(API+'rpc/read_history_cut',{'code':k})
        assert one['film']==k and one['edition']==h
        data=access(DIRECTORY+k+'/'+s+'.mp4',raw=True)
        assert digest(data)==s
        (WORK/(k+'-in.mp4')).write_bytes(data)
        (WORK/(k+'.json')).write_text(json.dumps(dict(r,guide=one['guide'])))
        rows.append(k)
    (WORK/'queue.json').write_text(json.dumps(rows))
    print('Private source and sound check matched',len(rows),flush=True)
def guard(a,b,c=''):
    # Favour sentence boundaries, then clauses. Never strand part of a spoken number.
    if a.endswith(('.','?','!')):return -24
    if a.endswith((',',':',';')):return -12
    numbers=set('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million'.split())
    a,b,c=a.lower(),b.lower().strip('.,!?'),c.lower().strip('.,!?')
    if (a in numbers and b in numbers|{'and'} or c in numbers and a=='and' and b in numbers):return 500
    if a in {'a','an','for','the','of','to','at','in','and','with','from','each','one','by','through','plus','minus','times','is','has','per','into','between'}:return 24
    if b in {'and','so','while','giving','leaving','then','but','because','yet'}:return 0
    return 7
def groups(text,pixels):
    w=text.split()
    n=len(w)
    def cost(i):return guard(w[i-1],w[i],w[i-2] if i>1 else '') if 0<i<n else 0
    @functools.lru_cache(None)
    def width(a,b):return pixels(' '.join(w[a:b]))
    def best(a,b):
        if width(a,b)<=1100:return 0,[' '.join(w[a:b])]
        options=[(cost(j)+12*abs(width(a,j)-width(j,b))/1100,[' '.join(w[a:j]),' '.join(w[j:b])]) for j in range(a+1,b)
            if max(width(a,j),width(j,b))<=1100 and cost(j)<400]
        return min(options) if options else (10000,[])
    short=best(0,n)
    if short[1] and n<=17:result=[short[1]]
    else:
        choices=[]
        for i in range(4,n-3):
            if cost(i)>400:continue
            l,x=best(0,i)
            r,y=best(i,n)
            if x and y:choices.append((cost(i)*2+2*abs(n-2*i)+.4*(l+r),[x,y]))
        if choices:result=min(choices)[1]
        else:result=[short[1]]
    assert all(result) and ' '.join(sum(result,[]))==' '.join(w)
    return result
def ff(*args):
    return subprocess.run(['ffmpeg','-loglevel','error','-nostdin','-xerror',*args],check=True,capture_output=True).stdout
def soundhash(path):
    return ff('-i',str(path),'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','pipe:1')
def markers(path):
    # Use luma in each chapter indicator. Its onset is the first frame of the new scene.
    track=ff('-i',str(path),'-an','-vf','crop=160:2:560:16,format=gray','-pix_fmt','gray','-f','rawvideo','pipe:1')
    assert len(track)%320==0
    series=[sum(track[j+x]>130 for x in (21,60,99,138)) for j in range(0,len(track),320)]
    assert series==sorted(series) and set(series)=={1,2,3,4}
    return [series.index(i) for i in range(1,5)]+[len(series)]
def make_one(k):
    assert 'SUPABASE_SERVICE_ROLE_KEY' not in os.environ
    from animate_challenge import font,canvas,label
    from PIL import Image,ImageDraw
    src=WORK/(k+'-in.mp4')
    r=json.loads((WORK/(k+'.json')).read_text())
    assert r['film']==k and digest(src.read_bytes())==r['sha']
    guide=r.pop('guide')
    marks=markers(src)
    signal=array.array('h',ff('-i',str(src),'-vn','-ar','48000','-ac','1','-f','s16le','pipe:1'))
    assert abs(len(signal)-marks[-1]*1600)<=1024
    def energy(i):
        return sum(abs(x) for x in signal[max(0,i*1600-1600):i*1600+1600:8])/400
    length=functools.lru_cache(None)(font(33,False).getlength)
    pages=[]
    for index,(a,b,line) in enumerate(zip(marks,marks[1:],guide['speech'])):
        assert (b-a)>90
        parts=groups(line,length)
        def pane(lines,lo,hi):
            assert hi-lo>=40
            pages.append([index,lo,hi,lines])
        if len(parts)==2:
            pivot=a+(b-a-12)*len(' '.join(parts[0]).split())/len(line.split())
            low=max(a+45,math.ceil(pivot-18))
            high=min(b-50,math.floor(pivot+18))
            if low>high:low=high=max(a+42,min(b-42,round(pivot)))
            near=min(range(low,high+1),key=lambda i:math.log(1+energy(i))+.018*abs(i-pivot))
            pane(parts[0],a,near)
            pane(parts[1],near,b)
        else:pane(parts[0],a,b)
    # Redraw from the exact same primitives to avoid recompressing any previous picture.
    out=WORK/(k+'.mp4')
    overload=r.pop('levels')[3]>0
    ac=['-af','volume=-1.8dB','-c:a','aac','-b:a','192k'] if overload else ['-c:a','copy']
    cmd=['ffmpeg','-v','error','-nostdin','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','30','-i','pipe:0',
       '-i',str(src),'-map','0:v','-map','1:a','-c:v','libx264','-threads','3','-preset','veryfast','-crf','17',
       '-pix_fmt','yuv420p','-g','60',*ac,'-movflags','+faststart',str(out)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) as proc:
        try:
            for j,start,end,lines in pages:
                base,n=marks[j],marks[j+1]-marks[j]
                for f in range(start,end):
                    im=canvas(guide['scenes'][j],None,j,4,(f-base)/n,n/30)
                    d=ImageDraw.Draw(im)
                    for m,line in enumerate(lines):label(d,640,631+44*(m-(len(lines)-1)/2),line,33,1)
                    proc.stdin.write(im.tobytes())
        finally:proc.stdin.close()
        assert proc.wait()==0
    assert marks==markers(out)
    if not overload:assert soundhash(src)==soundhash(out)
    ff('-i',str(out),'-f','null','-')
    video,audio=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-show_streams','-of','json',str(out)],stderr=subprocess.DEVNULL))['streams']
    assert (video['width'],video['height'],video['r_frame_rate'],audio['codec_name'])==(1280,720,'30/1','aac')
    assert int(video['nb_frames'])==marks[-1] and abs(float(audio['duration'])-marks[-1]/30)<.06
    peak=max(map(abs,array.array('f',ff('-i',str(out),'-vn','-f','f32le','pipe:1'))))
    assert .25<peak<=1
    # One decoded picture during every caption, including the final solution.
    sheet=Image.new('RGB',(800,225*4))
    for j in range(4):
        items=[c for c in pages if c[0]==j]
        for h,c in enumerate(items if len(items)==2 else items+items):
            f=c[1]+round((c[2]-c[1])*(.65 if h==0 else .88))
            shot=ff('-ss',str(f/30),'-i',str(out),'-frames:v','1','-vf','scale=400:225','-c:v','png','-f','image2pipe','-')
            sheet.paste(Image.open(io.BytesIO(shot)),(h*400,j*225))
    jpg=io.BytesIO()
    sheet.save(jpg,format='JPEG',quality=80,optimize=True)
    r.update(master=digest(out.read_bytes()),frames=marks[-1],cues=pages,sheet='\\x'+jpg.getvalue().hex(),peak=round(peak,6),levelled=overload)
    (WORK/(k+'-result.json')).write_text(json.dumps(r))
    return [k,r['master']]
def store_one(k):
    r=json.loads((WORK/(k+'-result.json')).read_text())
    assert r['film']==k
    data=(WORK/(k+'.mp4')).read_bytes()
    assert digest(data)==r['master']
    path=DIRECTORY+k+'/'+r['master']+'.mp4'
    try:access(path,data)
    except RuntimeError:pass
    assert access(path,raw=True)==data
    access(API+TABLE,r)
def main(phase):
    if phase=='fetch':return fetch()
    success=[]
    failed=0
    if phase=='store':assert access('/storage/v1/bucket/'+BUCKET)['public'] is False
    for k in json.loads((WORK/'queue.json').read_text()):
        try:
            if phase=='make':success.append(make_one(k))
            elif phase=='store':store_one(k)
            else:raise ValueError()
            print('Matched',k,phase,flush=True)
        except Exception as e:
            print('Flag',k,type(e).__name__,[t.lineno for t in traceback.extract_tb(e.__traceback__) if t.filename==__file__],flush=True)
            failed+=1
    if phase=='make':(WORK/'inputs.json').write_text(json.dumps(success))
    if failed:sys.exit(1)
if __name__=='__main__':
    os.umask(0o077)
    try:main(sys.argv[1])
    except Exception as e:
        print('Failure',type(e).__name__,[t.lineno for t in traceback.extract_tb(e.__traceback__) if t.filename==__file__])
        sys.exit(1)

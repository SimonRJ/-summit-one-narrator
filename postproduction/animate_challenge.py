"""Draw private challenge animations from data-only storyboards. No remote code or assets."""
import functools, hashlib, io, json, math, os, re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FPS = 30
COLORS = ['#10233a','#f3f6f6','#66e4d0','#ffc565','#fb8a91','#8abfff','#34536f','#1a374f','#c2d5e6','#142a40']
def ink(n):
    return COLORS[n]

@functools.lru_cache(maxsize=128)
def font(n, bold):
    name = ('arialbd.ttf' if bold else 'arial.ttf') if os.name=='nt' else ('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')
    return ImageFont.truetype(name, n)

def label(d, x, y, value, size, color=1, w=1130, bold=False):
    value=str(value)
    while size>19 and font(size,bold).getlength(value)>w:
        size-=1
    f=font(size,bold)
    assert f.getlength(value)<=w+1, 'Label does not fit'
    d.text((x,y),value,font=f,anchor='mm',fill=ink(color))

def pages(text):
    # Caption changes at word boundaries. Allow a full line for long mathematical words.
    chunks=[]
    for sentence in re.split(r'(?<=[?.!]) +',text.strip()):
        buf=[]
        for word in sentence.split():
            if buf and font(33,False).getlength(' '.join(buf+[word]))>1120:
                chunks.append(' '.join(buf))
                buf=[]
            buf.append(word)
        if buf: chunks.append(' '.join(buf))
    result=[]
    while chunks:
        lines=[chunks.pop(0)]
        if chunks: lines.append(chunks.pop(0))
        result.append(lines)
    assert ' '.join(sum(result,[]))==' '.join(text.split())
    return result

def ease(t):
    x=min(1,max(0,t))
    return x*x*(3-2*x)

def canvas(scene, text, index, count, t, duration):
    im=Image.new('RGB',(1280,720),ink(0))
    d=ImageDraw.Draw(im)
    title, headline, objects=scene
    label(d,640,58,title,40,1,1070,True)
    d.rounded_rectangle((46,99,1234,491),23,fill=ink(9))
    for j in range(count):
        x=640+(j-(count-1)/2)*39
        d.rounded_rectangle((x-14,14,x+14,19),2,fill=ink(2 if j<=index else 6))
    for obj in objects:
        at,kind,col,*v=obj
        if t<at: continue
        progress=ease((t-at)*duration/.42)
        color=tuple(round(a+(b-a)*progress) for a,b in zip((20,42,64),bytes.fromhex(ink(col)[1:])))
        if kind=='t':
            x,y,txt,size,w=v
            if progress>0:
                label(d,x,y+round((1-progress)*10),txt,size,col,w,True)
        elif kind=='l':
            x,y,u,h,width=v
            d.line((x,y,x+(u-x)*progress,y+(h-y)*progress),color,width)
        elif kind=='b':
            x,y,w,h,r=v
            d.rounded_rectangle((x-w/2,y-h/2,x+w/2,y+h/2),r,color)
        elif kind=='o':
            x,y,r,width=v
            d.ellipse((x-r,y-r,x+r,y+r),fill=None if width else color,outline=color,width=width or 1)
        elif kind=='p':
            d.polygon([tuple(pt) for pt in v],fill=color)
        elif kind=='m':
            x,y,u,h,r,finish=v
            v1=ease((t-at)/(finish-at))
            x+=(u-x)*v1
            y+=(h-y)*v1
            d.ellipse((x-r,y-r,x+r,y+r),fill=color)
        else: raise ValueError('Invalid drawing primitive')
    label(d,640,532,headline,39,3,1160,True)
    d.line((80,570,1200,570),ink(6),2)
    if text is not None:
        parts=pages(text)
        stop=0
        for lines in parts:
            stop+=len(' '.join(lines).split())/len(text.split())
            if t<stop:break
        for n,line in enumerate(lines):
            label(d,640,631+44*(n-(len(lines)-1)/2),line,33,1)
    d.rectangle((50,697,1230,701),ink(6))
    d.rectangle((50,697,50+1180*(index+t)/count,701),ink(2))
    return im

def run(args,stdin=None):
    return subprocess.run(args,input=stdin,capture_output=True,check=True).stdout

def produce(scenes,takes,root):
    frames=[]
    audio=bytearray()
    assert len(scenes)==len(takes) and len(scenes) in (4,5)
    for scene,(words,flac,sec) in zip(scenes,takes):
        pcm=run(['ffmpeg','-loglevel','error','-xerror','-i','pipe:0','-ac','1','-ar','48000','-f','s16le','pipe:1'],flac)
        assert abs(len(pcm)/96000-float(sec))<.1
        assert max(abs(x) for x in memoryview(pcm).cast('h'))>500
        n=math.ceil((len(pcm)+36000)/3200)
        audio.extend(pcm.ljust(n*3200,b'\0'))
        frames.append(n)
    assert 10<sum(frames)/FPS<60
    (root/'audio.pcm').write_bytes(audio)
    out=root/'clip.mp4'
    args=['ffmpeg','-v','error','-nostdin','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r',str(FPS),
          '-i','pipe:0','-f','s16le','-ar','48000','-ac','1','-i',str(root/'audio.pcm'),'-c:v','libx264','-threads','3',
          '-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-g','60','-c:a','aac','-b:a','128k','-movflags','+faststart',str(out)]
    with subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) as proc:
        try:
            for i,n in enumerate(frames):
                for f in range(n):
                    img=canvas(scenes[i],takes[i][0],i,len(frames),f/n,n/FPS)
                    proc.stdin.write(img.tobytes())
        finally:
            proc.stdin.close()
        assert proc.wait()==0
    run(['ffmpeg','-v','error','-xerror','-i',str(out),'-f','null','-'])
    info=json.loads(run(['ffprobe','-v','error','-of','json','-show_streams',str(out)]))['streams']
    video,sound=info
    assert (video['codec_name'],video['width'],video['height'],video['r_frame_rate'],sound['codec_name'])==('h264',1280,720,'30/1','aac')
    assert int(video['nb_frames'])==sum(frames) and abs(float(sound['duration'])-sum(frames)/FPS)<.08
    sheet=Image.new('RGB',(800,225*len(frames)))
    for i,n in enumerate(frames):
        for j,pos in enumerate([.37,.89]):
            seconds=(sum(frames[:i])+n*pos)/FPS
            shot=run(['ffmpeg','-v','error','-ss',str(seconds),'-i',str(out),'-frames:v','1','-vf','scale=400:225','-c:v','png','-f','image2pipe','-'])
            sheet.paste(Image.open(io.BytesIO(shot)),(j*400,i*225))
    jpg=io.BytesIO()
    sheet.save(jpg,format='JPEG',quality=79,optimize=True)
    return out.read_bytes(),jpg.getvalue(),sum(frames)/FPS

if __name__=='__main__':
    # Local proofing only. Never place the private fixture in a Pages directory.
    data=json.loads(Path(sys.argv[1]).read_text(encoding='utf8'))
    dest=Path(sys.argv[2])
    dest.mkdir(exist_ok=True)
    for key,(scenes,lines) in data.items():
        strip=Image.new('RGB',(1280,180*len(scenes)))
        for i,(scene,words) in enumerate(zip(scenes,lines,strict=True)):
            for j,t in enumerate((.2,.43,.68,.94)):
                strip.paste(canvas(scene,words,i,len(scenes),t,10).resize((320,180)),(320*j,180*i))
        strip.save(dest/(key+'.png'))

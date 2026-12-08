"""Redraw the motion and seating demonstrations while copying their released AAC tracks."""
from bisect import bisect_right
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import subprocess
import sys
from urllib.request import urlopen

from PIL import Image, ImageDraw, ImageFont
import six_challenge_models
import five_reasoning_models

ROOT = Path(__file__).resolve().parents[2]
SOURCES = {
    "S052": ("4178da2ad5489a45f4ebbaca41d165a8f83b19e1ba8080b51fd68ea22f1ec3d2", 6, 9),
    "S060": ("fb25b5788f1e64268b728908080782467f0e3135ebb19ea566644670fdf80675", 6, 9),
    "S068": ("c742adb84b372626ddc5508484b7222568df32cba4e2c168fa62f78a215f5fdf", 6, 9),
    "S074": ("abb5a784da1090665a299512d44eca9e2a535e7fe0d85ad56570328638b320bb", 6, 9),
    "S142": ("b14cb396544c271e673d0dd1da99a3cb63ed55da51dd1317c4fa6e3c90b924e3", 6, 9),
    "S104": ("a50f53058499b90fa6807b50a2a6f66965ea200ac30a498bc703ad82fd9edf03", 6, 9),
    "S110": ("7b8ed0b7c56470437a5566881ef4c7c985f01f73516662783f5db0873d7d7ef3", 6, 9),
    "S115": ("50c70f1ab93e1b57b6e8aa9fdad92136065b1ba8111130f422e503c432f1f040", 6, 9),
    "S120": ("3ba73963ae640a329df74b54156b89af2bf94874dd2e4587f1ffd0252aa921f5", 6, 9),
    "S125": ("f7974e1536506edde1bef053110556315993e1b4d62f582432293da1ae7db265", 6, 9),
    "S143": ("4f118663eea36df0b803157b040143e1e758f12132ab95e234e8940402e7e7f2", 6, 9),
    "S129": ("f980f76a2fb978507081300137a4d9349417ef280a9f3bd6f487dcbd81b50f4e", 2, 9),
    "S134": ("88e71263974c4080ba24afe27be0ee132bbbba7ce84bb95655820b840e4ee97e", 6, 9),
}
BG, WHITE, GOLD, ICE = "#152834", "#f4f3e9", "#ffc46e", "#83d5de"
BASE = "https://github.com/SimonRJ/-summit-one-narrator/releases/download/lesson-introductions/"


@lru_cache()
def font(size):
    return ImageFont.truetype("DejaVuSans.ttf",size)


def label(d,xy,text,size=27,colour=WHITE):
    d.text(xy,text,font=font(size),fill=colour,anchor="lm")


def dot(d,x,y,r,colour):
    d.ellipse((x-r,y-r,x+r,y+r),fill=colour)


def clamp(x):
    return min(1,max(0,x))


def walkers(d,scene,p):
    title={2:"Two walkers close a 40 m gap",3:"Their distances add to 40 m",
           4:"The six-second head start",5:"Catch the first runner",
           6:"Start B six seconds after A",7:"First meeting, then another lap",
           8:"Verify the second meeting"}[scene]
    label(d,(46,53),title,39)
    if scene<6:
        head=scene>=4
        finish=13.5 if head else 4
        t=finish*clamp((p-.10)/.75)
        dist_a=(5 if head else 4)*t
        dist_b=max(0,9*(t-6)) if head else 40-6*t
        extent=75 if head else 40
        pos=lambda m: 120+930*m/extent
        for y,name,dist,col in [(230,"A",dist_a,ICE),(350,"B",dist_b,GOLD)]:
            label(d,(53,y),name,33,col)
            d.line((120,y,1050,y),fill="#597081",width=4)
            x=pos(dist)
            dot(d,x,y,14,col)
            label(d,(x-13,y-44),f"{dist:.1f} m",22,col)
        label(d,(75,462),f"Time since A started: {t:.1f} s")
        if head:
            label(d,(630,462),f"Time since B started: {max(0,t-6):.1f} s")
        else:
            label(d,(630,462),f"Gap: {max(0,dist_b-dist_a):.1f} m")
        if p>.86:
            msg="5 × 13.5 = 9 × 7.5 = 67.5 m" if head else "16 m + 24 m = 40 m"
            label(d,(75,535),msg,30)
    else:
        end=(6,48.75,93.75)[scene-6]
        start=(0,6,48.75)[scene-6]
        t=start+(end-start)*clamp((p-.12)/.75)
        x,y,r=300,318,184
        d.ellipse((x-r,y-r,x+r,y+r),outline="#678097",width=7)
        for k in range(12):
            theta=k*math.tau/12-math.pi/2
            dot(d,x+r*math.cos(theta),y+r*math.sin(theta),4,WHITE)
        for turns,col,rr in [(3*t/360,ICE,15),(-5*max(0,t-6)/360,GOLD,8)]:
            theta=math.tau*turns-math.pi/2
            dot(d,x+r*math.cos(theta),y+r*math.sin(theta),rr,col)
        label(d,(210,315),"360 m lap",31)
        label(d,(585,207),f"A clockwise: {3*t:.2f} m",29,ICE)
        label(d,(585,279),f"B anticlockwise: {5*max(0,t-6):.2f} m",29,GOLD)
        label(d,(585,362),f"Elapsed: {t:.2f} s",33)
        label(d,(585,428),f"Combined: {3*t+5*max(0,t-6):.2f} m",29)
        if p>.89:
            label(d,(585,511),("B starts here","First meeting","Second meeting")[scene-6],32,GOLD)


def seats(d,scene,p):
    label(d,(52,55),("Four more seats in each row","Pair the two ends","Share fourteen rows evenly")[scene-6],39)
    lengths=[5+4*i for i in range(14)]
    if scene==6:
        for i,n in enumerate(lengths):
            if p*16<i:
                break
            label(d,(38,126+29*i),str(i+1),19)
            for j in range(n):
                dot(d,95+j*14,126+29*i,5,ICE)
            label(d,(935,126+29*i),str(n),19)
    else:
        for i in range(7):
            small,big=lengths[i],lengths[-1-i]
            y=148+57*i
            label(d,(50,y),f"{i+1} + {14-i}",21)
            if scene==7:
                offset=66*(1-clamp(p*11-i*.65))
                for j in range(small):
                    dot(d,190+j*13,y,5,ICE)
                for j in range(big):
                    dot(d,190+(small+j)*13+offset,y,5,GOLD)
            else:
                moved=clamp(p*2.2-.22)
                for j in range(small+big):
                    side=0 if j<small else 1
                    shift=moved if small<=j<31 else 0
                    base_x=190+j*13
                    dot(d,base_x,y+(1-2*shift)*9 if side else y-9,5,GOLD if side else ICE)
                if moved==1:
                    d.line((190+31*13-6,y-18,190+31*13-6,y+18),fill=WHITE,width=2)
        if p>.70:
            label(d,(180,558),"7 pairs × 62 seats = 434" if scene==7 else "14 rows × 31 seats = 434",29)


def verify_math():
    t=(360-3*6)/Fraction(3+5)+6
    assert t==Fraction(195,4) and t+45==Fraction(375,4)
    assert 3*(t+45)+5*(t+45-6)==720 and 5*Fraction(27,2)==9*Fraction(15,2)
    rows=range(5,58,4)
    assert len(rows)==14 and sum(rows)==434 and all(a+b==62 for a,b in zip(rows,reversed(rows)))


def build(id,dest):
    verify_math()
    six_challenge_models.verify_math()
    five_reasoning_models.verify_math()
    models = {
        **six_challenge_models.MODELS,
        **five_reasoning_models.MODELS,
        "S129": (walkers,"Two runners on one track","Draw both runners at the second start. When do their distances first add to one full lap?"),
        "S134": (seats,"Pair the theatre rows","Pair the first and last seating rows. Why does moving both ends inward leave each pair total unchanged?"),
    }
    model,title,bridge=models[id]
    dest.mkdir(parents=True,exist_ok=True)
    expected,first,stop=SOURCES[id]
    release=BASE+id+"-Intro"+("-Illustrated" if id in five_reasoning_models.MODELS else "")
    source=dest/"original.mp4"
    guide_url=release+".json"
    if id in five_reasoning_models.MODELS:
        guide_url=("https://raw.githubusercontent.com/SimonRJ/-summit-one-narrator/refs/heads/lesson-intro-catalog/data/lesson-intros/"
                   +id+(".json" if id=="S142" else "-Illustrated.json"))
    with urlopen(guide_url) as response:
        guide=json.load(response)
    with urlopen(release+".mp4") as response:
        source.write_bytes(response.read())
    assert sha256(source.read_bytes()).hexdigest()==expected
    if id=="S142":
        reference=dest/"spoken-reference.mp4"
        with urlopen(BASE+id+"-Intro.mp4") as response:
            reference.write_bytes(response.read())
        assert sha256(reference.read_bytes()).hexdigest()==guide["sha256"]
        def waveform(file):
            return subprocess.check_output(["ffmpeg","-v","error","-i",str(file),"-map","0:a:0","-ac","1","-ar","16000","-f","s16le","-"])
        assert waveform(reference)==waveform(source),"Illustrated narration differs from its verified guide"
    else:
        assert expected==guide["sha256"]
    starts=[s["start"] for s in guide["scenes"]]
    start,end=starts[first],starts[stop]
    fps=15
    panel=dest/"panel.mp4"
    cmd=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1280x592","-r",str(fps),"-i","-","-c:v","libx264","-threads","2","-preset","veryfast","-crf","16","-pix_fmt","yuv420p",str(panel)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as writer:
        for k in range(math.ceil((end-start)*fps)+1):
            t=min(end-.00001,start+k/fps)
            scene=bisect_right(starts,t)-1
            progress=(t-starts[scene])/(starts[scene+1]-starts[scene])
            image=Image.new("RGB",(1280,592),BG)
            model(ImageDraw.Draw(image),scene,progress)
            writer.stdin.write(image.tobytes())
        writer.stdin.close()
        if writer.wait():
            raise RuntimeError("Diagram encoder failed")
    movie=dest/(id+".mp4")
    filters=f"[1:v]scale=1920:888,setpts=PTS+{start}/TB[p];[0:v][p]overlay=0:0:enable='gte(t,{start})*lt(t,{end})'[v]"
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(source),"-i",str(panel),"-filter_complex",filters,"-map","[v]","-map","0:a:0","-c:v","libx264","-crf","16","-preset","veryfast","-threads","3","-c:a","copy","-movflags","+faststart",str(movie)],check=True)
    def audio_hash(file):
        return subprocess.check_output(["ffmpeg","-v","error","-i",str(file),"-map","0:a:0","-c","copy","-f","hash","-hash","sha256","-"]).decode().strip()
    assert audio_hash(source)==audio_hash(movie)
    def video_frames(file):
        return int(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=nb_frames","-of","csv=p=0",str(file)]))
    assert video_frames(movie)==video_frames(source)
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(movie),"-f","null","-"],check=True)
    compare="[0:v]crop=1920:192:0:888[c];[1:v]crop=1920:192:0:888[r];[c][r]ssim"
    result=subprocess.run(["ffmpeg","-nostats","-i",str(movie),"-i",str(source),"-filter_complex",compare,"-an","-f","null","-"],capture_output=True,text=True,check=True)
    caption_ssim=float(re.search(r"All:([0-9.]+)",result.stderr)[1])
    assert caption_ssim>.99,caption_ssim
    guide["sha256"]=sha256(movie.read_bytes()).hexdigest()
    guide["bridge"]=bridge
    guide["title"]=title
    (dest/(id+"-guide.json")).write_text(json.dumps(guide,ensure_ascii=False))
    (dest/(id+"-qa.json")).write_text(json.dumps(dict(original=expected,master=guide["sha256"],audio_packet_hash=audio_hash(movie),frames=video_frames(movie),redrawn_seconds=[start,end],caption_strip_ssim=caption_ssim)))
    subprocess.run(["ffmpeg","-y","-v","error","-ss",str(end-2),"-i",str(movie),"-frames:v","1",str(dest/(id+"-poster.jpg"))],check=True)


if __name__=="__main__":
    build(sys.argv[1],Path(sys.argv[2]))

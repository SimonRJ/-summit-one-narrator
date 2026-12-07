"""Replace S127's incorrect scene and retain the performances in its other ten scenes."""
import json
import subprocess
from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen
import numpy as np

BASE="https://github.com/SimonRJ/-summit-one-narrator/releases/download/lesson-introductions/S127-Intro"
ORIGINAL="9f42ed723d349b5e4ccf3f7ce237169cc8b8961fa5b3d7a250e723388b51b7b1"
ROOT=Path(__file__).resolve().parents[2]


def probe(movie,stream,field):
    return subprocess.check_output(["ffprobe","-v","error","-select_streams",stream,"-show_entries","stream="+field,"-of","csv=p=0",str(movie)]).decode().strip()


def samples(movie):
    raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(movie),"-vn","-ac","1","-ar","16000","-f","f32le","-"])
    return np.frombuffer(raw,dtype="<f4")


def build():
    work=ROOT/"build/corner-edit"
    work.mkdir(parents=True,exist_ok=True)
    delivered=work/"S127.mp4"
    source=work/"original.mp4"
    source.write_bytes(urlopen(BASE+".mp4").read())
    guide=json.load(urlopen(BASE+".json"))
    assert sha256(source.read_bytes()).hexdigest()==guide["sha256"]==ORIGINAL
    scenes=guide["scenes"]
    assert len(scenes)==11 and "removing the corners" in guide["transcript"][5]
    insert=ROOT/"media/lesson-films/S127.mp4"
    newscript=json.loads((ROOT/"production/scripts/S127.json").read_text())["scenes"][0]["narration"]
    assert probe(source,"v:0","r_frame_rate")==probe(insert,"v:0","r_frame_rate")=="30/1"
    f1,f2=[round(scenes[i]["start"]*30) for i in (5,6)]
    count=int(probe(insert,"v:0","nb_frames"))
    total=int(probe(source,"v:0","nb_frames"))
    start,end,added=f1/30,f2/30,count/30
    delay=(count-f2+f1)/30
    vf=(f"[0:v]trim=end_frame={f1},setpts=PTS-STARTPTS[v1];[0:v]trim=start_frame={f2},setpts=PTS-STARTPTS[v3];"
        "[1:v]setsar=1,setpts=PTS-STARTPTS[v2];[v1][v2][v3]concat=n=3:v=1:a=0[v];"
        f"[0:a]atrim=end={start},asetpts=PTS-STARTPTS[a1];[1:a]apad,atrim=end={added},asetpts=PTS-STARTPTS[a2];"
        f"[0:a]atrim=start={end},asetpts=PTS-STARTPTS[a3];[a1][a2][a3]concat=n=3:v=0:a=1[a]")
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(source),"-i",str(insert),"-filter_complex_threads","2","-filter_complex",vf,
                    "-map","[v]","-map","[a]","-c:v","libx264","-threads","3","-crf","16","-preset","veryfast","-c:a","aac","-b:a","192k","-movflags","+faststart",str(delivered)],check=True)
    assert int(probe(delivered,"v:0","nb_frames"))==total+count-(f2-f1)
    # Compare the actual decoded audio of every retained performance, compensating only for the splice.
    old,new=samples(source),samples(delivered)
    correlations=[]
    for ix,scene in enumerate(scenes):
        if ix==5: continue
        beg=scene["start"]+.18
        stop=(scenes[ix+1]["start"] if ix+1<len(scenes) else total/30)-.18
        a=round(beg*16000); b=round(stop*16000)
        dest=round((beg+(delay if ix>5 else 0))*16000)
        corr=max(float(np.corrcoef(old[a:b],new[dest+lag:dest+lag+b-a])[0,1]) for lag in range(-4,5))
        assert corr>.985,(ix,corr)
        correlations.append(corr)
    guide["transcript"][5]=newscript
    for chapter in guide["chapters"]:
        if chapter["start"]>=scenes[6]["start"]:
            chapter["start"]=round(chapter["start"]+delay,3)
    guide["title"]="One corner, then six domino blocks"
    guide["bridge"]="Count the squares left after removing one corner. Which remainder rules out a covering by three-square pieces?"
    guide["sha256"]=sha256(delivered.read_bytes()).hexdigest()
    guide["seconds"]=(total+count-(f2-f1))/30
    reduced={k:guide[k] for k in ("id","title","bridge","sha256","seconds","chapters","transcript")}
    (work/"S127-guide.json").write_text(json.dumps(reduced))
    qa=dict(master=guide["sha256"],original=ORIGINAL,retained_scene_count=10,minimum_retained_speech_correlation=min(correlations),replacement_scene=6)
    (work/"S127-qa.json").write_text(json.dumps(qa))
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(start+added*.67),"-i",str(delivered),"-frames:v","1",str(work/"S127-poster.jpg")],check=True)


if __name__=="__main__":
    build()

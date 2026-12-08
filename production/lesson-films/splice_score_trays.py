"""Replace the opening pair and closing scene; keep the eight intervening performances."""
from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen
import json,subprocess
import numpy as np
from splice_one_corner import aac,packet_times,probe,samples

ROOT=Path(__file__).resolve().parents[2]
RELEASE="https://github.com/SimonRJ/-summit-one-narrator/releases/download/s125-score-trays-277e5d7d96f4/S125"
SOURCE_SHA="5bef6f37c12d31e8bc804742adb278f6469d1d6b05a0fb3dd65b5dcd0fac0ba4"
def run(args):
    subprocess.run(["ffmpeg","-v","error","-y",*map(str,args)],check=True)

def build():
    out=ROOT/"build/score-tray-edit"
    out.mkdir(exist_ok=True,parents=True)
    guide=json.load(urlopen(RELEASE+"-guide.json"))
    assert guide["sha256"]==SOURCE_SHA
    old=out/"old.mp4"
    old.write_bytes(urlopen(RELEASE+".mp4").read())
    assert sha256(old.read_bytes()).hexdigest()==SOURCE_SHA
    scenes=guide["scenes"]
    assert len(scenes)==11
    replacement=ROOT/"media/lesson-films/S125.mp4"
    new_scenes=json.loads((ROOT/"build/recording/timeline.json").read_text())["scenes"]
    words=json.loads((ROOT/"production/scripts/S125.json").read_text())["scenes"]
    assert len(new_scenes)==len(words)==3
    assert probe(old,"v:0","r_frame_rate")==probe(replacement,"v:0","r_frame_rate")=="30/1"
    a,b=[round(scenes[i]["start"]*30) for i in (2,10)]
    cut=round(new_scenes[2]["start"]*30)
    all_new=int(probe(replacement,"v:0","nb_frames"))
    picture=out/"picture.mp4"
    vf=(f"[0:v]trim=end_frame={cut},setsar=1,setpts=PTS-STARTPTS[a];"
        f"[1:v]trim=start_frame={a}:end_frame={b},setsar=1,setpts=PTS-STARTPTS[b];"
        f"[0:v]trim=start_frame={cut},setsar=1,setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=1:a=0[v]")
    run(["-i",replacement,"-i",old,"-filter_complex_threads",2,"-filter_complex",vf,"-map","[v]","-an","-c:v","libx264","-crf",16,"-threads",3,"-preset","veryfast",picture])
    rate=int(probe(old,"a:0","sample_rate")); channels=int(probe(old,"a:0","channels"))
    insert=out/"insert.m4a"
    run(["-i",replacement,"-vn","-ar",rate,"-ac",channels,"-c:a","aac","-b:a","192k",insert])
    original,added=aac(old),aac(insert)
    old_times,new_times=packet_times(old),packet_times(insert)
    def nearest(times,target):return min(range(len(times)),key=lambda i:abs(times[i]-target))
    i,j,k=nearest(old_times,a/30),nearest(old_times,b/30),nearest(new_times,cut/30)
    merged=out/"speech.aac"
    merged.write_bytes(b"".join(added[:k]+original[i:j]+added[k:]))
    movie=out/"S125.mp4"
    run(["-i",picture,"-itsoffset",new_times[0],"-f","aac","-i",merged,"-map","0:v:0","-map","1:a:0","-c","copy","-movflags","+faststart",movie])
    master=aac(movie)
    assert master[k:k+j-i]==original[i:j] and len(master)==len(added)+j-i
    assert int(probe(movie,"v:0","nb_frames"))==all_new+b-a
    old_sound,new_sound=samples(old,rate),samples(movie,rate)
    origin=round((packet_times(movie)[0]-old_times[0])*rate)+(k-i)*1024
    corr=[]
    for index in range(2,10):
        first=round((scenes[index]["start"]+.2)*rate)
        stop=round((scenes[index+1]["start"]-.2)*rate)
        corr.append(max(float(np.corrcoef(old_sound[first:stop],new_sound[first+origin+l:stop+origin+l])[0,1]) for l in range(-5,6)))
    assert min(corr)>.995,corr
    assert abs(origin/rate-(cut-a)/30)<.043
    duration=(all_new+b-a)/30
    assert abs(len(new_sound)/rate-duration)<.12
    guide["transcript"]=[words[0]["narration"],words[1]["narration"],*guide["transcript"][2:10],words[2]["narration"]]
    for chapter in guide["chapters"]:
        t=chapter["start"]
        if t>=scenes[10]["start"]-.01:chapter["start"]=(cut+b-a)/30
        elif t>=scenes[2]["start"]-.01:chapter["start"]=t+(cut-a)/30
        elif t>0:chapter["start"]=new_scenes[1]["start"]
    guide["seconds"]=duration
    guide["sha256"]=sha256(movie.read_bytes()).hexdigest()
    reduced={k:guide[k] for k in ("id","title","bridge","sha256","seconds","chapters","transcript")}
    (out/"S125-guide.json").write_text(json.dumps(reduced))
    qa=dict(master=guide["sha256"],original=SOURCE_SHA,retained_scene_count=8,retained_aac_packets=j-i,minimum_retained_speech_correlation=min(corr),replacement_scenes=[1,2,11])
    (out/"S125-qa.json").write_text(json.dumps(qa))
    run(["-ss",cut/30+25,"-i",movie,"-frames:v",1,out/"S125-poster.jpg"])
    run(["-xerror","-i",movie,"-f","null","-"])

if __name__=="__main__":build()

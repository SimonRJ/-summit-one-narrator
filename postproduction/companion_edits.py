"""Build three review candidates from exact public editions. Does not publish them."""
from pathlib import Path
from hashlib import sha256
from argparse import ArgumentParser
from subprocess import run

EXPECTED = {
    "T05.E": "03cb9bb88a00dcc3c778ad5be09441c2d38e6e3a6a0cdb0985d4b92458d33268",
    "T13.E": "c22b5a943d3d9211ca06bc610822d0a07ede170989dec1ba3c6524723cb50dc8",
    "T15.E": "e959a6d6dc691df18343f1c27734916e852cf67893e1c329dd41154ec1b1af9a"
}
FRAMES = {"T05.E":2203,"T13.E":2342,"T15.E":2237}

def build(ffmpeg,src,dest,key):
    source = src/(key+".mp4")
    if sha256(source.read_bytes()).hexdigest()!=EXPECTED[key]:
        raise ValueError("Unexpected input for "+key)
    target=dest/(key+".mp4")
    if target.resolve()==source.resolve():
        raise ValueError("Keep the published master separate")
    if key=="T15.E":
        # Replace just the clipped word with "pair" from the later parity argument.
        # Preserve "each group" and the complete original H.264 stream.
        filters=("[0:a]asplit=3[pre][word][post];"
            "[pre]atrim=end=22.778,asetpts=PTS-STARTPTS,afade=t=out:st=22.768:d=0.01[a];"
            "[word]atrim=start=42.506:end=42.818,asetpts=PTS-STARTPTS,"
            "afade=t=in:st=0:d=0.008,afade=t=out:st=0.29:d=0.022,apad=pad_dur=0.070[b];"
            "[post]atrim=start=23.16,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.012[c];"
            "[a][b][c]concat=n=3:v=0:a=1[out]")
        options=["-filter_complex",filters,"-map","0:v","-map","[out]","-c:v","copy","-c:a","aac","-b:a","192k"]
    else:
        # Hold only the drawing region. Keep the caption strip, sound and chapter clock intact.
        cut,extra=(2058,56) if key=="T05.E" else (2115,120)
        filters=("[0:v]split=3[head][tail][cc];"
            f"[head]crop=1920:916:0:0,trim=end_frame={cut},setpts=PTS-STARTPTS,"
            f"tpad=stop_mode=clone:stop={extra}[a];"
            f"[tail]crop=1920:916:0:0,trim=start_frame={cut},setpts=PTS-STARTPTS[b];"
            f"[a][b]concat=n=2:v=1:a=0,trim=end_frame={FRAMES[key]},setpts=N/(30*TB)[body];"
            "[cc]crop=1920:164:0:916,setpts=N/(30*TB)[caps];"
            "[body][caps]vstack=shortest=1,fps=30,tpad=stop_mode=clone:stop=2,"
            f"trim=end_frame={FRAMES[key]}[out]")
        options=["-filter_complex",filters,"-map","[out]","-map","0:a","-c:v","libx264","-preset","fast","-crf","15",
                 "-threads","4","-pix_fmt","yuv420p","-c:a","copy"]
    run([ffmpeg,"-nostdin","-v","error","-xerror","-n","-i",str(source),*options,
         "-movflags","+faststart",str(target)],check=True)
    print(key,sha256(target.read_bytes()).hexdigest(),flush=True)

if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("dest",type=Path)
    ap.add_argument("--src",type=Path,default=Path(__file__).resolve().parents[1]/"media")
    ap.add_argument("--ffmpeg",default="ffmpeg")
    args=ap.parse_args()
    args.dest.mkdir(parents=True,exist_ok=True)
    for key in ("T15.E","T13.E","T05.E"):
        build(args.ffmpeg,args.src,args.dest,key)

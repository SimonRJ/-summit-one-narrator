import sys
from pathlib import Path
opt=sys.argv[1]
p=Path("captions.js")
s=p.read_text()
if opt=="seek": s=s.replace("v.currentTime=v.currentTime;", "v.currentTime=v.currentTime+.01;")
if opt=="restart": s=s.replace("v.currentTime=v.currentTime;", "v.pause();v.currentTime=v.currentTime;v.play().catch(()=>{});")
p.write_text(s)

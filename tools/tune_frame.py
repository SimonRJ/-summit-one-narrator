import sys
from pathlib import Path
opt=sys.argv[1]
js=Path("captions.js").read_text()
css=Path("captions.css").read_text()
if opt=="native":
    js=js.replace("if(!host?.matches","if(host?.classList.contains('lesson-replay-video'))return; if(!host?.matches")
if opt=="staticbox":
    css += """
body .lesson-replay-video.s1-ready > video:not([hidden]){
 position:static !important; width:100% !important; height:auto !important;
 aspect-ratio:16/9 !important; object-fit:contain !important;transform:none !important
}
"""
if opt=="reset":
    js=js.replace('    state();\n    size();','''    state();
    size();
    if(!v.paused) {
      v.pause();
      requestAnimationFrame(()=>{if(v.isConnected)v.play().catch(()=>{})});
    }''')
if opt=="noTransform":
    css += """
body .lesson-replay-video.s1-ready > video:not([hidden]){
 transform:none !important;left:calc((100% - var(--s1-width))/2) !important;
}
"""
Path("captions.js").write_text(js)
Path("captions.css").write_text(css)

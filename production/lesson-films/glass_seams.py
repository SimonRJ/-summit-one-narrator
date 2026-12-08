"""Trace the exterior of an assembly of rectangular stained-glass panes."""
from collections import Counter
import json
from pathlib import Path

BACKGROUND = ("#22343f", "#16232c")
BRIDGE = "Follow the two painted edges before they touch. How much outside boundary does one centimetre of seam remove?"
TITLES = [s["title"] for s in json.loads((Path(__file__).parents[1]/"scripts/S199.json").read_text())["scenes"]]
WHITE, BLUE, AMBER, LIME = "#f1eee7", "#78bfc9", "#e6ae69", "#96be96"
SQUARES = ((0, 0, 3, 3), (3, 0, 3, 3))
OFFSET = ((0, 0, 4, 3), (4, 1, 2, 5))
HIDDEN = ((0, 0, 5, 4), (5, 0, 4, 4))
ROW = ((0, 0, 4, 4), (4, 0, 4, 4), (8, 0, 4, 4))
ELBOW = ((0, 0, 4, 4), (4, 0, 4, 4), (4, -4, 4, 4))
CORNER = ((0, 0, 6, 4), (6, -4, 4, 4))

def edge_counts(rectangles):
    counts = Counter()
    for x, y, w, h in rectangles:
        for k in range(w):
            for row in (y, y+h):
                counts[((x+k,row),(x+k+1,row))] += 1
        for k in range(h):
            for col in (x, x+w):
                counts[((col,y+k),(col,y+k+1))] += 1
    return counts

def check_maths():
    for group, seam, outside in [(SQUARES,3,18),(OFFSET,2,24),(HIDDEN,4,26),
                                  (ROW,8,32),(ELBOW,8,32),(CORNER,0,36)]:
        edges = edge_counts(group)
        assert list(edges.values()).count(2) == seam
        assert list(edges.values()).count(1) == outside
        assert sum(2*(w+h) for x,y,w,h in group) == outside+2*seam

def draw(a,n,c):
    a.label(TITLES[n-1],55,67,40,WHITE,bold=True)
    group=(SQUARES,SQUARES,SQUARES,OFFSET,HIDDEN,ROW,ELBOW,CORNER)[n-1]
    cue=("around the first","Slide the amber","Pull the panes","share just two","hidden seam",
         "joins them in a row","above the middle","corner contact")[n-1]
    progress=c.reveal(cue,2)
    separation=94 if n==1 else 94*progress*(1-c.reveal("Push them together",1.8)) if n==3 else 94*(1-progress)
    if n==7: separation=0
    unit=39
    top=153-min(y for x,y,w,h in group)*unit
    for i,(x,y,w,h) in enumerate(group):
        gap=i*separation
        if n==7 and i==2:
            gap+=4*unit*(1-progress)
            y+=4*(1-progress)
        left=137+x*unit+gap
        y0=top+y*unit
        a.box(left,y0,w*unit,h*unit,fill=(BLUE,AMBER,LIME)[i],radius=0)
        for j in range(1,w): a.line([(left+j*unit,y0),(left+j*unit,y0+h*unit)],"#4a6264",1)
        for j in range(1,h): a.line([(left,y0+j*unit),(left+w*unit,y0+j*unit)],"#4a6264",1)
        outline=(BLUE,AMBER,LIME)[i] if n<=3 and separation>1 else WHITE
        a.line([(left,y0),(left+w*unit,y0),(left+w*unit,y0+h*unit),(left,y0+h*unit),(left,y0)],outline,4)
    if separation<1 and (n!=7 or progress>=1):
        for (p,q),count in edge_counts(group).items():
            if count==2:
                a.line([(137+p[0]*unit,top+p[1]*unit),(137+q[0]*unit,top+q[1]*unit)],"#614c49",3)
    labels=(("12 + 12","painted cm"),("24 − 6 = 18","outside cm"),("2 × 3 = 6","hidden cm"),
            ("28 − 2 × 2 = 24","outside cm"),("(34 − 26) ÷ 2 = 4","seam cm"),
            ("48 − 2 × 8 = 32","outside cm"),("2 seams, 1 corner","32 cm outside"),
            ("20 + 16 = 36","no shared length"))
    line,caption=labels[n-1]
    a.label(line,788,298,37,WHITE,progress,bold=True)
    a.label(caption,791,350,28,AMBER,progress)
    a.label("Each grid square has side 1 cm",137,532,24,WHITE)

def poster(draw): return draw(8,1)

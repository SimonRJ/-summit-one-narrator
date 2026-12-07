"""Trace a shared fence and exhaust the integer planting layouts."""
from pathlib import Path
import json

BACKGROUND = ("#152f28", "#0b1814")
BRIDGE = "Draw the divider inside the patch. How many runs are as long as the depth?"
HEAD = [s["heading"] for s in json.loads((Path(__file__).parents[1] / "scripts/S122.json").read_text())["scenes"]]
GREEN, GOLD, WHITE = "#91db9c", "#f6c66b", "#f5f3dd"


def check_maths():
    layouts = [(d, w, d*w) for d in range(1, 31) for w in range(1, 31) if 3*d+2*w == 30]
    assert layouts == [(2,12,24), (4,9,36), (6,6,36), (8,3,24)]
    assert 3*4+2*8 == 28


def patch(a, x, y, w, d, unit, sides, rows=0):
    right, bottom = x+w*unit, y+d*unit
    a.box(x,y,w*unit,d*unit,fill="#304e36",radius=1)
    for r in range(d):
        for col in range(w):
            if r < rows:
                a.box(x+col*unit+2,y+r*unit+2,unit-4,unit-4,fill=GREEN,radius=2)
    edges = [((x,y),(right,y)), ((x,bottom),(right,bottom))]
    for xx in (x,(x+right)/2,right):
        edges.append(((xx,y),(xx,bottom)))
    for i,(start,end) in enumerate(edges):
        f = min(1,max(0,sides-i))
        if f:
            a.line([start,tuple(p+(q-p)*f for p,q in zip(start,end))],GOLD,5)


def draw(a,n,c):
    a.label(HEAD[n-1],64,72,44,WHITE,bold=True)
    if n <= 5:
        w = 8 if n <= 2 else 9
        cue = ["three short runs","Walk the left side","three depth runs","four rows","three depth runs"][n-1]
        patch(a,98,220,w,4,63,2+3*c.reveal(cue,2),4*c.reveal("four rows",2) if n==4 else 0)
        a.label(f"{w} m" if n!=3 else "width ?",340,178,34,WHITE)
        a.label("4 m",700,315,34,WHITE)
        message = ["2 widths + 3 depths","16 + 12 = 28 m","(30 − 12) ÷ 2 = 9 m","9 × 4 = 36 m²","30 − 3 depths"][n-1]
        a.label(message,92,541,37,GOLD,c.reveal(["just as much","twenty-eight metres","nine metres long","thirty-six square","leftover wire"][n-1]))
    else:
        layouts=[(12,2),(9,4),(6,6),(3,8)]
        for i,(w,d) in enumerate(layouts):
            x=75+300*i
            patch(a,x,235,w,d,19,5)
            a.label(f"{w} m × {d} m",x,425,28,WHITE)
            if n>=7:
                cue=["depth two","Depth four","Depth six","Depth eight"][i] if n==7 else "Two layouts tie"
                a.label(f"{w*d} m²",x,487,34,GOLD if w*d==36 else GREEN,c.reveal(cue))
        if n==8:
            a.label("6 + 6 + 6 + 6 + 6 = 30 m",335,560,31,WHITE,c.reveal("Five lengths"))


def poster(draw):
    return draw(7,3)

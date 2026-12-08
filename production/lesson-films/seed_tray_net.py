"""Unfold the five pieces to scale and cut the four absent corner squares."""
from pathlib import Path
import json

BACKGROUND = ("#143c38", "#102728")
BRIDGE = "Mark the four floor edges before you attach the long and short walls."
HEAD = [s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S186.json").read_text())["scenes"]]
WHITE, FLOOR, LONG, SHORT = "#f5eddb", "#e6bd75", "#77b3a6", "#a7cb83"

def area(w,d,h):
    return w*d+2*(w+d)*h

def check_maths():
    for w,d,h in ((8,5,3),(8,5,4),(8,5,5),(6,4,2)):
        assert (w+2*h)*(d+2*h)-4*h*h == area(w,d,h)
    assert [area(8,5,h) for h in (3,4,5)] == [118,144,170]
    assert (170-40)//26 == 5 and 18>max(17,16)
    assert area(6,4,2)==64

def draw(a,n,c):
    a.label(HEAD[n-1],54,62,40,WHITE,bold=True)
    w,d,h=(6,4,2) if n==8 else (8,5,4 if n==5 else 5 if n in (6,7) else 3)
    unit=30 if h==5 else 36
    x,y=380-w*unit/2,344-d*unit/2
    W,D,H=w*unit,d*unit,h*unit
    a.box(x,y,W,D,fill=FLOOR,radius=0)
    a.label(f"{w} × {d}",x+W/2,y+D/2,32,"#203738",align="center",bold=True)
    labels=("long wall","opposite wall","short edges","short edges")
    cues=("four walls","four walls","four walls","four walls") if n==1 else labels
    for j,(xx,yy,ww,hh) in enumerate(((x,y-H,W,H),(x,y+D,W,H),(x-H,y,H,D),(x+W,y,H,D))):
        p=c.reveal(cues[j]) if n in (1,2) else 1
        if p>0:
            if j<2:
                hh=H*p
                yy=y-hh if j==0 else y+D
            else:
                ww=H*p
                xx=x-ww if j==2 else x+W
            a.box(xx,yy,ww,hh,fill=LONG if j<2 else SHORT,radius=0)
            a.label(str(w*h if j<2 else d*h),xx+ww/2,yy+hh/2,29,"#223637",p,align="center")
    if n in (4,8):
        for xx in (x-H,x+W):
            for yy in (y-H,y+D):
                a.dashed((xx,yy),(xx+H,yy),WHITE)
                a.dashed((xx,yy),(xx,yy+H),WHITE)
                a.dashed((xx+H,yy),(xx+H,yy+H),WHITE)
                a.dashed((xx,yy+H),(xx+H,yy+H),WHITE)
    lines={
        1:("Floor  8 × 5","Wall height  3 cm","Open at the top"),
        2:("2 long walls  8 × 3","2 short walls  5 × 3","Floor  8 × 5"),
        3:("40 + 48 + 30","118 cm²","Lid adds 40 cm²"),
        4:("14 × 11 = 154","4 corners  4 × 9","154 − 36 = 118 cm²"),
        5:("Height  3 → 4 cm","Boundary  2(8 + 5)","Extra card  26 cm²"),
        6:("170 − 40 = 130","130 ÷ 26 = 5","Walls  5 cm high"),
        7:("Cross  18 × 15","Sheet  17 × 16","18 exceeds both sides"),
        8:("24 + 2(6 + 4) × 2","10 × 8 − 4 × 4","Both give 64 cm²")}[n]
    phrases={1:("rectangular","rise three","no lid"),2:("long wall","short edges","floor"),3:("floor uses","one hundred and eighteen","lid"),4:("fourteen","three-by-three","cut away"),5:("raise","entire floor","twenty-six"),6:("Subtract","Divide","five centimetres"),7:("cross","supplier","too long"),8:("floor costs","Alternatively","Both routes")}[n]
    for i,line in enumerate(lines):
        a.label(line,710,218+i*98,32,WHITE,c.reveal(phrases[i]))

def poster(draw):
    return draw(4,1)


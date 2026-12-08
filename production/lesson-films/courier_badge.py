"""A deterministic four-state loop reached through two transient states."""
import json
from pathlib import Path
BACKGROUND=("#2d3042","#192333")
BRIDGE="Use both the room and the badge to decide whether the courier has returned."
HEAD=[s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S198.json").read_text())["scenes"]]
WHITE,GOLD="#f7f2df","#f3cc76"
NAMES=("Depot","Gate","Red","Blue","Red","Green")
COLOURS=("#646777","#7f7d79","#c77c78","#739bc2","#c77c78","#80ad8d")
POS=((105,313),(306,313),(569,241),(884,241),(884,425),(569,425))

def state(move):return move if move<2 else 2+(move-2)%4
def check_maths():
    assert state(51)==state(3)==3
    assert [i for i in range(18) if state(i) in (4,5)]==[4,5,8,9,12,13,16,17]
    assert len({state(i) for i in range(2,6)})==4 and state(6)==state(2)

def draw(a,n,c):
    a.label(HEAD[n-1],55,65,40,WHITE,bold=True)
    for i in range(6):
        j=(i+1 if i<5 else 2)
        x,y=POS[i];xx,yy=POS[j]
        a.line([(x,y),(xx,yy)],"#7c8494",3)
        mx,my=x+(xx-x)*.53,y+(yy-y)*.53
        dx,dy=xx-x,yy-y
        dist=(dx*dx+dy*dy)**.5
        ux,uy=dx/dist,dy/dist
        a.polygon([(mx+9*ux,my+9*uy),(mx-7*ux+6*uy,my-7*uy-6*ux),(mx-7*ux-6*uy,my-7*uy+6*ux)],WHITE)
    cue=("After one move","white badge","after two","At six","one extra move","four full loops","through move seventeen","white badge")[n-1]
    begin,end=((0,2),(2,6),(2,4),(2,6),(50,51),(2,17),(0,17),(2,10))[n-1]
    move=begin+int((end-begin)*c.reveal(cue,4.5))
    for i,(x,y) in enumerate(POS):
        a.box(x-73,y-47,146,94,fill=COLOURS[i],edge=GOLD if i==state(move) else None,stroke=5,radius=10)
        a.label(NAMES[i],x,y-15,26,"#171e26",bold=True,align="center")
        a.dot(x,y+21,11,"#1c202b" if i in (4,5) else WHITE)
    a.label(f"Move {move}",85,519,36,GOLD)
    if n==6:a.label("16 positions   |   8 black badges",360,535,33,WHITE,c.reveal("Eight of those positions"))
    if n==7:a.label("8 black out of 18   =   4/9",360,535,33,WHITE,c.reveal("four ninths"))
    if n==8:a.label("Red + white   →   2, 6, 10, …",360,535,33,WHITE,c.reveal("two, six, ten"))

def poster(draw):return draw(4,1)

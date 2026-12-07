"""Animate the landing counts on a track with a forbidden stop."""
from pathlib import Path
import json

BACKGROUND=("#25352e","#111c1c")
BRIDGE="Point to the two possible starts for the final command. How does a forbidden landing affect each?"
HEAD=[s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S157.json").read_text())["scenes"]]
WHITE,STEEL,GOLD,RED="#f3f3e9","#9eafb7","#f7c567","#ff8278"


def routes(n,broken):
    if n<0 or n==broken:
        return []
    if n==0:
        return [()]
    return [path+(k,) for k in (1,3) for path in routes(n-k,broken)]


def check_maths():
    assert [len(routes(i,4)) for i in range(9)]==[1,1,1,2,0,1,3,3,4]
    assert [len(routes(i,None)) for i in range(9)]==[1,1,1,2,3,4,6,9,13]
    assert len(routes(8,None))-len(routes(4,None))**2==len(routes(8,4))


def rail(a,y,counts,broken):
    for dy in (-9,9):
        a.line([(105,y+dy),(1170,y+dy)],STEEL,4)
    for i,count in enumerate(counts):
        x=135+125*i
        a.box(x-9,y-21,18,43,fill=RED if i==broken else "#936f50",radius=3)
        a.label(str(i),x,y+48,27,WHITE,align="center")
        if count is not None:
            a.label(str(count),x,y-56,33,GOLD,align="center",bold=True)


def jump(a,start,end,y,p):
    if p<=0:
        return
    points=[]
    for i in range(25):
        t=p*i/24
        points.append((135+125*(start+(end-start)*t),y-25-230*t*(1-t)))
    a.line(points,GOLD,4)
    x,h=points[-1]
    a.box(x-11,h-6,22,12,fill=GOLD,radius=3)


def draw(a,n,c):
    a.label(HEAD[n-1],68,72,43,WHITE,bold=True)
    counts=[None]*9
    broken=4 if n in (4,5,8) else None
    y=365
    if n==1:
        rail(a,y,counts,None)
        jump(a,0,1,y,c.reveal("one mark",1.5))
        jump(a,1,4,y,c.reveal("or three marks",2))
    elif n in (2,3,4):
        for i,val in enumerate((1,1,1,2)):
            counts[i]=val
        if n==4 and c.reveal("with zero"):
            counts[4]=0
        rail(a,y,counts,broken)
        if n==2:
            jump(a,2,3,y,c.reveal("from two",1.3))
            jump(a,0,3,y,c.reveal("from zero",1.8))
        if n==4:
            jump(a,2,5,y,c.reveal("jump over four",2))
    elif n in (5,6):
        initial=[1,1,1,2,0 if n==5 else 3]
        counts[:5]=initial
        cues=(["jump from two","makes three","Seven gets","giving four routes"] if n==5
              else ["four at five","six at six","nine at seven","thirteen at eight"])
        for i,cue in enumerate(cues,5):
            if c.reveal(cue):
                counts[i]=len(routes(i,broken))
        rail(a,y,counts,broken)
        if n==5:
            jump(a,2,5,y,c.reveal("jump from two",1.3))
    else:
        rail(a,y,counts,broken)
        if n==7:
            jump(a,0,3,y,c.reveal("beginning",1))
            jump(a,3,4,y,c.reveal("beginning",1,1))
            jump(a,4,5,y,c.reveal("ending",1,2))
            jump(a,5,8,y,c.reveal("ending",2,3))
            a.label("3 × 3 = 9 forbidden routes",197,500,35,GOLD,c.reveal("nine forbidden routes"))
            a.label("13 − 9 = 4",765,500,35,WHITE,c.reveal("Thirteen minus nine"))
        else:
            jump(a,3,6,y,c.reveal("passes over four",2))
            a.label("A jump across 4 stays legal",290,503,35,GOLD,c.reveal("no cut"))


def poster(draw):
    return draw(9,1)

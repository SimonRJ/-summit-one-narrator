"""Evaluate each door notice in the same possible world before counting truths."""
import json
from pathlib import Path
BACKGROUND=("#193344","#101f2b")
BRIDGE="Choose a hiding place. Read across its row before counting true notices."
HEAD=[s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S185.json").read_text())["scenes"]]
WHITE,TRUE,FALSE="#f7f3e4","#96dca8","#eea184"


def row(place,edition):
    if edition==1:
        return (place=="M",place!="M",place in ("M","R"))
    return (place!="R",place=="L" if edition==2 else place!="L",place!="M")


def check_maths():
    assert [p for p in "LMR" if sum(row(p,1))==1]==["L"]
    assert [sum(row(p,2)) for p in "LMR"]==[3,1,1]
    assert [sum(row(p,3)) for p in "LMR"]==[2,2,2]
    assert [p for p in "LMR" if row(p,3)[0]!=row(p,3)[2] and not row(p,3)[2]]==["M"]


def draw(a,n,c):
    a.label(HEAD[n-1],55,70,41,WHITE,bold=True)
    edition=1 if n<=4 else 2 if n<=6 else 3
    texts={1:("Middle","Not middle","Middle or right"),2:("Not right","Left","Not middle"),3:("Not right","Not left","Not middle")}[edition]
    for j,msg in enumerate(texts):
        x=222+j*272
        a.box(x,145,232,90,fill="#344b5c",radius=8)
        a.label("LMR"[j],x+10,171,22,WHITE)
        a.label(msg,x+15,205,23,WHITE)
    for i,place in enumerate("LMR"):
        y=292+i*92
        a.label("Lamp at "+place,64,y,25,WHITE)
        values=row(place,edition)
        reveal=1
        if n in (1,5):reveal=0
        if n==6:reveal=c.reveal(("on the left","in the middle","on the right")[i])
        for j,truth in enumerate(values):
            col=TRUE if truth else FALSE
            show=reveal if n!=2 or j<2 else 0
            a.label("true" if truth else "false",300+j*272,y,31,col,show)
        if n>=4:
            a.label(str(sum(values)),1095,y,33,WHITE,reveal)
        if (n==4 and place=="L") or (n==8 and place=="M"):
            if c.reveal("exactly one truth" if n==4 else "Only the middle door"):
                a.line([(60,y+33),(1170,y+33)],TRUE,4)
    if n==7:
        a.label("Flipping the middle column changes every row.",198,560,30,WHITE,c.reveal("middle notice"))


def poster(draw):
    return draw(8,1)

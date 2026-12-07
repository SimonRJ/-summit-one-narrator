"""Enumerate nonadjacent lamps on a pier, retaining a visible gap between lit posts."""
from itertools import combinations
import json
from pathlib import Path

BACKGROUND = ("#143346", "#111925")
BRIDGE = "Separate the lantern layouts by which end posts glow. Can one layout belong to two of your groups?"
HEAD = [s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S148.json").read_text())["scenes"]]
LIGHT, WOOD, WHITE = "#f9cd62", "#986c50", "#eaf1f5"


def legal(n, k):
    return [v for v in combinations(range(1,n+1),k) if all(b-a>1 for a,b in zip(v,v[1:]))]


def check_maths():
    assert len(legal(5,2))==6
    patterns=legal(7,3)
    assert [sum(((1 in v)+(7 in v))==ends for v in patterns) for ends in (0,1,2)]==[1,6,3]
    assert {tuple(x-i for i,x in enumerate(v)) for v in patterns}==set(combinations(range(1,6),3))


def pier(a,x,y,posts,lit,gap):
    a.line([(x-15,y+10),(x+gap*(posts-1)+15,y+10)],WOOD,6)
    for i in range(posts):
        px=x+i*gap
        a.box(px-4,y-2,8,32,fill=WOOD,radius=2)
        a.box(px-12,y-25,24,25,fill=LIGHT if i+1 in lit else "#405462",radius=6)
        a.label(str(i+1),px,y+47,17,WHITE,align="center")


def draw(a,n,c):
    a.label(HEAD[n-1],68,70,43,WHITE,bold=True)
    if n in (1,2,3):
        patterns=legal(5,2)
        cues={1:"two neighbouring lanterns",2:"three, four or five",3:"four or five"}
        chosen=patterns[:3] if n==2 else patterns
        limit=int(len(chosen)*c.reveal(cues[n],2)+.001)
        for i,v in enumerate(chosen):
            pier(a,112+(i%2)*595,214+(i//2)*133,5,v if i<limit else (),75)
    elif n==4:
        for i,v in enumerate(((1,4,7),(2,4,6),(1,3,5))):
            pier(a,180,194+138*i,7,v,89)
            a.label(["Both","Neither","One"][i],839,195+138*i,28,LIGHT,c.reveal("Sort them"))
    elif n==5:
        choices=[(1,3,7),(1,4,7),(1,5,7),(2,4,6)]
        for i,v in enumerate(choices):
            visible=c.reveal("three, four or five" if i<3 else "two, four and six")
            pier(a,85+(i%2)*592,247+(i//2)*190,7,v if visible else (),68)
    elif n in (6,7):
        for i,v in enumerate(((1,3,5),(1,3,6),(1,4,6))):
            pier(a,80,210+i*137,7,v if c.reveal("List their pairs" if n==6 else "Reflect each") else (1,),64)
            if n==7:
                pier(a,708,210+i*137,7,tuple(8-j for j in v) if c.reveal("right end") else (),64)
    else:
        pier(a,125,228,7,(1,4,7),102)
        pier(a,125,412,5,(1,3,5) if c.reveal("subtract one") else (),102)
        a.label("(1, 4, 7) → (1, 3, 5)",735,435,31,LIGHT,c.reveal("new numbers"))
        a.label("Choose any 3 of 5: 10 triples",182,568,34,WHITE,c.reveal("ten such triples"))


def poster(draw):
    return draw(8,1)

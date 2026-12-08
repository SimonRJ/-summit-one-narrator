"""Animate individual journeys and test parity against actual connections."""
import json
from pathlib import Path

BACKGROUND=("#263945","#172b36")
BRIDGE="A pair of crossings returns the boat to its original bank. Which additional fact would prove that it can reach a particular pier?"
TITLES=[s["title"] for s in json.loads((Path(__file__).parents[1]/"scripts/S200.json").read_text())["scenes"]]
WEST=("Ash","Birch","Cedar")
EAST=("Elm","Fir","Gum")
POS={name:(x,166+126*i) for bank,x in ((WEST,300),(EAST,902)) for i,name in enumerate(bank)}
EDGES=[("Ash","Elm"),("Ash","Fir"),("Birch","Elm"),("Birch","Fir"),("Birch","Gum"),("Cedar","Gum")]
WHITE,GOLD="#f7f2e2","#f8c76c"

def endpoints(start,length):
    seen={start}
    for _ in range(length):
        seen={v for a,b in EDGES for u,v in ((a,b),(b,a)) if u in seen}
    return seen

def check_maths():
    assert all(a in WEST and b in EAST for a,b in EDGES)
    assert endpoints("Ash",17)<=set(EAST)
    assert "Cedar" not in endpoints("Ash",2) and "Cedar" in endpoints("Ash",4)
    for trip in (("Ash","Elm","Birch","Fir","Ash"),("Ash","Elm","Birch","Gum","Cedar")):
        assert all((a,b) in EDGES or (b,a) in EDGES for a,b in zip(trip,trip[1:]))

def draw(a,n,c):
    a.label(TITLES[n-1],55,66,40,WHITE,bold=True)
    a.box(418,126,366,361,fill="#33576b",radius=14)
    for u,v in EDGES:
        a.line([POS[u],POS[v]],"#8aa8b6",3)
    if n==8: a.line([POS["Ash"],POS["Birch"]],GOLD,6)
    trips=(("Ash",),("Ash","Elm","Birch","Fir"),("Ash","Elm","Birch"),
           tuple(["Ash","Elm"]*9),("Ash","Elm","Birch","Fir","Ash"),("Ash","Elm","Birch"),
           ("Ash","Elm","Birch","Gum","Cedar"),("Ash","Birch","Elm","Ash"))
    route=trips[n-1]
    phrase=("western pier","From Ash","first two arrows","Pair the first","Ash to Elm",
            "eastern neighbours","Ash to Elm","Walk across it")[n-1]
    phase=c.reveal(phrase,5)*(len(route)-1)
    step=int(phase); fraction=phase-step
    for idx in range(step):
        a.line([POS[route[idx]],POS[route[idx+1]]],GOLD,5)
    for name,(x,y) in POS.items():
        west=name in WEST
        a.dot(x,y,16,"#e6bd81" if west else "#8fd1c5")
        a.label(name,x-28 if west else x+28,y,27,WHITE,align="right" if west else "left")
    x,y=POS[route[step]]
    if step+1<len(route):
        xx,yy=POS[route[step+1]]
        x+=fraction*(xx-x);y+=fraction*(yy-y)
    a.polygon([(x-14,y-5),(x+14,y-5),(x+9,y+6),(x-8,y+6)],WHITE,outline="#654d32")
    if n==6:
        for name in ("Elm","Fir","Gum"):
            xx,yy=POS[name]
            a.label("from Cedar" if name=="Gum" else "from Ash",xx+137,yy,21,GOLD,c.reveal("no shared eastern neighbour"))
    a.label("West bank",130,543,26,WHITE)
    a.label("East bank",900,543,26,WHITE)
    a.label("Legs travelled: "+str(step),440,543,29,GOLD)

def poster(draw): return draw(9,1)

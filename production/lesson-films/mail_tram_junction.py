"""Audit each stamped path through a one-way junction map."""
from pathlib import Path
import json
BACKGROUND=("#192b37","#101922")
BRIDGE="Close D to F on the diagram. Which two complete ticket histories disappear?"
HEAD=[s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S109.json").read_text())["scenes"]]
WHITE,GOLD,ICE,RED="#f3efda","#ffc368","#7dd1d5","#ee8b87"
POS={"S":(122,348),"A":(325,232),"B":(325,462),"C":(555,179),"D":(555,348),"E":(555,523),"F":(813,233),"G":(813,462),"H":(1079,348)}
NEXT={"S":"AB","A":"CD","B":"DE","C":"F","D":"FG","E":"G","F":"H","G":"H","H":""}


def paths(here="S"):
    return [here] if here=="H" else [here+p for dest in NEXT[here] for p in paths(dest)]


def check_maths():
    tickets=paths()
    assert len(tickets)==6 and sum("DF" not in p for p in tickets)==4
    assert sorted(p for p in tickets if ("B" in p)!=("G" in p))==["SADGH","SBDFH"]


def draw(a,n,c):
    a.label(HEAD[n-1],60,70,40,WHITE,bold=True)
    highlight=set()
    if n==3:
        highlight={"AD","BD","DF","CF"}
    if n>=7:
        highlight=set(("SB","BD","DF","FH"))
        if n==8 or c.reveal("one more"):
            highlight.update(("SA","AD","DG","GH"))
    for src,dests in NEXT.items():
        for dst in dests:
            x,y=POS[src];xx,yy=POS[dst]
            k=src+dst
            colour=RED if n==5 and k=="DF" else GOLD if k in highlight else "#748998"
            a.arrow((x+(xx-x)*.12,y+(yy-y)*.12),(x+(xx-x)*.84,y+(yy-y)*.84),colour,1,4)
            if n==5 and k=="DF" and c.reveal("closes the track"):
                a.label("×",(x+xx)/2,(y+yy)/2,45,RED,align="center",bold=True)
    for name,(x,y) in POS.items():
        a.box(x-29,y-25,58,50,radius=17,fill="#345363")
        a.label(name,x,y,28,WHITE,align="center")
        if n in (2,3,4) and name in ("C","D","E","F","G","H"):
            counts={"C":1,"D":2,"E":1,"F":3,"G":3,"H":6}
            if name in "CDE" or n==4 or (n==3 and name=="F"):
                a.label(str(counts[name]),x+32,y-25,22,ICE)
    journeys={
        1:[("SACFH","Follow the direction")],
        2:[("SAC","From A"),("SBE","From B")],
        3:[("SADF","depot, A"),("SBDF","depot, B")],
        4:[("SADGH","D also connects"),("SBEGH","E connects")],
        5:[("SAD","repair crew"),("SBD","Exactly two tickets")],
        6:[("SBDFH","B or G")],
        7:[("SBDFH","through D and then F"),("SADGH","starts through A")],
        8:[("SBDFH","B, D, F"),("SADGH","A, D, G")],
    }
    for index,(route,cue) in enumerate(journeys[n]):
        progress=c.reveal(cue,3.2)
        if progress:
            travel=progress*(len(route)-1)
            leg=min(int(travel),len(route)-2)
            f=travel-leg
            x,y=POS[route[leg]]
            xx,yy=POS[route[leg+1]]
            xx=x+(xx-x)*f; yy=y+(yy-y)*f-25-index*8
            a.box(xx-12,yy-6,24,12,radius=3,fill=ICE if index else GOLD)
    if n==5:
        a.label("6 routes − 2 using D → F = 4",246,576,33,WHITE,c.reveal("leaving four"))
    if n==8:
        a.label("S B D F H         S A D G H",296,577,33,GOLD)


def poster(draw):
    return draw(8,1)

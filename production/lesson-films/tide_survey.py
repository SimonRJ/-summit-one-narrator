"""Animate a boat's position and the corresponding clock on a scaled graph."""
from fractions import Fraction
from pathlib import Path
import json

BACKGROUND = ("#132e45", "#0b1625")
BRIDGE = "Trace the boat’s journey. Which section uses time without adding distance?"
HEAD = [s["heading"] for s in json.loads((Path(__file__).parents[1] / "scripts/S179.json").read_text())["scenes"]]
WHITE, WATER, SUN = "#e9f6ff", "#6bc9ed", "#ffc368"


def check_maths():
    assert 3 / Fraction(15,60) == 12
    assert Fraction(3,6)*60 == 30
    assert Fraction(6)/Fraction(55,60) == Fraction(72,11)
    assert Fraction(6)/Fraction(45,60) == 8


def position(t,d):
    return (160+14*t, 478-78*d)


def trace(a,start,end,f,colour):
    p, q = position(*start), position(*end)
    tip = tuple(x+(y-x)*f for x,y in zip(p,q))
    a.line([p,tip],colour,7)
    return tip


def draw(a,n,c):
    a.label(HEAD[n-1],64,72,42,WHITE,bold=True)
    a.label("Kilometres from jetty",75,147,25,WATER)
    for d in range(4):
        x,y=position(0,d)
        a.line([(x,y),(1000,y)],"#3a5164",2)
        a.label(str(d),116,y,22,WHITE)
    for t in (0,15,25,45,55):
        x,y=position(t,0)
        a.line([(x,y),(x,y+10)],WHITE,2)
        a.label(str(t),x,y+31,21,WHITE,align="center")
    a.label("Minutes after noon",1030,487,22,WHITE)
    if n==1:
        legs=[((0,0),(15,3),c.reveal("time runs",2)),((15,3),(25,3),c.reveal("a pause",2))]
    elif n in (2,3):
        legs=[((0,0),(15,3),c.reveal("leaves the jetty",3) if n==2 else 1)]
    else:
        wait=10*(1-c.reveal("leaving the buoy immediately",3)) if n==8 else 10
        legs=[((0,0),(15,3),1),((15,3),(15+wait,3),c.reveal("stays at the buoy",3) if n==4 else 1)]
        if n>=5:
            legs.append(((15+wait,3),(45+wait,0),c.reveal("heads straight back",4) if n==5 else 1))
    tip=position(0,0)
    for i,(start,end,f) in enumerate(legs):
        if f>0:
            tip=trace(a,start,end,f,SUN if i==1 else WATER)
    x,y=tip
    a.polygon([(x-13,y-7),(x+15,y-7),(x+8,y+4),(x-7,y+4)],SUN)
    if n>=3:
        msg,cue={3:("3 km ÷ ¼ h = 12 km/h","twelve kilometres per hour"),4:("10 minutes at the buoy","ten minutes"),5:("25 + 30 = 55 min","twelve fifty-five"),6:("6 km in 55 min","fifty-five minutes"),7:("6 ÷ (11/12) = 72/11 km/h","seventy-two elevenths"),8:("6 ÷ ¾ = 8 km/h","eight kilometres per hour")}[n]
        a.label(msg,229,565,33,SUN,c.reveal(cue))


def poster(draw):
    return draw(6,2)

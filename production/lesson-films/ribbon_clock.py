"""Map printer time to distance with correctly sloped active and stopped segments."""
import json
from fractions import Fraction
from pathlib import Path
BACKGROUND=("#19364a","#15242f")
HEAD=[s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S188.json").read_text())["scenes"]]
BRIDGE="Lay the seconds scale beside the centimetres scale. Mark the start before you count gaps."
WHITE,INK,GOLD="#f5f1dd","#79d7d3","#f1bc6c"
SLOW,FAST=Fraction(72,60),Fraction(90,60)

def check_maths():
    assert [SLOW*t for t in (10,25,35,40)]==[12,30,42,48]
    assert SLOW*20==FAST*16==24
    assert [t for t in range(41) if FAST*t+SLOW*(40-t)==54]==[20]
    assert len(range(0,41,10))==5

def draw(a,n,c):
    a.label(HEAD[n-1],54,65,40,WHITE,bold=True)
    phrase=("feeds paper","ends line up","first strip runs","clock starts","machine runs","entire forty seconds","Twenty fast seconds","Mark zero")[n-1]
    progress=c.reveal(phrase,5.5)
    intervals={1:[(60,SLOW)],2:[(60,SLOW)],3:[(25,SLOW)],4:[(15,SLOW),(10,0),(20,SLOW)],
        5:[(20,SLOW),(16,FAST)],6:[(40,SLOW)],7:[(20,SLOW),(20,FAST)],8:[(40,SLOW)]}[n]
    time=progress*sum(k for k,v in intervals)
    if n in (1,2):
        a.label("Ribbon passing the nozzle",100,188,30,WHITE)
        a.box(154,244,920,65,fill="#36515d",radius=1)
        if time>0: a.box(154,244,15*time,65,fill="#d7c39b",radius=1)
        for j in range(7):
            x=154+150*j
            a.line([(x,294),(x,314)],INK,3)
            a.label(str(12*j),x,342,22,WHITE,align="center")
            if n==2:
                a.line([(x,380),(x,394)],GOLD,3)
                a.label(str(10*j),x,423,22,GOLD,align="center")
        a.label("cm",1100,342,24,WHITE)
        if n==2:
            a.line([(154,382),(1054,382)],GOLD,2)
            a.label("s",1100,423,24,GOLD)
            a.dashed((304,243),(304,403),WHITE,3,9,5,c.reveal("Ten seconds"))
        a.label(f"{time:.1f} seconds     |     {float(SLOW)*time:.1f} centimetres",189,544,37,WHITE)
        return
    gx=lambda t: 168+15*t
    gy=lambda d: 486-4.05*d
    a.line([(gx(0),gy(74)),(gx(0),gy(0)),(gx(61),gy(0))],WHITE,3)
    a.label("Ribbon fed (cm)",65,142,22,WHITE)
    a.label("Clock (s)",1098,489,23,WHITE)
    for t in range(0,61,10):
        a.label(str(t),gx(t),515,21,WHITE,align="center")
    for d in range(12,73,12):
        a.label(str(d),129,gy(d),22,WHITE,align="right")
        a.dashed((gx(0),gy(d)),(gx(60),gy(d)),"#52616a",1,6,9)
    t,d=0,0.
    for duration,rate in intervals:
        active=max(0,min(duration,time-t))
        end=d+float(rate)*active
        if active:
            a.line([(gx(t),gy(d)),(gx(t+active),gy(end))],GOLD if rate==FAST else INK,6)
        d=end
        t+=active
    a.dot(gx(time),gy(d),8,GOLD)
    if n==8:
        for stamp in range(0,int(time)+1,10):
            a.dot(gx(stamp),gy(float(SLOW)*stamp),7,WHITE)
    a.label(f"Clock   {time:.1f} s",160,568,32,WHITE)
    a.label(f"Ribbon   {d:.1f} cm",630,568,32,INK)

def poster(draw):
    return draw(5,1)

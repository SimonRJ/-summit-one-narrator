"""Rotate coupled wheels using their actual tooth counts and signed ratios."""
from fractions import Fraction
import json,math
from pathlib import Path
BACKGROUND=("#152f38","#10222a")
HEAD=[s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S124.json").read_text())["scenes"]]
BRIDGE="Follow the two wheels on the middle axle. Why do their turns agree while their tooth counts differ?"
WHITE,BRASS,ICE="#f4f0dc","#edc074","#8bd3d3"


def check_maths():
    assert 3*Fraction(12,18)==2 and 3*Fraction(12,24)==Fraction(3,2)
    ratio=Fraction(12,18)*Fraction(8,20)
    assert ratio==Fraction(4,15)
    assert [n for n in range(1,16) if (ratio*n).denominator==1]==[15]


def wheel(a,x,y,teeth,turns,col,unit):
    r=teeth*unit
    points=[]
    for k in range(teeth):
        for offset,scale in ((0,.96),(.18,1.03),(.52,1.03),(.68,.96)):
            t=math.tau*(turns+(k+offset)/teeth)
            points.append((x+scale*r*math.cos(t),y+scale*r*math.sin(t)))
    a.polygon(points,"#314955",col,2)
    t=math.tau*turns-math.pi/2
    a.line([(x,y),(x+r*.85*math.cos(t),y+r*.85*math.sin(t))],col,5)
    a.box(x-5,y-5,10,10,radius=5,fill=WHITE)
    a.label(f"{teeth} teeth",x,y+r+29,22,col,align="center")


def draw(a,n,c):
    a.label(HEAD[n-1],63,71,40,WHITE,bold=True)
    cue=["each tooth passing","One full crank turn","three crank turns","Three crank turns","reverses the direction","turn together","Fifteen crank turns","first positive whole"][n-1]
    f=c.reveal(cue,4.5)
    crank=(1 if n in (1,2,6) else 15 if n>=7 else 3)*f
    if n<=5:
        u=5
        wheel(a,175,336,12,crank,BRASS,u)
        if n in (4,5):
            wheel(a,355,336,24,-crank/2,WHITE,u)
            wheel(a,565,336,18,crank*2/3,ICE,u)
        else:wheel(a,325,336,18,-crank*2/3,ICE,u)
    else:
        u=3.9
        wheel(a,160,240,12,crank,BRASS,u)
        x=160+30*u
        wheel(a,x,240,18,-crank*2/3,ICE,u)
        a.dashed((x,350),(x,421),WHITE,3)
        wheel(a,x,455,8,-crank*2/3,ICE,u)
        wheel(a,x+28*u,455,20,crank*4/15,BRASS,u)
        a.label("One axle",x+73,375,23,ICE)
    msg={1:"Equal teeth pass the contact",2:"12 ÷ 18 = 2/3 turn",3:"36 teeth → 2 turns",4:"Idle wheel: 36 ÷ 24 = 1½",5:"Two reversals",6:"Same axle = same turns",7:"15 → 10 → 4 turns",8:"2/3 × 8/20 = 4/15"}[n]
    a.label(msg,706,326,34,WHITE,f)


def poster(draw):
    return draw(8,1)

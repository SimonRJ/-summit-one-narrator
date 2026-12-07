"""Scale two mixing cards until the blue scoops denote the same quantity."""
from fractions import Fraction
import json
from pathlib import Path
BACKGROUND=("#282639","#181624")
BRIDGE="Trace the blue scoops on both cards. Why are they counted once in the final batch?"
HEAD=[s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S183.json").read_text())["scenes"]]
WHITE="#f4eedc"
COLOURS=("#e48786","#87b6ea","#e8e0b8")


def check_maths():
    assert sum((4,6,15))==25 and [3*v for v in (4,6,15)]==[12,18,45]
    assert Fraction(5*15,2)==Fraction(75,2)
    assert [(4*k,6*k,15*k) for k in range(1,45) if (15-4)*k==44]==[(16,24,60)]


def scoops(a,x,y,num,kind,per=8):
    for j in range(num):
        xx=x+j%per*24
        yy=y+j//per*27
        a.box(xx,yy,18,18,fill=COLOURS[kind],radius=9)


def draw(a,n,c):
    a.label(HEAD[n-1],56,70,40,WHITE,bold=True)
    if n<=3:
        first=2 if n==3 and c.reveal("first card twice") else 1
        second=3 if n==3 and c.reveal("second card three times") else 1
        for x,tag,groups in [(90,"Red : Blue",[(2*first,0),(3*first,1)]),(660,"Blue : White",[(2*second,1),(5*second,2)])]:
            a.box(x,184,491,274,fill="#39364c",radius=18)
            a.label(tag,x+35,229,31,WHITE)
            for i,(num,kind) in enumerate(groups):
                scoops(a,x+35+i*235,305,num,kind)
                a.label(str(num),x+35+i*235,411,32,COLOURS[kind])
        if n==3:
            a.label("4 red + 6 blue + 15 white = 25 scoops",215,533,36,WHITE,c.reveal("twenty-five scoops"))
    else:
        nums={4:(12,18,45),5:(10,15,0),6:(10,15,37),7:(16,24,60),8:(16,24,60)}[n]
        for i,num in enumerate(nums):
            x=105+i*385
            a.box(x,177,306,315,fill="#353549",radius=18)
            a.label(("Red","Blue","White")[i],x+28,214,31,COLOURS[i])
            scoops(a,x+33,260,num,i,10)
            value="?" if n==5 and i==2 else str(num)
            if n==6 and i==2:
                value="37½ required"
                a.label("½",x+33+7*24,260+3*27,22,WHITE)
            a.label(value,x+32,451,29,WHITE)
        if n in (7,8):
            a.label("60 − 16 = 44",427,553,39,WHITE)


def poster(draw):
    return draw(8,1)

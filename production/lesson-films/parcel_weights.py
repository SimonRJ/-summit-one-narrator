"""Enumerate parcel masses and animate mass-preserving exchanges."""
from pathlib import Path
import json

BACKGROUND=("#2b2322","#171312")
BRIDGE="How many grams change when one small piece is replaced by one large piece?"
HEAD=[s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S158.json").read_text())["scenes"]]
WHITE,SMALL,LARGE="#fff2da","#82c6bb","#f1aa5d"


def check_maths():
    combos=lambda m:[(a,b) for a in range(m//4+1) for b in range(m//7+1) if 4*a+7*b==m]
    assert combos(45)==[(6,3)] and combos(73)==[(6,7),(13,3)]
    assert [(13-b,b) for b in range(14) if 70<=52+3*b<=74 and (52+3*b)%2]==[(6,7)]


def tray(a,x,y,num,large,unit=31):
    for i in range(num):
        xx=x+i*unit
        a.box(xx,y,unit-3,43 if large else 29,fill=LARGE if large else SMALL,radius=4)


def draw(a,n,c):
    a.label(HEAD[n-1],63,69,42,WHITE,bold=True)
    if n in (1,2,3):
        a.label("Large pieces",95,174,25,LARGE)
        a.label("Grams left for small pieces",575,174,25,SMALL)
        for k in range(7):
            y=220+51*k
            a.label(str(k),120,y,23,WHITE)
            tray(a,205,y-15,k,True,34)
            a.label(str(45-7*k) if n>=2 else "?",680,y,26,WHITE)
            if k==3 and n==3:
                a.label("24 ÷ 4 = 6",836,y,27,SMALL,c.reveal("Only twenty-four"))
        if n==1:
            a.label("4 g or 7 g",871,260,35,WHITE,c.reveal("four grams"))
    elif n in (4,5):
        step=c.reveal("swap seven small pieces",2) if n==4 else 1
        for i,(s,b) in enumerate(((13,3),(13-round(7*step),3+round(4*step)))):
            y=238+164*i
            tray(a,125,y,s,False)
            tray(a,642,y,b,True)
            if i==0 or step in (0,1):
                a.label(f"{s} small",125,y+66,25,SMALL)
                a.label(f"{b} large",642,y+66,25,LARGE)
        a.label("7 × 4 g = 4 × 7 g",361,551,36,WHITE,c.reveal("twenty-eight grams") if n==4 else 1)
    else:
        if n==6:
            k=int(6*c.reveal("replace one small piece",3))
        elif n==7:
            k=6+int(c.reveal("seven reach seventy-three",1.5))
        else: k=7
        tray(a,115,253,13-k,False,50)
        tray(a,115+(13-k)*50,238,k,True,50)
        a.label(f"{13-k} small  +  {k} large  =  13 pieces",124,362,34,WHITE)
        a.label(f"{4*(13-k)} g  +  {7*k} g  =  {52+3*k} g",124,435,34,WHITE)
        if n==7:
            a.label("67     [70     73]     76 grams",185,539,34,LARGE,c.reveal("above it"))


def poster(draw):
    return draw(9,1)

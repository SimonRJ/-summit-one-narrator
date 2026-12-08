"""Couple the two pairs of number wheels and enumerate legal inside settings."""
from pathlib import Path
import json

BACKGROUND=("#382d47","#1c2031")
BRIDGE="Keep the two outside wheels coupled. Which wheel decides whether the ticket is even?"
HEAD=[s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S187.json").read_text())["scenes"]]
WHITE, GOLD, BLUE="#fff4dd","#e8bf71","#90cede"

def ticket(a,b):
    return 1001*a+110*b

def check_maths():
    tickets=[(a,b,ticket(a,b)) for a in range(1,10) for b in range(10)]
    assert all(str(v)==str(v)[::-1] and v%11==0 for a,b,v in tickets)
    assert ticket(5,1)==11*465 and ticket(8,5)==8558
    assert sum(v%22==0 and a!=b for a,b,v in tickets)==36
    assert sum(v%22==0 and b<a for a,b,v in tickets)==20

def draw(a,n,c):
    a.label(HEAD[n-1],54,63,41,WHITE,bold=True)
    outside,inside=(4,0) if n<3 else (4,1) if n==3 else (5,1) if n==4 else (6,0) if n in (5,6) else (8,5) if n==7 else (2,1)
    if n==2 and c.reveal("four one one four")>.5: inside=1
    if n==3 and c.reveal("five")>.5: outside=5
    for i,digit in enumerate((outside,inside,inside,outside)):
        x=150+124*i
        col=GOLD if i in (0,3) else BLUE
        a.box(x,170,106,141,fill=col,radius=12)
        a.label(str(digit),x+53,241,73,"#302c36",bold=True,align="center")
        a.label(("1000","100","10","1")[i],x+53,340,23,WHITE,align="center")
    a.line([(201,159),(201,128),(575,128),(575,159)],GOLD,4)
    a.line([(327,159),(327,144),(451,144),(451,159)],BLUE,4)
    if n in (5,6,8):
        for i,outer in enumerate((2,4,6,8)):
            y=410+i*42
            a.label(str(outer),145,y,24,GOLD)
            for j in range(10):
                valid=(j<outer if n==8 else j!=outer if n==6 else True)
                a.label(str(j),208+j*41,y,23,BLUE if valid else "#766b79")
        a.label("outside wheel   |   available inside settings",139,588,21,WHITE)
    notes={1:("Two coupled pairs","Outer wheel: 1 to 9"),2:("4004 → 4114","+100 + 10 = +110"),3:("4114 → 5115","+1000 + 1 = +1001"),4:("5 × 1001 + 110","5115 ÷ 11 = 465"),5:("Outside  2, 4, 6, 8","Even and divisible by 11"),6:("10 settings − 1","4 × 9 = 36 tickets"),7:("26 − 16 = 10","10 ÷ 2 = 5"),8:("2 + 4 + 6 + 8","20 tickets")}[n]

    phrase=("Watch","inside click","ninety-one","quotient","evenness","thirty-six","restored","twenty tickets")[n-1]
    a.label(notes[0],720,210,32,WHITE)
    a.label(notes[1],720,310,30,BLUE,c.reveal(phrase))

def poster(draw):
    return draw(8,1)


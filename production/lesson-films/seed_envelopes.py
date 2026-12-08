"""Compare the surviving bundles with envelope letters kept separate from weights."""
from pathlib import Path
import json
BACKGROUND=("#283d39","#162b2c")
BRIDGE="Lay out one, two, four and eight equal units before removing any envelope."
HEAD=[s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S059.json").read_text())["scenes"]]
WHITE,PAPER,ACCENT="#f6f0d9","#dfb87e","#8fd3c3"

def check_maths():
    units=[1,2,4,8]
    assert sum(units)==15 and 75//15==5 and 77//11==7
    assert [(i,84//(15-x)) for i,x in enumerate(units) if 84%(15-x)==0]==[(0,6),(3,12)]
    assert [6*x for x in units[1:]]==[12*x for x in units[:-1]]==[12,24,48]

def draw(a,n,c):
    a.label(HEAD[n-1],54,67,40,WHITE,bold=True)
    if n<5:
        unit=5 if n<3 else 7
        for j in range(4):
            x=70+j*307
            empty=n in (3,4) and j==2
            a.box(x,218,244,160,fill="#344442" if empty else PAPER,radius=3)
            a.line([(x+2,221),(x+122,317),(x+241,221)],"#837159",3)
            a.label("ABCD"[j],x+119,253,36,WHITE if empty else "#293a38",align="center")
            a.label("removed" if empty else ("1 unit" if j==0 else f"{2**j} units"),x+120,408,28,WHITE,align="center")
            if n==2 or n==4:
                a.label(f"{unit*2**j} seeds",x+120,470,29,ACCENT,c.reveal("five seeds" if n==2 else "twenty-eight seeds"),align="center")
        a.label("1 + 2 + 4 + 8 = 15" if n<3 else "1 + 2 + 8 = 11",200,564,36,WHITE)
        return
    if n in (5,6):
        for j,num in enumerate((14,13,11,7)):
            y=171+88*j
            a.label("Missing "+ "ABCD"[j],100,y,30,WHITE)
            a.label(f"{num} units left",515,y,29,PAPER)
            if n==6:
                a.label(f"{84//num} seeds per unit" if 84%num==0 else "fractional",823,y,27,ACCENT,c.reveal(("fourteen units","thirteen","eleven","seven")[j]))
        return
    for r,(lost,letters,unit) in enumerate((("A","BCD",6),("D","ABC",12))):
        y=182+r*171
        a.label("Lost "+lost,84,y+44,32,PAPER)
        for j,ch in enumerate(letters):
            x=328+277*j
            a.box(x,y,216,96,fill=PAPER,radius=3)
            a.label(ch,x+36,y+45,29,"#293a38")
            a.label(str((2**("ABCD".index(ch)))*unit),x+157,y+45,35,"#293a38",align="center")
    a.label("Different labels. Identical surviving weights.",172,549,34,ACCENT,c.reveal("failed to distinguish" if n==7 else "No weighing"))

def poster(draw):
    return draw(8,1)

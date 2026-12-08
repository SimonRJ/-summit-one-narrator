"""Light the actual inventory on the shelves and pair a spare rack with successive groups."""
from pathlib import Path
import json
BACKGROUND=("#302d40","#161b2b")
BRIDGE="Cover every shelf except tonight's. Which count changes when you uncover them all?"
HEAD=[s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S051.json").read_text())["scenes"]]
WHITE,LIGHT,SPARE="#f7f2dd","#edbd6b","#89cfbe"

def check_maths():
    shelves=[3*2**n for n in range(6)]
    assert [sum(shelves[:n]) for n in range(1,7)]==[3,9,21,45,93,189]
    assert all(sum(shelves[:n])+3==3*2**n for n in range(1,7))
    assert [sum(shelves)-x for x in shelves][3:5]==[165,141]
    assert sum(5*2**n for n in range(6))==315

def draw(a,n,c):
    a.label(HEAD[n-1],56,67,40,WHITE,bold=True)
    if n==3:
        a.label("Spare",65,192,25,SPARE)
        values=[3,3,6,12,24]
        xpos=65
        for j,k in enumerate(values):
            for i in range(k): a.dot(xpos+15*i,285,5,SPARE if j==0 else LIGHT)
            a.label(str(k),xpos,330,25,WHITE)
            xpos+=15*k+30
        a.label("6 → 12 → 24 → 48",100,480,43,LIGHT,c.reveal("spare three"))
        return
    first=5 if n==8 else 3
    counts=[first*2**s for s in range(6)]
    max_n=4 if n in (1,2) else 6
    absent=3 if n==6 else 4 if n==7 else -1
    cue=("three lanterns","third sunrise","","After six nights","After five nights","storm cuts","shortfall","sixty-three groups")[n-1]
    progress=c.reveal(cue,3)
    total=0
    for row in range(max_n):
        y=154+row*66
        a.label(f"Night {row+1}",65,y,24,WHITE)
        actual=0 if row==absent else counts[row]
        shown=min(actual,max(0,int((max_n*progress-row)*actual))) if n in (1,2,8) else actual
        total+=shown
        for i in range(shown):
            a.dot(237+(i%80)*10,y-7+(i//80)*17,4,LIGHT)
        a.line([(218,y+19),(1070,y+19)],"#626275",2)
        a.label(str(shown),1090,y,28,SPARE if row==absent else WHITE)
    a.label(f"Stock on the shelves:  {total}",186,576,33,WHITE)
    if n==5:a.label("93 < 100 ≤ 189",824,576,29,SPARE,c.reveal("sixth"))

def poster(draw):
    return draw(6,1)

"""Follow each crew's closures and the smaller interior on a coordinate map."""
import json
from pathlib import Path

BACKGROUND=("#252039","#131122")
BRIDGE="Spot a booth visited by both crews. How often should it count as closed?"
HEAD=[s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S153.json").read_text())["scenes"]]
WHITE,BLUE,GOLD,GREEN="#f7f0df","#7fb7ff","#ffbd62","#9edda6"


def check_maths():
    hall={(x,y) for x in range(5) for y in range(4)}
    a={p for p in hall if p[0]>=3}
    b={p for p in hall if p[1] in (0,3)}
    assert (len(a),len(b),len(a&b),len(hall-(a|b)))==(8,10,4,6)
    safe={(x,y) for x in range(5) for y in range(5) if x!=y and x+y!=4}
    assert len(safe)==16
    assert {(x,y) for x,y in safe if 0<x<4 and 0<y<4}=={(2,1),(1,2),(3,2),(2,3)}


def draw(a,n,c):
    a.label(HEAD[n-1],66,70,42,WHITE,bold=True)
    height=4 if n<=3 else 5
    blue,gold=1,1
    if n==1: blue,gold=c.reveal("either crew",2),c.reveal("same booth",2)
    if n==2: blue,gold=c.reveal("columns D and E",2),c.reveal("first and last rows",2)
    if n==4: blue,gold=c.reveal("A camera travels",2),c.reveal("second camera moves",2)
    for x in range(5):
        a.label("ABCDE"[x],240+x*85,164,24,WHITE,align="center")
    for y in range(height):
        a.label(str(y+1),160,218+y*75,24,WHITE)
        for x in range(5):
            xx,yy=203+x*85,183+y*75
            first=x>=3 if n<=3 else x==y
            second=y in (0,3) if n<=3 else x+y==4
            border=n>=6 and (x in (0,4) or y in (0,4))
            inside=n<=5 or not border
            a.box(xx,yy,75,66,fill="#374736" if inside else "#493a45",radius=4)
            if first:
                a.box(xx+5,yy+6,28,52,fill=BLUE,radius=3,opacity=blue)
            if second:
                a.box(xx+41,yy+6,28,52,fill=GOLD,radius=3,opacity=gold)
            if border:
                a.line([(xx+4,yy+4),(xx+71,yy+62)],WHITE,3)
            elif n in (3,7,8) and not first and not second:
                if c.reveal({3:"six stay open",7:"Four interior booths",8:"surviving booths"}[n]):
                    a.line([(xx+21,yy+32),(xx+33,yy+46),(xx+56,yy+16)],GREEN,5)
    if n>=3:
        msg,cue={3:("8 + 10 − 4 = 14 closed","four crossings"),4:("25 booths","five rows"),5:("25 − (5 + 5 − 1) = 16","sixteen open"),6:("3 × 3 = 9 inside","three by three"),7:("9 − (3 + 3 − 1) = 4","Four interior booths"),8:("C2   B3   D3   C4","D three and C four")}[n]
        a.label(msg,695,321,32,WHITE,c.reveal(cue))


def poster(draw):
    return draw(8,1)

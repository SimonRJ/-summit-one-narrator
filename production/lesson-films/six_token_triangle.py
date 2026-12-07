"""Trace the three side sums and link each corner to its opposite socket."""
from itertools import permutations
import json
from pathlib import Path
BACKGROUND=("#1f2c39","#141825")
HEAD=[s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S117.json").read_text())["scenes"]]
BRIDGE="Trace the side opposite a corner. Why must its middle token be one greater when every side totals ten?"
WHITE,GOLD,BLUE,GREEN="#f1efda","#f8c470","#87cce5","#a3d5a2"
POINTS=[(338,180),(173,460),(505,460),(339,460),(422,320),(256,320)]


def check_maths():
    sol={}
    for a,b,c,x,y,z in permutations(range(1,7)):
        if b+c+x==c+a+y==a+b+z:
            sol.setdefault(b+c+x,set()).add(tuple(sorted((a,b,c))))
    assert sol[9]=={(1,2,3)} and sol[10]=={(1,3,5)} and sol[12]=={(4,5,6)}


def draw(a,n,c):
    a.label(HEAD[n-1],66,74,39,WHITE,bold=True)
    vals=([1,2,3,4,5,6] if n<5 else [4,5,6,1,2,3] if n==5 else [1,3,5,2,4,6])
    cues={1:"three corner sockets",2:"Walk the blue side",3:"corners are one",4:"middle must be six",5:"Put four",6:"opposite one chosen",7:"one more",8:"Put one"}
    show=c.reveal(cues[n],2)
    for i,(u,v,col) in enumerate(((0,1,BLUE),(1,2,GOLD),(2,0,GREEN))):
        x,y=POINTS[u];xx,yy=POINTS[v]
        a.line([(x,y),(xx,yy)],"#57636d",5)
        f=min(1,max(0,3*show-i))
        if f:a.line([(x,y),(x+(xx-x)*f,y+(yy-y)*f)],col,7)
    if n>=6:
        for i in range(3):
            x,y=POINTS[i];xx,yy=POINTS[i+3]
            a.dashed((x,y),(xx,yy),"#8a8894",3,fraction=show)
    for i,(x,y) in enumerate(POINTS):
        a.box(x-21,y-21,42,42,fill="#37485c",radius=20)
        visible=n>=4 or (n==3 and i<3)
        a.label(str(vals[i]) if visible and show else "?",x,y,26,WHITE,align="center")
    msgs={1:("Corners and middles","Tokens: 1, 2, 3, 4, 5, 6"),2:("3 side totals","All tokens + the corners again"),3:("27 − 21 = 6","Corners: 1, 2, 3"),4:("1 + 6 + 2 = 9","2 + 4 + 3 = 9"),5:("36 − 21 = 15","Corners: 4, 5, 6"),6:("30 − 21 = 9","Other two corners: 9 − chosen"),7:("Opposite middle = corner + 1","(1, 2)    (3, 4)    (5, 6)"),8:("1 + 6 + 3 = 10","3 + 2 + 5 = 10       5 + 4 + 1 = 10")}
    for i,msg in enumerate(msgs[n]):a.label(msg,604,278+106*i,30,WHITE,show)


def poster(draw):
    return draw(8,1)

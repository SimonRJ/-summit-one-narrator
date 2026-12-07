"""Keep top, front and right colours attached to physical unit-cube faces."""
import json
from collections import Counter
from itertools import product
from pathlib import Path
BACKGROUND=("#282539","#161522")
BRIDGE="Point to the one corner shared by three painted faces. Why is it excluded from every two-colour edge count?"
HEAD=[s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S145.json").read_text())["scenes"]]
RED,BLUE,CREAM,WHITE="#ed8180","#79b7e5","#eadcb0","#f7efdf"


def colours(x,y,z,third):
    return (z==1,y==0,third and x==3)


def check_maths():
    coords=list(product(range(4),range(3),range(2)))
    assert Counter(sum(colours(*v,False)) for v in coords)=={0:8,1:12,2:4}
    assert Counter(sum(colours(*v,True)) for v in coords)=={0:6,1:11,2:6,3:1}


def crate(a,third,select,clean,paint_fraction,spread):
    ox,oy=160,453
    def screen(x,y,z):
        return ox+76*x+44*y,oy+13*x-32*y-66*z
    for y in reversed(range(3)):
        for x in range(4):
            for z in range(2):
                top,front,right=colours(x,y,z,third)
                total=top+front+right
                if clean and total: continue
                def face(points,active,col,base):
                    fill=col if active else base
                    if select is not None and total!=select:
                        fill="#555061" if active else "#393747"
                    if active and (x+y+z+1)/7>paint_fraction:
                        fill=base
                    vertices=[screen(*p) for p in points]
                    a.polygon([(px+(x-1)*8*spread,py+(y-1)*5*spread-z*14*spread) for px,py in vertices],fill,"#25222b",2)
                face(((x,y,z),(x+1,y,z),(x+1,y,z+1),(x,y,z+1)),front,BLUE,"#60727d")
                face(((x+1,y,z),(x+1,y+1,z),(x+1,y+1,z+1),(x+1,y,z+1)),right,CREAM,"#7f7883")
                face(((x,y,z+1),(x+1,y,z+1),(x+1,y+1,z+1),(x,y+1,z+1)),top,RED,"#9594a0")


def draw(a,n,c):
    a.label(HEAD[n-1],56,70,39,WHITE,bold=True)
    select=2 if n==3 or n==6 else 1 if n==4 else None
    clean=n==7 and c.reveal("unpainted block")
    cue=("Paint goes","Paint the top","Four cubes lie","red alone","paint the right face","top front edge","below the top layer","four groups")[n-1]
    fraction=c.reveal(cue,2)
    crate(a,n>=5,select,clean,fraction,fraction if n in (3,6,7,8) else 0)
    msgs={
        1:("4 across × 3 deep × 2 high","24 unit cubes"),
        2:("Top: 4 × 3 = 12","Front: 4 × 2 = 8"),
        3:("Shared edge: 4 cubes","12 + 8 − 4 = 16 painted"),
        4:("Red only: 12 − 4 = 8","Blue only: 8 − 4 = 4"),
        5:("Three faces meet at a corner","That cube carries 3 colours"),
        6:("Exactly two: 3 + 2 + 1","6 cubes on the edge interiors and ends"),
        7:("3 columns × 2 rows × 1 layer","6 clean cubes"),
        8:("0 colours: 6     1 colour: 11","2 colours: 6     3 colours: 1"),
    }
    for i,msg in enumerate(msgs[n]):
        a.label(msg,644,269+i*97,26 if len(msg)>32 else 31,WHITE)
    if n==8:a.label("6 + 11 + 6 + 1 = 24",651,499,32,CREAM)


def poster(draw):
    return draw(8,1)

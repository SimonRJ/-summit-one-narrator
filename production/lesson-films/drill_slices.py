"""Five coordinate slices keep a drilled voxel identical across different cuts."""
from pathlib import Path
from itertools import product
import json

BACKGROUND=("#273848","#131f2a")
HEAD=[s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S195.json").read_text())["scenes"]]
BRIDGE="Find the already-empty voxel on the middle slice before counting the next drill."
WHITE,WOOD,AIR,DRILL="#fff0d5","#d4a678","#253442","#78d6d5"

def cuts(side,shaft):
    m=side//2
    return ([ (m,i,m) for i in range(side)],[(i,m,m) for i in range(side)],
            [(shaft[0],shaft[1],i) for i in range(side)])

def check_maths():
    for side,pos,count,left in ((5,(2,2),13,112),(5,(0,2),13,112),(5,(0,0),14,111),(3,(1,1),7,20)):
        a,b,c=map(set,cuts(side,pos))
        assert len(a|b)==2*side-1
        removed=a|b|c
        assert len(removed)==count and len(set(product(range(side),repeat=3))-removed)==left
        assert 3*side-len(a&b)-len(a&c)-len(b&c)+len(a&b&c)==count

def draw(a,n,c):
    a.label(HEAD[n-1],54,65,40,WHITE,bold=True)
    side=3 if n==8 else 5
    shaft=(0,2) if n==6 else (0,0) if n==7 else (side//2,side//2)
    tunnels=cuts(side,shaft)
    phrases={1:"cuts straight",2:"drill from left to right",3:"drill vertically",4:"middle layer",5:"common centre",6:"drill the roof shaft",7:"corner of the roof",8:"passing through its centre"}
    progress=c.reveal(phrases[n],2)
    stage=0 if n==1 else 1 if n==2 else 2
    holes={v for line in tunnels[:stage] for v in line}
    visited=set(tunnels[stage][:min(side,int(progress*side+.001))])
    holes.update(visited)
    for z in range(side):
        cell=34 if side==5 else 50
        x=65+z*(230 if side==5 else 345)
        y=240
        a.label("Layer "+str(z+1),x,y-41,28,WHITE)
        for i,j in product(range(side),repeat=2):
            v=(i,j,z)
            xx,yy=x+i*cell,y+j*cell
            a.box(xx,yy,cell-2,cell-2,radius=0,fill=AIR if v in holes else WOOD,
                  edge=DRILL if v in visited else "#667276",stroke=2)
            if v in holes:
                a.line([(xx+7,yy+7),(xx+cell-9,yy+cell-9)],DRILL,2)
        if n in (4,8):
            a.label(str(sum(1 for v in holes if v[2]==z))+" removed",x,y+side*cell+34,24,WHITE)
    a.label(f"Removed  {len(holes)}",85,528,38,DRILL)
    a.label(f"Remaining  {side**3-len(holes)}",500,528,38,WHITE)
    if n==5: a.label("15 − 3 + 1",883,528,35,WOOD,c.reveal("Put it back"))

def poster(draw):
    return draw(4,1)

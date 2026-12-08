"""Compare actual incomplete flag strips and align finishing marks on two rulers."""
import json
from pathlib import Path

BACKGROUND=("#293b38","#172924")
BRIDGE="Does the description give a bare peg or a spare flag? Which number should land on both finishing marks?"
TITLES=[s["title"] for s in json.loads((Path(__file__).parents[1]/"scripts/S201.json").read_text())["scenes"]]
WHITE,GOLD,RED,GREEN="#eeeedd","#f3cd78","#ed977d","#91c6b1"

def check_maths():
    assert [i for i in range(23,48) if i%4==3 and i%6==5]==[23,35,47]
    assert [i for i in range(23,48) if all(i%k==k-1 for k in (4,6,9))]==[35]
    assert [i for i in range(23,48) if i%4==1 and i%6==1]==[25,37]

def strips(a,y,size,total,borrow):
    a.label(str(size)+" pegs",75,y+23,26,WHITE)
    rows=(total+size-1)//size
    spacing=min(25,850/(rows*size+1))
    for rack in range(rows):
        left=205+rack*(size*spacing+14)
        a.box(left-7,y-9,spacing*(size-1)+19,73,fill="#44544a",radius=4)
        for pos in range(size):
            number=rack*size+pos
            x=left+pos*spacing
            a.line([(x,y+46),(x,y)],WHITE,2)
            if number<total or number==total and borrow:
                color=GREEN if number<total else GOLD
                a.polygon([(x,y),(x+spacing*.65,y+5),(x,y+14)],color)

def draw(a,n,c):
    a.label(TITLES[n-1],55,65,40,WHITE,bold=True)
    if n in (1,3,6):
        sizes=(4,6,9) if n==6 else (4,6)
        total=35 if n==6 else 23 if n==3 and c.reveal("twenty-three")>.5 else 11
        borrow=n==1 and c.reveal("borrowing one flag")>.5
        for i,size in enumerate(sizes): strips(a,174+111*i,size,total,borrow)
        a.label(f"{total} flags"+(" + 1 borrowed" if borrow else ""),205,532,35,GOLD)
        return
    if n==8:
        for x,k,s in ((300,35,"bare peg"),(631,36,"full racks"),(958,37,"loose flag")):
            a.box(x-94,232,188,126,fill="#42544a",edge=GREEN)
            a.label(str(k),x,283,49,GOLD,align="center")
            a.label(s,x,398,26,WHITE,align="center")
        a.line([(397,292),(529,292)],WHITE,3);a.line([(727,292),(855,292)],WHITE,3)
        return
    lo,hi=(0,24) if n==2 else (20,49)
    sizes=(4,6,9) if n==5 else (4,6)
    phase=c.reveal({2:"Mark four",4:"Add the borrowed",5:"Of the three filled",7:"set one flag aside"}[n],3)
    for row,size in enumerate(sizes):
        y=191+row*96
        a.label("× "+str(size),66,y,29,WHITE)
        a.line([(158,y),(1174,y)],"#85978b",3)
        for k in range(lo,hi+1):
            x=160+(k-lo)*1000/(hi-lo)
            if k%size==0:
                a.dot(x,y,8,GREEN)
                a.label(str(k),x,y-30,22,WHITE,align="center")
                if k>0 and all(k%v==0 for v in sizes) and (n!=7 or 23<=k+1<=47):
                    a.dot(x,y,11,GOLD,phase)
    line={2:"Together: 12, 24, …",4:"Filled: 24, 36, 48     →     Orders: 23, 35, 47",
          5:"36 fills all three     →     35 flags",7:"24 + 1 = 25          36 + 1 = 37"}[n]
    a.label(line,157,520,31,GOLD,phase)

def poster(draw):return draw(7,1)

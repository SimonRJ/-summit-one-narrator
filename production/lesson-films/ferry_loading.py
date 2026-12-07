"""Lay out physical loads next to their item-position ledger."""
from itertools import product
import json
from pathlib import Path

BACKGROUND=("#132c37","#152027")
BRIDGE="Pick a load with two carts. Which ledger line is recovered by reading it from the bow?"
HEAD=[s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S180.json").read_text())["scenes"]]
WHITE,WOOD,GOLD="#f5f3df","#dbb37a","#72cbcd"


def loads(n):
    return [seq for k in range(1,n+1) for seq in product((1,2),repeat=k) if sum(seq)==n]


def check_maths():
    assert len(loads(4))==5
    assert [sum(s.count(2)==k for s in loads(6)) for k in range(4)]==[1,5,6,1]
    assert sum(s.count(2)==2 and (2,2) not in zip(s,s[1:]) for s in loads(6))==3


def deck(a,x,y,load,unit):
    width=sum(load)*unit
    a.polygon([(x-15,y+46),(x+width+10,y+46),(x+width-8,y+68),(x+3,y+68)],"#507585")
    offset=0
    for item in load:
        ww=item*unit-4
        a.box(x+offset,y,ww,43,fill=WOOD if item==1 else GOLD,radius=5)
        a.label("C" if item==1 else "CART",x+offset+ww/2,y+20,16,"#192726",align="center",bold=True)
        offset+=unit*item


def draw(a,n,c):
    a.label(HEAD[n-1],60,70,42,WHITE,bold=True)
    grouped=sorted((s for s in loads(6) if s.count(2)==2),key=lambda s:tuple(i for i,v in enumerate(s) if v==2))
    if n in (1,3):
        idx=min(4,int(5*c.reveal("one straight lane" if n==1 else "slide that cart",3)))
        deck(a,120,285,(1,)*idx+(2,)+(1,)*(4-idx),135)
        for i in range(6):
            a.label(str(i+1),188+135*i,412,27,WHITE,align="center")
    elif n==2:
        for i,s in enumerate(sorted(loads(4),key=lambda v:(v.count(2),v))):
            deck(a,100+i%2*550,185+i//2*135,s,90)
    elif n in (4,5,6,8):
        for i,s in enumerate(grouped):
            x,y=90+i%2*585,180+i//2*141
            indices=[j+1 for j,v in enumerate(s) if v==2]
            valid=indices[1]-indices[0]>1
            a.label(f"{indices[0]}, {indices[1]}",x,y+20,25,WHITE)
            deck(a,x+90,y,s,54)
            if n==8 and c.reveal("keep item positions") and not valid:
                a.line([(x+83,y+56),(x+426,y+3)],"#e98271",5)
    else:
        for i,total in enumerate((1,5,6,1)):
            x=95+i*289
            a.label(f"{i} carts",x,224,32,WHITE)
            a.label(str(total),x+36,352,62,GOLD)
        a.label("1 + 5 + 6 + 1 = 13",355,510,43,WHITE,c.reveal("total thirteen"))


def poster(draw):
    return draw(9,1)

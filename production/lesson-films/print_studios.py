"""Animate itemised invoices, marginal cost and setup charges per design."""
import json
from pathlib import Path

BACKGROUND=("#372f41","#211e2c")
BRIDGE="Before comparing two printing bills, count the designs as well as the posters. How many times is the press set up?"
TITLES=[s["title"] for s in json.loads((Path(__file__).parents[1]/"scripts/S202.json").read_text())["scenes"]]
WHITE,INK,INDIGO,OCHRE="#f4eee0","#302b34","#8584b7","#d9a768"

def bill(setup,unit,designs,posters):return setup*designs+unit*posters

def check_maths():
    def indigo(q,jobs=1):return bill(6,3,jobs,q)
    def ochre(q,jobs=1):return bill(14,1,jobs,q)
    assert [indigo(q) for q in (3,4,5,7)]==[15,18,21,27]
    assert [q for q in range(100) if indigo(q)==ochre(q)]==[4]
    assert [max(q for q in range(24) if fn(q)<=23) for fn in (indigo,ochre)]==[5,9]
    assert indigo(8,2)==ochre(8,2)==36 and indigo(8)==30

def invoice(a,x,name,tint,setup,unit,designs,posters):
    a.box(x,151,483,329,fill=WHITE,radius=7)
    a.box(x,151,483,63,fill=tint,radius=5)
    a.label(name,x+24,185,32,INK,bold=True)
    a.label(f"{designs} setup"+("s" if designs!=1 else "")+f"  ×  ${setup}",x+24,259,29,INK)
    a.label(f"{posters} posters  ×  ${unit}",x+24,314,29,INK)
    a.line([(x+22,362),(x+460,362)],INK,2)
    a.label("Total",x+24,414,31,INK)
    a.label(f"${bill(setup,unit,designs,posters)}",x+443,414,43,INK,bold=True,align="right")

def draw(a,n,c):
    a.label(TITLES[n-1],55,66,40,WHITE,bold=True)
    a1=(6,3); a2=(14,1)
    both=n>=4
    if n==1:
        quantity=round(4*c.reveal("four posters",2));orders=[(1,quantity)]
    elif n==2:orders=[(1,4),(1,4+round(c.reveal("five posters")))]
    elif n==3:orders=[(1,3),(1,7)]
    elif n in (4,5):
        q=round(4*c.reveal("price gap",3)) if n==4 else 4+round(c.reveal("For five posters"))
        orders=[(1,q),(1,q)]
    elif n==6:orders=[(1,round(5*c.reveal("Five complete posters",1.4))),(1,round(9*c.reveal("Nine posters",1.4)))]
    else:
        designs=2 if n==7 else 1+round(c.reveal("Restoring the second"))
        orders=[(designs,8),(designs,8)]
    for i,(d,q) in enumerate(orders):
        ochre=i==1 and both
        invoice(a,93+i*582 if len(orders)>1 else 388,"Ochre" if ochre else "Indigo",
                OCHRE if ochre else INDIGO,*(a2 if ochre else a1),d,q)
    annotations={1:"One design",2:"One extra poster adds $3",3:"$12 ÷ 4 = $3 per poster",
                 4:"Setup gap: $8      Saving: $2 per poster",5:"4 posters: equal bills" if orders[0][1]==4 else "5 posters: Ochre saves $2",
                 6:"Budget: $23",7:"Two designs, eight posters altogether",8:"Each design starts a new job"}
    a.label(annotations[n],640,538,30,WHITE,align="center")

def poster(draw):return draw(6,1)

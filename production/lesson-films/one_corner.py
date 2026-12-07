"""Draw the re-recorded explanation of the seventeen-square board."""
BACKGROUND=("#203746","#142431")
BRIDGE="Trace one legal pair of horizontal dominoes. How many columns does it fill?"


def check_maths():
    assert 6*3-1==17 and divmod(17,3)==(5,2)


def draw(a,n,c):
    a.label("Seventeen squares cannot form triples",70,70,40,"#f3f2de",bold=True)
    removed=c.reveal("Remove just the one corner",1.2)
    group=c.reveal("Five pieces",3)
    order=[(col,row) for col in range(1,6) for row in range(3)]+[(0,1),(0,2)]
    for row in range(3):
        for col in range(6):
            x,y=111+col*97,209+row*94
            colr="#8bbbc7"
            if (col,row)==(0,0):
                a.box(x,y,89,85,radius=3,fill=colr,opacity=1-removed)
                continue
            k=order.index((col,row))
            if k<15*group:
                colr=("#fac572","#db9985","#a4d398","#ceacdc","#87d2d2")[k//3]
            a.box(x,y,89,85,radius=3,fill=colr)
    a.label("18 − 1 = 17",776,267,39,"#f3f2de",removed)
    a.label("17 = 5 × 3 + 2",776,375,38,"#fac572",group)


def poster(draw):
    return draw(5,1)

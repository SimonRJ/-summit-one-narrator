"""Visualise the percentage base as a changing till bar with exact money and score scales."""
from fractions import Fraction
from pathlib import Path
import json

BACKGROUND=("#202a40","#141727")
BRIDGE="When the discount is applied, which amount on the till is now the whole?"
HEAD=[s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S347.json").read_text())["scenes"]]
WHITE,GREEN,GOLD="#f1f2ea","#6dd4bb","#ffc36f"


def check_maths():
    assert 95*Fraction(3,5)==57
    assert Fraction(20,55)<Fraction(62,135) and (20*135,62*55)==(2700,3410)
    assert 800*Fraction(11,10)==880 and 880*Fraction(7,10)==616
    assert Fraction(616,800)==Fraction(77,100)


def meter(a,x,y,width,ratio,text,colour):
    a.box(x,y,width,49,fill="#465063",radius=5)
    if ratio:
        a.box(x,y,width*ratio,49,fill=colour,radius=5)
    a.label(text,x,y-27,27,WHITE)


def draw(a,n,c):
    a.label(HEAD[n-1],60,72,40,WHITE,bold=True)
    if n<=4:
        named=n in (3,4)
        show=c.reveal("three over five",1.6) if n==4 else 1
        for i in range(5):
            x=118+193*i
            a.box(x,235,179,121,fill=GREEN if i<3 and show else "#455063",radius=9)
            if named:
                a.label("19",x+90,296,37,WHITE,align="center")
        a.label("5 equal parts",115,413,33,WHITE)
        if n==4:
            a.label("3 parts × 19 = 57",558,488,38,GOLD,c.reveal("fifty-seven"))
    elif n in (5,6):
        meter(a,125,230,950,20/55,"Team A     20 / 55",GREEN)
        meter(a,125,395,950,62/135,"Team B     62 / 135",GOLD)
        if n==6:
            a.label("2700 / 7425   <   3410 / 7425",243,544,38,WHITE,c.reveal("higher accuracy"))
    elif n==10:
        meter(a,155,342,900,.8,"Original price = 100%",GREEN)
        a.label("80% remains",155,472,36,WHITE,c.reveal("eighty percent"))
    else:
        # Every price uses the same dollar scale; percentage bases are named independently.
        for i,(val,title,colour) in enumerate(((800,"Original",WHITE),(880,"After adding 10% of original",GREEN),(616,"After removing 30% of increased price",GOLD))):
            y=204+i*134
            show=n!=7 or i==2
            if n==8 and i<2:
                show=c.reveal("eight hundred dollars" if i==0 else "eight hundred and eighty dollars")
            if show:
                meter(a,126,y,900,val/900,title+"     $"+str(val),colour)
            else:
                a.label(title+"     ?",126,y-20,27,WHITE)
        if n>=9:
            a.label("1.10 × 0.70 = 0.77",361,560,32,WHITE)


def poster(draw):
    return draw(9,1)

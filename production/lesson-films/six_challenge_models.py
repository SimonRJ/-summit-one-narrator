"""Six distinct visual proofs timed within the original eleven-scene film editions."""
from fractions import Fraction
import math

from PIL import ImageFont
from functools import lru_cache

WHITE, GOLD, ICE, PINK = "#f6f2da", "#ffca6f", "#86dce0", "#e8a9c1"


@lru_cache()
def face(size):
    return ImageFont.truetype("DejaVuSans.ttf",size)


def text(d,x,y,msg,size=28,ink=WHITE):
    d.text((x,y),str(msg),fill=ink,font=face(size),anchor="lm")


def disk(d,x,y,r,col):
    d.ellipse((x-r,y-r,x+r,y+r),fill=col)


def portion(p):
    return max(0,min(1,p))


def cost_crossing(d,n,p):
    text(d,52,50,"Track both prices at the same visit count",39)
    visits=(p*5 if n==6 else (5*p if n==7 else 5+portion(p*1.6)))
    x=lambda t:140+110*t
    y=lambda v:484-8*v
    for v in range(0,43,6):
        d.line((x(0),y(v),x(7),y(v)),fill="#586478",width=1)
        text(d,77,y(v),v,20)
    for k in range(8):
        text(d,x(k)-5,519,k,20)
    for rate,base,col in [(3,15,GOLD),(6,0,ICE)]:
        d.line((x(0),y(base),x(7),y(base+7*rate)),fill=col,width=5)
        disk(d,x(visits),y(base+rate*visits),9,col)
    text(d,932,218,"A: 15 + 3v",26,GOLD)
    text(d,932,296,"B: 6v",26,ICE)
    text(d,450,564,"Visits",25)
    if n>=7 and p>.68:
        text(d,930,395,"5 visits: $30" if n==7 else "6 visits",25)
        if n==8:
            text(d,930,456,"$33 < $36",27)


def remainder_dials(d,n,p):
    text(d,52,50,"Move both remainder dials by one click",38)
    shifted=(n>=7 and p>.1)
    for mod,x in [(6,293),(9,798)]:
        y,r=285,133
        d.ellipse((x-r,y-r,x+r,y+r),outline="#778997",width=4)
        for k in range(mod):
            t=math.tau*k/mod-math.pi/2
            disk(d,x+r*math.cos(t),y+r*math.sin(t),8,ICE)
            text(d,x+(r+36)*math.cos(t)-8,y+(r+36)*math.sin(t),k,22)
        angle=(-1+(portion((p-.1)*3) if n==7 else int(shifted)))*math.tau/mod-math.pi/2
        d.line((x,y,x+(r-8)*math.cos(angle),y+(r-8)*math.sin(angle)),fill=GOLD,width=8)
        text(d,x-45,y+52,f"mod {mod}",23)
    if n>=7:
        text(d,101,500,"Shifted multiples: 72   90   108   126   144   162   180   198   216   234",25)
    if n==8:
        text(d,101,554,"Undo +1:               71   89   107   125   143   161   179   197   215   233",25,GOLD)


def marked_cards(d,n,p):
    text(d,52,50,"Count the extra marks, six cards at a time",39)
    # Fourteen packets of six cards. A packet of A has three marked cards and B has two.
    changed=0 if n==6 else (min(5,int(portion(p*1.5)*5)) if n==7 else 5)
    for i in range(14):
        x,y=85+(i%7)*153,166+(i//7)*147
        d.rounded_rectangle((x,y,x+129,y+115),radius=12,outline=GOLD if i<changed else ICE,width=3)
        for j in range(6):
            col=GOLD if j==2 and i<changed else (ICE if j<2 else "#465a63")
            disk(d,x+27+j%3*36,y+31+j//3*44,11,col)
    text(d,85,497,f"Marked: 28 + {changed} = {28+changed}",32)
    if n==8:
        text(d,564,497,"A: 5 × 6 = 30     B: 9 × 6 = 54",29)


def counter_boxes(d,n,p):
    text(d,52,50,"Three pair clues count every box twice",39)
    groups=[("A",9,GOLD),("B",12,ICE),("C",14,PINK)]
    for i,(l,r) in enumerate(((0,1),(1,2),(2,0))):
        x,y=88,145+131*i
        for k,index in enumerate((l,r)):
            name,count,colour=groups[index]
            xx=x+k*260
            d.rounded_rectangle((xx,y,xx+222,y+100),radius=10,outline=colour,width=4)
            text(d,xx+12,y+45,name,31,colour)
            if n>=7:
                for z in range(count):
                    disk(d,xx+59+(z%7)*21,y+33+34*(z//7),7,colour)
        text(d,596,y+50,"= "+str(groups[l][1]+groups[r][1]),38)
    if n>=7 and p>.25:
        text(d,775,190,"21 + 26 + 23 = 70",25)
        text(d,775,280,"One full set: 35",28)
    if n==8:
        text(d,775,390,"A = 9, B = 12, C = 14",26)


def score_transfer(d,n,p):
    text(d,52,50,"Follow each point to its new team",39)
    if n==6:
        for i,(name,extra,col) in enumerate((("A",19,GOLD),("B",14,ICE),("C",0,PINK))):
            y=185+118*i
            text(d,80,y,name,38,col)
            d.rounded_rectangle((161,y-28,446,y+28),radius=8,outline=col,width=4)
            text(d,205,y,"same base",25)
            for k in range(extra):
                disk(d,477+24*k,y,9,col)
        text(d,106,550,"Across all three teams: 84 points",29)
        return
    sent_a=round(8*portion(p*1.7)) if n==8 else 0
    sent_b=round(3*portion(p*2.1-.88)) if n==8 else 0
    scores=[36-sent_a,31-sent_b,17+sent_a+sent_b]
    for i,(score,col) in enumerate(zip(scores,(GOLD,ICE,PINK))):
        x=132+375*i
        text(d,x,155,"Team "+("ABC"[i]),30,col)
        for k in range(score):
            disk(d,x+(k%7)*33,425-(k//7)*43,12,col)
        text(d,x,509,score,38)
    if n>=7:
        text(d,412,558,"Total = 84     Equal share = 28",26)


def backward_sieve(d,n,p):
    text(d,52,50,"Work backwards through every allowed reading",39)
    values=range(25,36)
    for i,v in enumerate(values):
        x=100+96*i
        text(d,x,185,v,25)
        if n>=7 and p>.15:
            w=2*(v+5)
            text(d,x,292,w,25,GOLD if w%5==0 else "#a7a9aa")
            if w%5 and p>.40:
                d.line((x-2,307,x+38,278),fill=PINK,width=3)
            if n==8 and w%5==0:
                text(d,x,421,w//5-3,34,ICE)
    text(d,100,233,"Add 5, then double",24)
    if n>=7:
        text(d,100,353,"Keep multiples of 5",24)
    if n==8:
        text(d,100,510,"Divide by 5, then subtract 3. Inputs: 9, 11 and 13.",28,ICE)


MODELS={
    "S104":(cost_crossing,"Two prices at one crossing","Which price rises faster after the two prices meet?"),
    "S110":(remainder_dials,"Two remainder dials","Point to the first value on each dial after one more click."),
    "S115":(marked_cards,"The marked card packets","How many extra marks does one six-card packet from group A contribute?"),
    "S120":(counter_boxes,"Three overlapping counter boxes","Trace box B through the pairs. How many times does it appear?"),
    "S125":(score_transfer,"The three score trays","How many points leave each higher tray before all three scores agree?"),
    "S143":(backward_sieve,"The backwards reading filter","Which of the eleven readings survive the divisibility test?"),
}


def verify_math():
    assert [n for n in range(12) if 15+3*n==6*n]==[5] and 15+3*6<36
    assert [n for n in range(70,234) if n%6==5 and n%9==8]==list(range(71,234,18))
    assert [(a,84-a) for a in range(85) if Fraction(a,2)+Fraction(84-a,3)==33]==[(30,54)]
    assert (9+12,12+14,14+9)==(21,26,23)
    assert 36-8==31-3==17+8+3==28
    assert [x for x in range(1,40) if (x+3)*5%2==0 and 25<=(x+3)*5//2-5<=35]==[9,11,13]

"""Show the counted objects and the proof in five otherwise unrelated challenges."""
from functools import lru_cache
from itertools import permutations, product
from PIL import ImageFont

WHITE,AQUA,GOLD,GRAY="#f8f3e9","#83d6d3","#ffca78","#667f90"
@lru_cache()
def font(size):
    return ImageFont.truetype("DejaVuSans.ttf",size)

def label(d,x,y,s,size=26,colour=WHITE):
    d.text((x,y),str(s),font=font(size),anchor="lm",fill=colour)

def ladder(d,scene,p):
    counts=[1,1,2,0,2,2,4,6,10,16]
    label(d,48,53,("The missing landing","Every last jump has one source","Travel over a broken rung")[scene-6],38)
    y=lambda i:470-33*i
    for x in (205,515):
        d.line((x,y(0)+30,x,y(9)-22),fill=GRAY,width=7)
    step=min(9,int(10*p)) if scene==7 else 4 if scene==8 else 3
    for i in range(10):
        col=GOLD if i==step else AQUA
        if i==3:
            d.line((205,y(i),327,y(i)),fill=GRAY,width=6)
            d.line((398,y(i),515,y(i)),fill=GRAY,width=6)
        else: d.line((205,y(i),515,y(i)),fill=col,width=5)
        label(d,127,y(i),i,23)
        if scene==7 and i<=step or scene==8:
            label(d,557,y(i),f"{counts[i]} ways",23,col)
    if scene==8:
        d.line([(246,y(2)),(280,y(2)-12),(318,y(4)-9),(360,y(4))],fill=GOLD,width=5)
    message="Can you reach rung 9?" if scene==6 else (f"Rung {step}: {counts[step]} ways" if step<9 else "6 + 10 = 16 routes") if scene==7 else "2 → 4 skips rung 3"
    label(d,740,320,message,31,GOLD)

def neighbours(d,scene,p):
    label(d,48,52,("Which pairs sit together?","Two adjacent pairs can overlap","Only one pair qualifies")[scene-6],38)
    for i,(seq,kind) in enumerate((("ABCEDF","AB only"),("ACDBEF","CD only"),("ABECDF","Both"),("ACBEDF","Neither"))):
        y=148+i*80
        for j,ch in enumerate(seq):
            x=84+j*72
            d.rounded_rectangle((x,y-23,x+55,y+26),5,fill="#344b58")
            label(d,x+17,y,ch,30)
        label(d,560,y,kind if scene>=7 or p>(i+1)*.18 else "?",27,AQUA)
    if scene>=7:
        label(d,813,173,"AB together: 240",27)
        label(d,813,249,"CD together: 240",27)
        label(d,813,325,"Both: 96",27,GOLD)
    if scene==8:
        label(d,143,526,"(240 − 96) + (240 − 96) = 288",32,GOLD)

def statements(d,scene,p):
    label(d,50,55,("Four people, four claims","A chain fixes the last claim","Work back from Mo")[scene-6],38)
    for j,name in enumerate(("Iris","Kai","Lia","Mo")):
        x=86+294*j
        d.rounded_rectangle((x,185,x+170,279),10,fill="#314956")
        label(d,x+24,216,name,30)
        val=("true","true","false","false")[j]
        if scene==8 and p>.13*(3-j) or scene==7 and j==3 and p>.68:
            label(d,x+27,254,val,23,GOLD)
        if j<3:
            d.line((x+176,226,x+287,226),fill=AQUA,width=4)
            label(d,x+177,190,("same","opposite","same")[j],20,AQUA)
    label(d,78,380,"Mo claims: Iris and Lia have the same type.",29)
    if scene>=7:
        label(d,78,475,"Iris = Kai     and     Kai ≠ Lia     →     Iris ≠ Lia",31,GOLD)

def rectangle(d,scene,p):
    label(d,48,55,("Area 135 with a six-unit difference","Try neighbouring side lengths","Both factors increase")[scene-6],38)
    for i,x in enumerate((8,9,10)):
        u=16; xx=60+i*402; yy=385
        if scene==6 and i>0 and p<i*.27: continue
        for row in range(x):
            for col in range(x+6):
                a,b=xx+u*col,yy-u*(row+1)
                d.rectangle((a,b,a+u-1,b+u-1),outline=GRAY,fill="#315351" if x==9 else "#314557")
        label(d,xx,423,f"{x} × {x+6}",29,WHITE)
        if scene>=7:label(d,xx,472,f"Area {x*(x+6)}",27,GOLD if x==9 else WHITE)
    if scene==8: label(d,66,550,"Below 9: too small          9 fits          Above 9: too large",29,GOLD)

def fractions(d,scene,p):
    label(d,48,54,("Track the whole after each change","Rebuild the previous whole","Test the recovered pile")[scene-6],38)
    counts=(72,54,63,42)
    show=3-int(min(3,p*4)) if scene==7 else min(3,int(p*4)) if scene==8 else 3
    for i,n in enumerate(counts):
        x=67+i*309
        label(d,x,148,("Start","After removal","After gift","At the end")[i],25)
        show_value=(i>=show if scene==7 else i<=show if scene==8 else i==3)
        if show_value:
            for k in range(n):
                xx=x+(k%9)*22; yy=206+(k//9)*24
                d.ellipse((xx,yy,xx+12,yy+12),fill=GOLD if i==2 and k>=54 else AQUA)
            label(d,x,433,n,37,GOLD)
        else:label(d,x+68,300,"?",36,GRAY)
    label(d,72,525,"Keep 3 of 4 parts     →     add 9     →     keep 2 of 3 parts",30)

def verify_math():
    ways=[1]
    for k in range(1,10):
        ways.append(0 if k==3 else ways[k-1]+(ways[k-2] if k>=2 else 0))
    assert ways==[1,1,2,0,2,2,4,6,10,16]
    def flags(s):
        return abs(s.index('A')-s.index('B'))==1,abs(s.index('C')-s.index('D'))==1
    cases=[flags(s) for s in permutations("ABCDEF")]
    assert [flags(s) for s in ("ABCEDF","ACDBEF","ABECDF","ACBEDF")]==[(1,0),(0,1),(1,1),(0,0)]
    assert sum(sum(c)==1 for c in cases)==288 and cases.count((1,1))==96
    assert [t for t in product((False,True),repeat=4) if t==(t[1],not t[2],t[3],t[0]==t[2])]==[(True,True,False,False)]
    assert [x for x in range(1,136) if x*(x+6)==135]==[9]
    assert (72*3//4+9)*2//3==42 and (42//2*3-9)//3*4==72

MODELS={
    "S052":(ladder,"The last jump onto rung nine","Point to both possible previous landings. Which one is missing at the broken rung?"),
    "S060":(neighbours,"Four queues at the name-card table","Separate AB-only and CD-only orders before adding their counts."),
    "S068":(statements,"Four claims in a chain","Trace the sameness and opposition links before deciding whether Mo tells the truth."),
    "S074":(rectangle,"The rectangle that fits 135 tiles","Hold the side difference at six. How does the area change when the shorter side grows?"),
    "S142":(fractions,"The changing counter pile","Rebuild each former whole from the fraction that remains at that step.")}

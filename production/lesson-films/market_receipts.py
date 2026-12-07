"""Place itemised market receipts side by side and scale the purchases as whole units."""
import json
from pathlib import Path

BACKGROUND=("#322a25","#191817")
BRIDGE="Point to a complete receipt. When you double the quantities on it, what must happen to its price?"
HEAD=[s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S284.json").read_text())["scenes"]]
PAPER,INK,RED="#f3e8ce","#322828","#b7624e"


def check_maths():
    assert [(b,d) for b in range(35) for d in range(35) if b+2*d==27 and 2*b+2*d==34]==[(7,10)]
    assert [(p,m) for p in range(49) for m in range(49) if 3*p+m==31 and 4*p+2*m==48]==[(7,10)]
    assert [(x,y) for x in range(87) for y in range(87) if 6*x+2*y==62 and 8*x+3*y==86]==[(7,10)]


def receipt(a,x,rows,total,cancel=0):
    a.box(x,172,491,315,fill=PAPER,radius=7)
    a.label("MARKET RECEIPT",x+32,214,25,INK,bold=True)
    for i,(name,num) in enumerate(rows):
        y=282+68*i
        a.label(name,x+35,y,31,INK)
        a.label(f"× {num}",x+350,y,32,INK)
        if cancel and i==1:
            a.line([(x+24,y),(x+25+405*cancel,y)],RED,4)
    a.line([(x+22,400),(x+467,400)],INK,2)
    a.label(f"TOTAL     ${total}",x+29,446,33,INK,bold=True)


def draw(a,n,c):
    a.label(HEAD[n-1],60,76,39,PAPER,bold=True)
    if n<=4:
        first,second=(1,2,27),(2,2,34)
        labels=("Bun","Drink")
        cancel=c.reveal("price cancels") if n==4 else 0
        message="Extra bun = $34 − $27 = $7"
        reveal=c.reveal("seven dollars") if n==4 else 0
    elif n in (5,6):
        scale=2 if n==6 and c.reveal("Double the first bundle") else 1
        first,second=(3*scale,scale,31*scale),(4,2,48)
        labels=("Pen","Marker")
        cancel=c.reveal("Subtract the second bundle") if n==6 else 0
        message="2 pens = $14      1 pen = $7      1 marker = $10"
        reveal=c.reveal("ten dollars for a marker") if n==6 else 0
    else:
        scaled=n==8 and c.reveal("Multiply the first entire equation")
        first,second=((18,6,186),(16,6,172)) if scaled else ((6,2,62),(8,3,86))
        labels=("Pack X","Pack Y")
        cancel=c.reveal("Subtract the scaled first equation") if n==8 else 0
        message="16X − 18X = $172 − $186     →     −2X = −$14" if n==8 else "6 × 7 + 2 × 10 = 62       8 × 7 + 3 × 10 = 86"
        reveal=c.reveal("minus fourteen dollars") if n==8 else (1 if n>=9 else 0)
    for x,values in ((92,first),(687,second)):
        one,two,total=values
        receipt(a,x,((labels[0],one),(labels[1],two)),total,cancel)
    a.label(message,108,558,32,PAPER,reveal)


def poster(draw):
    return draw(8,1)

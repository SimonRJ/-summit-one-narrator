"""Place itemised market receipts side by side and scale the purchases as whole units."""
import json
from pathlib import Path

BACKGROUND=("#322a25","#191817")
BRIDGE="Point to a complete receipt. When you double the quantities on it, what must happen to its price?"
HEAD=[s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S284.json").read_text())["scenes"]]
PAPER,INK,RED="#f3e8ce","#322828","#b7624e"


def check_maths():
    assert [(b,d) for b in range(35) for d in range(35) if b+2*d==27 and 2*b+2*d==34]==[(7,10)]
    assert [(p,m) for p in range(39) for m in range(39) if 3*p+m==23 and 4*p+2*m==38]==[(4,11)]
    assert [(x,y) for x in range(83) for y in range(83) if 6*x+2*y==58 and 8*x+3*y==82]==[(5,14)]
    assert all(6*x+2*y==58 and 12*x+4*y==116 for x,y in ((5,14),(7,8)))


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
    if n<=2:
        first,second=(1,2,27),(2,2,34)
        labels=("Bun","Drink")
        cancel=c.reveal("cover the identical drinks") if n==1 else 1
        message="Extra bun = $34 − $27 = $7     |     Drink = $10"
        reveal=c.reveal("ten dollars") if n==2 else 0
    elif n in (3,4):
        scale=2 if n==4 else 1
        first,second=(3*scale,scale,23*scale),(4,2,38)
        labels=("Pen","Marker")
        cancel=c.reveal("Remove the matching markers") if n==4 else 0
        message="2 pens = $8      1 pen = $4      1 marker = $11"
        reveal=c.reveal("eleven dollars") if n==4 else 0
    else:
        first,second=((18,6,174),(16,6,164)) if n==6 else ((6,2,58),(8,3,82))
        labels=("Red pack","Blue pack")
        cancel=c.reveal("Subtract the smaller pile") if n==6 else 0
        message="2 red packs = $174 − $164 = $10" if n==6 else "8 × $5 + 3 × $14 = $82"
        reveal=c.reveal("Ten dollars") if n==6 else c.reveal("Their sum matches") if n==7 else 0
        if n==8:
            second=(12,4,116)
            first=(12,4,116) if c.reveal("Subtraction")>.5 else (6,2,58)
            message="Both fit:   red $7, blue $8    |    red $5, blue $14"
            reveal=c.reveal("just as well")
    for x,values in ((92,first),(687,second)):
        one,two,total=values
        receipt(a,x,((labels[0],one),(labels[1],two)),total,cancel)
    a.label(message,108,558,32,PAPER,reveal)


def poster(draw):
    return draw(8,1)

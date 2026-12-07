"""Move the glazing mark and retain the three non-overlapping corner offcuts."""
import json
from pathlib import Path

BACKGROUND=("#253147","#111b30")
BRIDGE="Raise the edge mark two units. Which offcut gains more area than the other loses?"
HEAD=[s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S181.json").read_text())["scenes"]]
WHITE,SUN="#f5f1dc","#ffd56d"


def check_maths():
    for h,area in [(2,45),(4,42)]:
        complement=96-(8*3+9*(8-h)+12*h)/2
        determinant=abs(3*h-8*12)/2
        assert area==complement==determinant
    assert 6*4/2==12


def draw(a,n,c):
    a.label(HEAD[n-1],65,68,42,WHITE,bold=True)
    if n==2:
        a.polygon([(140,476),(560,476),(140,196)],SUN,WHITE)
        if c.reveal("turn the copy"):
            a.polygon([(560,196),(560,476),(140,196)],"#76c8cd",WHITE)
        a.label("6 units",286,522,31,WHITE)
        a.label("4",92,330,30,WHITE)
        a.label("6 × 4 ÷ 2 = 12",680,335,38,SUN,c.reveal("twelve square units"))
        return
    x,y,u=155,538,44
    h=2 if n<6 else 2+2*c.reveal("raise the right-hand mark",3) if n==6 else 4
    point=lambda col,row:(x+u*col,y-u*row)
    bl,tl,tr,br=point(0,0),point(0,8),point(12,8),point(12,0)
    top,right=point(3,8),point(12,h)
    for points,colour in [((bl,tl,top),"#8498b9"),((top,tr,right),"#b38d9f"),((bl,br,right),"#72aca6"),((bl,top,right),SUN)]:
        a.polygon(list(points),colour,"#253147",3)
    a.label("12",x+5*u,576,27,WHITE)
    a.label("8",96,352,27,WHITE)
    a.label("3",x+u,157,25,WHITE)
    a.label(f"{h:.0f}" if h in (2,4) else f"{h:.1f}",x+12*u+10,y-u*h/2,25,WHITE)
    if n>=4:
        vals=([12,27,12] if n<6 else [12,9*(8-h)/2,6*h])
        for i,(area,colour) in enumerate(zip(vals,("#b9cae5","#e9bed0","#a6d9cf"))):
            a.label(f"{['Top left','Top right','Bottom right'][i]}: {area:g}",786,229+76*i,31,colour)
    if n in (5,7,8):
        a.label("Bright: 45 square units" if n==5 else "Bright: 42 square units",765,504,32,SUN,c.reveal({5:"forty-five",7:"loses three",8:"forty-two"}[n]))


def poster(draw):
    return draw(8,1)

"""Measure each cutter's separate interval and enumerate coincident completions."""
import json
from pathlib import Path
BACKGROUND=("#253b45","#192937")
BRIDGE="Mark every change of worker on the clock before adding any pieces."
HEAD=[s["heading"] for s in json.loads((Path(__file__).parents[1]/"scripts/S197.json").read_text())["scenes"]]
WHITE,GREEN,PEACH="#f4f2dd","#8ccdb8","#f0b58e"

def check_maths():
    assert 6*3+10*5==68 and 6*8+4*5==68
    assert 6*3+10*2+4*2==46 and 46+10*2.5==71
    f=lambda s:s//10+s//15
    assert f(25)==3 and min(i for i in range(31) if f(i)>=4)==30
    assert all(f(i)!=4 for i in range(31))

def draw(a,n,c):
    a.label(HEAD[n-1],58,70,41,WHITE,bold=True)
    if n<=5:
        phases={1:[(1,1,1)],2:[(3,1,0)],3:[(3,1,0),(5,1,1)],4:[(3,1,0),(2,1,1),(2,0,1)],5:[(3,1,0),(2,1,1),(2,0,1),(2.5,1,1)]}[n]
        cue=("both work","first three minutes","both cutters","Draw boundaries","twenty-five are still needed")[n-1]
        time=c.reveal(cue,4)*sum(t for t,_,_ in phases)
        start=noor=eli=0
        for duration,n_on,e_on in phases:
            used=min(duration,max(0,time-start))
            for i,on in enumerate((n_on,e_on)):
                if on and used>0:
                    a.box(200+96*start,227+i*98,96*used,53,fill=(GREEN,PEACH)[i],radius=2)
            noor+=6*used*n_on
            eli+=4*used*e_on
            start+=duration
        for i in range(10):
            x=200+96*i
            a.line([(x,193),(x,202)],WHITE,2)
            a.label(str(i),x,166,23,WHITE,align="center")
        a.label("min",1152,166,23,WHITE)
        a.label("Noor",58,251,30,GREEN);a.label("Eli",58,351,30,PEACH)
        a.label(f"Noor  {noor:g}     +     Eli  {eli:g}     =     {noor+eli:g} squares",120,512,32,WHITE) if time==start else a.label(f"Elapsed   {time:.1f} min",120,512,32,WHITE)
        return
    length=30 if n==8 else 25
    cue={6:"twenty-five seconds",7:"seconds ten and twenty",8:"second thirty"}[n]
    now=c.reveal(cue,4)*length
    a.label("Seconds after both start fresh",80,161,26,WHITE)
    for row,(name,step,col) in enumerate((("Noor",10,GREEN),("Eli",15,PEACH))):
        y=257+row*99
        a.label(name,69,y,31,col)
        a.line([(224,y),(1080,y)],"#697986",3)
        for s in range(step,31,step):
            x=224+s*28
            a.dot(x,y,12,col if s<=now else "#52606b")
            a.label(str(s),x,y+40,22,WHITE,align="center")
    a.label(f"Time   {now:.1f} s",84,520,32,WHITE)
    a.label(f"Complete pieces   {int(now//10)+int(now//15)}",638,520,32,GREEN)

def poster(draw):return draw(8,1)

"""One counter moving between teams changes the gap twice."""
BACKGROUND=("#242e43","#15202b")
BRIDGE="Track the departing and arriving counter. Which number stays constant?"
HEAD=("Whose lead is it?","A point can change both scores","Audit the umpire’s decision")

def check_maths():
    assert 14+10==13+11 and (14-10)-(13-11)==2

def draw(a,n,c):
    white,gold,blue="#f1eee3","#ebc378","#88cfe5"
    a.label(HEAD[n-1],65,68,42,white,bold=True)
    p=c.reveal(("four extra counters","counter cross","each moved counter")[n-1],2.4)
    for j,colour in enumerate((gold,blue)):
        x=70+j*625
        a.box(x,180,500,267,fill="#344255",radius=12)
        a.label(("Gold","Blue")[j],x+32,221,35,colour)
        for i in range(10):
            a.dot(x+65+(i%5)*84,287+(i//5)*57,15,colour)
    for i in range(4):
        x,y=135+i*84,400
        if n==1:a.dot(x,y,15,gold,max(0,min(1,p*4-i)))
        elif i<3:a.dot(x,y,15,gold)
        else:a.dot(x+(760-x)*p,y,15,gold)
    if n==1:
        a.label("Gold 14    |    Blue 10    |    Gap 4",95,526,34,white,c.reveal("leads by four"))
    else:
        a.label("14 + 10 = 13 + 11 = 24",80,526,33,white,p)
        a.label("Gap   4 → 2",826,526,33,gold,p)

def poster(draw):
    return draw(2,1)

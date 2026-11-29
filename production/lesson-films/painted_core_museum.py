"""A conservation museum sorts separated unit cubes by their original painted position."""
from itertools import product

BACKGROUND = ('#252d3a', '#101923')
PAPER, SKY, MINT, CORAL, GOLD, INK, EDGE, BARE = (
    '#fbf1da', '#9edaf0', '#9ddcc9', '#ff9f91', '#f7c86b',
    '#17232e', '#64788a', '#445361'
)
HEAD = (
    'Paint belongs to positions', 'Four position classes', 'Find the clean core',
    'Count edge interiors', 'Group parallel edges', 'One face stays bare',
    'Build the five-face count', 'Classify, exclude, multiply'
)
BRIDGE = ('The museum sorter begins with a cube’s original position. Which outside faces meet '
          'there, and which endpoints must be removed before repeated edges are multiplied?')


def painted_faces(p, dims, painted):
    faces = ((0, 0), (0, dims[0]-1), (1, 0), (1, dims[1]-1), (2, 0), (2, dims[2]-1))
    return sum((axis, side) in painted and p[axis] == side for axis, side in faces)


def check_maths():
    all_faces = {(0,0),(0,4),(1,0),(1,3),(2,0),(2,2)}
    tally = [painted_faces(p, (5,4,3), all_faces) for p in product(range(5), range(4), range(3))]
    assert tally.count(2) == 4*((5-2)+(4-2)+(3-2)) == 24
    six_small = {(0,0),(0,2),(1,0),(1,2),(2,0),(2,2)}
    assert sum(painted_faces(p,(3,3,3),six_small)==0 for p in product(range(3), repeat=3)) == 1
    five_faces = {(0,0),(0,6),(1,0),(1,4),(2,3)}
    by_height = [sum(painted_faces((x,y,z),(7,5,4),five_faces)==2
                     for x in range(7) for y in range(5)) for z in range(4)]
    assert by_height == [4,4,4,16] and sum(by_height) == 28


def text(a, s, x, y, size=32, col=PAPER, alpha=1, align='left'):
    a.label(s, x, y, size, col, alpha, align=align, bold=True)


def cube(a, x, y, size=72, paint=0, alpha=1):
    """One deliberately flat-isometric museum tile with 0–3 coated visible faces."""
    dx, dy = size*.52, size*.27
    top = [(x,y-dy),(x+dx,y),(x,y+dy),(x-dx,y)]
    left = [(x-dx,y),(x,y+dy),(x,y+dy+size*.62),(x-dx,y+size*.62-dy)]
    right = [(x,y+dy),(x+dx,y),(x+dx,y+size*.62-dy),(x,y+dy+size*.62)]
    cols = [BARE, SKY, MINT, CORAL]
    a.polygon(top, cols[min(paint,3)] if paint >= 1 else BARE, EDGE, 2)
    a.polygon(left, cols[min(paint,3)] if paint >= 2 else BARE, EDGE, 2)
    a.polygon(right, cols[min(paint,3)] if paint >= 3 else BARE, EDGE, 2)


def block(a, nx, ny, nz, ox=315, oy=482, step=43, gap=0, highlight=None):
    for z in range(nz):
        for y in reversed(range(ny)):
            for x in range(nx):
                px = ox + (x-y)*step*.54
                py = oy + (x+y)*step*.25 - z*step*.68
                mark = highlight(x,y,z) if highlight else 0
                cube(a, px, py, step*(.88+gap), mark)


def tray(a, x, y, label, number, colour):
    a.box(x, y, 224, 122, fill='#263747', edge=EDGE, radius=15)
    cube(a, x+55, y+45, 53, number)
    text(a, label, x+104, y+38, 24, colour)
    text(a, f'{number} painted', x+104, y+78, 21, PAPER)


def edge_bar(a, x, y, n, col, reveal=1):
    for i in range(n):
        a.box(x+i*45, y, 37, 37, fill=col if i not in (0,n-1) else CORAL,
              edge=INK, radius=5, opacity=reveal)


def draw(a, n, c):
    a.label(HEAD[n-1], 64, 70, 44, PAPER, bold=True)
    a.line([(64,125),(1214,125)], EDGE, 3)
    if n == 1:
        block(a,3,3,3,330,505,58,highlight=lambda x,y,z: 3 if (x,y,z)==(2,0,2) else 0)
        split = c.reveal('then separates')
        a.arrow((690,250),(824,250),GOLD,split,5)
        for i,p in enumerate((3,2,1,0)):
            target=(900+(i%2)*150,244+(i//2)*165)
            cube(a, 565+(target[0]-565)*split, 320+(target[1]-320)*split, 69, p)
        text(a,'Original outside',171,565,28,SKY)
        text(a,'Sort by position',871,565,29,GOLD,c.reveal('classify a cube'))
    elif n == 2:
        if c.reveal('At a corner') > .05: tray(a,70,190,'Corner',3,CORAL)
        if c.reveal('Along an edge') > .05: tray(a,354,190,'Edge',2,MINT)
        if c.reveal('Inside one large face') > .05: tray(a,638,190,'Face interior',1,SKY)
        if c.reveal('A core cube') > .05: tray(a,922,190,'Core',0,PAPER)
        a.line([(128,489),(1136,489)],EDGE,3)
        text(a,'3 outside planes',170,548,24,CORAL,align='center')
        text(a,'2 outside planes',462,548,24,MINT,align='center')
        text(a,'1 outside plane',746,548,24,SKY,align='center')
        text(a,'0 outside planes',1030,548,24,PAPER,align='center')
    elif n == 3:
        shrink = c.reveal('Remove one outside layer')
        block(a,3,3,3,330,507,62,highlight=lambda x,y,z: 0 if shrink < .2 else (0 if (x,y,z)==(1,1,1) else 1))
        if shrink > .05:
            cube(a, 474+(842-474)*shrink, 370, 91, 0)
            a.arrow((610,370),(770,370),GOLD,shrink,4)
        text(a,'3 × 3 × 3',750,221,39,SKY)
        if shrink > .1:
            text(a,'trim 1 from both ends',750,309,29,PAPER)
            text(a,'(3 − 2)³ = 1',750,402,48,GOLD,c.reveal('one by one by one'))
            text(a,'one clean core cube',750,489,30,MINT,c.reveal('exactly one'))
    elif n == 4:
        r5=c.reveal('length-five'); r4=c.reveal('length-four'); r3=c.reveal('length-three')
        text(a,'5-unit edges',94,191,28,SKY); edge_bar(a,92,235,5,MINT,r5)
        text(a,'4-unit edges',94,340,28,MINT); edge_bar(a,92,384,4,MINT,r4)
        text(a,'3-unit edges',94,489,28,GOLD); edge_bar(a,92,533,3,MINT,r3)
        text(a,'Remove both corner endpoints',590,210,29,CORAL,c.reveal('never at a corner'))
        text(a,'5 − 2 = 3',650,292,39,SKY,c.reveal('length-five'))
        text(a,'4 − 2 = 2',650,380,39,MINT,c.reveal('length-four'))
        text(a,'3 − 2 = 1',650,468,39,GOLD,c.reveal('length-three'))
        text(a,'four parallel copies',650,548,31,PAPER,c.reveal('four parallel'))
    elif n == 5:
        cols=(SKY,MINT,GOLD); nums=(3,2,1)
        for row,(col,num) in enumerate(zip(cols,nums)):
            y=193+row*120
            rr=c.reveal(('Four times three','plus four times two','plus four times one')[row])
            for k in range(4): edge_bar(a,75+k*155,y,num+2,col,rr)
            text(a,f'4 × {num}',742,y+19,36,col)
        text(a,'12 + 8 + 4 = 24',742,526,46,PAPER,c.reveal('twenty-four'))
        text(a,'4[(5−2)+(4−2)+(3−2)]',742,588,27,GOLD,c.reveal('quick check'))
    elif n == 6:
        top=c.reveal('top and four side faces'); sides=c.reveal('four side faces')
        block(a,7,5,4,340,536,37,highlight=lambda x,y,z: 1 if z==3 and top>.05 else (2 if sides>.05 and x in (0,6) and y in (0,4) else 0))
        text(a,'TOP + FOUR SIDES',795,208,30,GOLD)
        text(a,'bottom stays bare',795,262,28,PAPER,c.reveal('bottom is left bare'))
        cube(a,856,374,78,2); text(a,'bottom corner: 2',934,379,27,MINT)
        cube(a,856,493,78,3); text(a,'top corner: 3',934,498,27,CORAL)
    elif n == 7:
        text(a,'Vertical seams',92,188,30,MINT)
        # Show the first vertical seam while it is being explained; the four copies
        # then remain visible when their combined count is spoken.
        vertical=c.reveal('Each vertical edge')
        # The bottom corner qualifies because the base is bare; only the top
        # endpoint has three painted faces and must be excluded.
        for k in range(4):
            x=92+k*154
            for i in range(4):
                a.box(x+i*45,236,37,37,fill=MINT if i<3 else CORAL,
                      edge=INK,radius=5,opacity=vertical)
        text(a,'4 × 3 = 12',792,253,42,MINT,c.reveal('give twelve'))
        text(a,'Top border without corners',92,376,30,SKY)
        border=c.reveal('On the top')
        edge_bar(a,92,421,7,SKY,border); edge_bar(a,92,486,5,SKY,border)
        text(a,'2 × 5 + 2 × 3 = 16',676,432,36,SKY,c.reveal('gives sixteen'))
        text(a,'12 + 16 = 28',676,526,51,GOLD,c.reveal('twenty-eight'))
    else:
        steps=(('1','Mark painted faces',SKY),('2','Classify the position',MINT),
               ('3','Exclude endpoints',CORAL),('4','Multiply repeats',GOLD))
        for i,(num,lab,col) in enumerate(steps):
            y=177+i*103
            rr=c.reveal(('first mark','Next classify','Then remove','before multiplying')[i])
            if rr <= .03: continue
            a.box(110,y,74,74,fill=col,edge=INK,radius=37)
            text(a,num,147,y+37,34,INK,align='center')
            text(a,lab,224,y+38,32,col)
            if i<3:a.arrow((147,y+77),(147,y+100),EDGE,1,3)
        cube(a,879,231,92,3); cube(a,1052,334,92,2); cube(a,879,454,92,1)
        text(a,'test one of each',966,563,29,PAPER,align='center')


def poster(draw):
    return draw(8, 1)

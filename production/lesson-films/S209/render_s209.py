"""Render S209 from its locked, word-aligned recording and captions.

Usage: python render_s209.py recording_directory output_directory
The recording includes timeline.json, script.json, captions.vtt and narration.flac.
"""
import argparse
from bisect import bisect_right
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess

from PIL import Image, ImageDraw, ImageFont

from grid_geometry import MISSING_EDGE, audit, boundary, placements

# The drafting board uses a 1280×720 logical coordinate system. Paint the
# vector strokes and text directly into the native 1920×1080 master.
WIDTH, HEIGHT, FPS = 1920, 1080, 30
DESIGN_WIDTH = 1280


def scale(c):
    return c.width / DESIGN_WIDTH


def pixels(c, xy):
    factor=scale(c)
    return tuple(round(n*factor) for n in xy)
PAPER, INK, MUTED, GRID = '#f4f0e4', '#173a42', '#4b6268', '#7d9691'
GREEN, TEAL, BLUE, CORAL, GOLD = '#176253', '#007c77', '#325d99', '#a83e32', '#a45f03'
PALE, WASH, ROSE, RULE = '#e1ebdf', '#dfebe9', '#f4dbce', '#b7c5bc'
BROKEN = audit()
assert len(BROKEN)==30 and sum(edge is not None for edge in BROKEN.values())==6


@lru_cache(maxsize=48)
def face(size,bold=False,serif=False):
    family='DejaVuSerif' if serif else 'DejaVuSans'
    return ImageFont.truetype(family+('-Bold' if bold else '')+'.ttf',size)


@lru_cache(maxsize=900)
def lettering(txt,size,colour,bold,serif):
    f=face(size,bold,serif);l,t,r,b=f.getbbox(txt)
    tile=Image.new('RGBA',(max(r-l,1),max(b-t,1)))
    ImageDraw.Draw(tile).text((-l,-t),txt,font=f,fill=colour)
    return tile


def label(c,x,y,txt,size=26,colour=INK,bold=False,align='left',serif=False):
    tile=lettering(str(txt),round(size*scale(c)),colour,bold,serif)
    x,y=pixels(c,(x,y))
    xpos=x-{'left':0,'center':tile.width/2,'right':tile.width}[align]
    c.paste(tile,(round(xpos),round(y-tile.height/2)),tile)


def line(c,a,b,colour=GRID,width=3):
    ImageDraw.Draw(c).line([pixels(c,a),pixels(c,b)],fill=colour,width=max(1,round(width*scale(c))))


def circle(c,x,y,r,colour):
    if r>0:
        ImageDraw.Draw(c).ellipse(pixels(c,(x-r,y-r,x+r,y+r)),fill=colour)


def panel(c,x,y,w,h,colour=PALE):
    ImageDraw.Draw(c).rounded_rectangle(pixels(c,(x,y,x+w,y+h)),radius=round(16*scale(c)),fill=colour)


def ease(u):
    u=max(0.,min(1.,u))
    return u*u*(3-2*u)


class Speech:
    def __init__(self,scene):
        self.s=scene
        self.start=scene['start'];self.end=scene['end']
        self.rows=[]
        for w in scene['words']:
            self.rows.extend((t,w['start']) for t in re.findall(r'[a-z0-9]+',w['text'].casefold()))
        self.tokens=[t for t,_ in self.rows]
        self.cache={}

    def at(self,phrase):
        if phrase not in self.cache:
            needle=re.findall(r'[a-z0-9]+',phrase.casefold())
            hits=[i for i in range(len(self.rows)) if self.tokens[i:i+len(needle)]==needle]
            if len(hits)!=1:raise ValueError(f"Expected one spoken cue for {phrase!r} in chapter {self.s['n']}, got {len(hits)}.")
            self.cache[phrase]=self.rows[hits[0]][1]
        return self.cache[phrase]

    def on(self,t,phrase):return t>=self.at(phrase)
    def progress(self,t,phrase,length=.6):return ease((t-self.at(phrase))/length)


class Board:
    """The model coordinates increase upward; every diagram uses the same transform."""
    def __init__(self,c,left,bottom,step,width,height):
        self.c,self.left,self.bottom,self.step,self.width,self.height=c,left,bottom,step,width,height

    def xy(self,p):return (self.left+p[0]*self.step,self.bottom-p[1]*self.step)

    def grid(self,missing=None,axes=False,compact=False):
        c=self.c
        for x in range(self.width+1):
            line(c,self.xy((x,0)),self.xy((x,self.height)),GRID,2)
        for y in range(self.height+1):
            if missing and y==missing[0][1]:
                line(c,self.xy((0,y)),self.xy(missing[0]),GRID,2)
                line(c,self.xy(missing[1]),self.xy((self.width,y)),GRID,2)
            else:line(c,self.xy((0,y)),self.xy((self.width,y)),GRID,2)
        if axes:
            size=17 if compact else 22
            for i in range(self.width+1):label(c,*self.xy((i,-.26)),i,size,MUTED,False,'center')
            for j in range(1,self.height+1):label(c,*self.xy((-.26,j)),j,size,MUTED,False,'center')
            label(c,*self.xy((self.width+.34,0)),'x',size,MUTED,True)
            label(c,*self.xy((-.24,self.height+.3)),'y',size,MUTED,True,'center')

    def outline(self,square,colour=TEAL,width=7,progress=1,missing=None):
        x,y,s=square
        # Each edge follows the same coordinate system as the grid. When chalk is
        # missing we draw the other subsegments of that edge and leave a real gap.
        top=y+s;right=x+s
        walk=[(x+i,y) for i in range(s)]+[(right,y+i) for i in range(s)]+[(right-i,top) for i in range(s)]+[(x,top-i) for i in range(s)]+[(x,y)]
        amount=max(0.,min(1.,progress))*4*s
        for k,(a,b) in enumerate(zip(walk,walk[1:])):
            if k>=amount:break
            if missing and tuple(sorted((a,b)))==missing:continue
            f=min(1.,amount-k)
            p=(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f)
            line(self.c,self.xy(a),self.xy(p),colour,width)

    def marker(self,x,y,colour=GOLD,r=6):
        circle(self.c,*self.xy((x,y)),r,colour)

    def gap(self):
        for endpoint in MISSING_EDGE:
            self.marker(*endpoint,CORAL,max(3,self.step*.053))


def method(c,tit,txt):
    label(c,715,218,tit,29,GREEN,True)
    label(c,715,270,txt,30,INK)


def footer(c,txt,colour=GREEN):
    label(c,640,561,txt,32,colour,True,'center')


def sequence(t,start,end,items):
    span=max(.2,end-start)
    position=max(0.,min(len(items)-.00001,(t-start)/span*len(items)))
    n=int(position)
    return n,items[n],min(1,(position-n)*1.8)


def dot_array(c,x,y,cols,rows,visible,step=35,colour=TEAL):
    for k in range(visible):circle(c,x+(k%cols)*step,y-(k//cols)*step,7,colour)


def arrow(c,x1,y1,x2,y2,colour):
    line(c,(x1,y1),(x2,y2),colour,4)
    dx,dy=x2-x1,y2-y1;l=math.hypot(dx,dy);ux,uy=dx/l,dy/l
    points=[(x2,y2),(x2-15*ux-7*uy,y2-15*uy+7*ux),(x2-15*ux+7*uy,y2-15*uy-7*ux)]
    ImageDraw.Draw(c).polygon([pixels(c,p) for p in points],fill=colour)


def smalls(c,t,k):
    b=Board(c,137,468,129,3,2);b.grid()
    if k.on(t,'three cells wide'):
        label(c,330,500,'3 cells across',26,MUTED,False,'center')
    if k.on(t,'two cells tall'):
        label(c,110,338,'2',29,MUTED,True,'right')
    if k.on(t,'follow the grid lines') and not k.on(t,'six little cells'):
        b.outline((0,0,1),TEAL,6,k.progress(t,'follow the grid lines'))
    if k.on(t,'six little cells'):
        start=k.at('six little cells'); stop=k.at('can you find')
        index,square,trace=sequence(t,start,stop,placements(3,2,1))
        for j,(x,y,_) in enumerate(placements(3,2,1)[:index+1]):
            label(c,*b.xy((x+.5,y+.5)),j+1,35,TEAL,True,'center')
        b.outline(square,TEAL,6,trace)
        method(c,'Unit squares','Six positions')
    if k.on(t,'a square that covers'):
        label(c,715,355,'Can a bigger frame fit?',32,INK,True)
        footer(c,'Trace only along the grid lines.')


def slide(c,t,k):
    b=Board(c,104,457,126,3,2);b.grid()
    shift=k.progress(t,'slide it one cell',1.0)
    b.outline((shift,0,2),TEAL,8,k.progress(t,'trace a square'))
    b.marker(shift,0,GOLD,9)
    if shift:
        b.marker(0,0,MUTED,5)
        arrow(c,112,495,215,495,GOLD)
    label(c,715,206,'Starting corner',27,MUTED,True)
    label(c,715,276,'(1, 0)' if shift>=.97 else '(0, 0)' if shift<=.03 else 'Moving →',48,TEAL,True)
    if k.on(t,'now its lower left'):
        for start in (0,1):
            saved=Board(c,724+start*214,417,43,3,2);saved.grid()
            saved.outline((start,0,2),TEAL,4);saved.marker(start,0,GOLD,4)
            label(c,789+start*214,451,'('+str(start)+', 0)',21,MUTED,False,'center')
    if k.on(t,'another slide'):
        label(c,715,506,'A third start would cross the edge.',24,INK)
    if k.on(t,'make eight'):footer(c,'6 unit squares + 2 larger squares = 8')


def unit_positions(c,t,k):
    b=Board(c,99,475,90,5,3);b.grid(axes=True)
    if k.on(t,'one dot') and not k.on(t,'five positions'):
        b.outline((0,0,1),TEAL,6,k.progress(t,'one dot'))
        b.marker(0,0,GOLD,8)
    if k.on(t,'five positions'):
        start=k.at('five positions');mid=k.at('three up');end=k.at('that gives')
        if t<mid:n,s,p=sequence(t,start,mid,placements(5,1,1))
        else:n,s,p=sequence(t,mid,end,placements(5,3,1)[5:]);n+=5
        for x,y,_ in placements(5,3,1)[:n+1]:b.marker(x,y,GOLD,6)
        b.outline(s,TEAL,6,p)
        label(c,715,219,'Possible starting corners',27,GREEN,True)
        dot_array(c,727,397,5,3,n+1,44,GOLD)
    if k.on(t,'that gives fifteen'):footer(c,'5 across × 3 up = 15 unit squares')


def growth(c,t,k):
    b=Board(c,100,479,88,5,3);b.grid(axes=True)
    if t<k.at('a frame three'):
        size=2;squares=placements(5,3,size)
        if not k.on(t,'four choices across'):
            n,s,p=0,squares[0],k.progress(t,'two cells wide')
        elif not k.on(t,'and two up'):
            n,s,p=sequence(t,k.at('four choices across'),k.at('and two up'),squares[:4])
        else:
            n,s,p=sequence(t,k.at('and two up'),k.at('eight more squares'),squares[4:])
            n+=4
    else:
        size=3;squares=placements(5,3,size)
        n,s,p=sequence(t,k.at('three places across'),k.at('that adds three'),squares)
    for x,y,_ in squares[:n+1]:b.marker(x,y,GOLD,6)
    b.outline(s,TEAL,7,p)
    label(c,717,214,'Side length '+str(size),37,TEAL,True)
    if size==2:
        if k.on(t,'four choices across'):label(c,717,299,'4 across',30,INK)
        if k.on(t,'and two up'):label(c,717,350,'2 up',30,INK)
        if k.on(t,'eight more squares'):label(c,717,427,'4 × 2 = 8',40,TEAL,True)
    else:
        if k.on(t,'three places across'):label(c,717,299,'3 across',30,INK)
        if k.on(t,'only one row'):label(c,717,350,'1 up',30,INK)
        if k.on(t,'that adds three'):label(c,717,427,'3 × 1 = 3',40,TEAL,True)
    if k.on(t,'or twenty-six'):footer(c,'15 + 8 + 3 = 26 squares')


def original(c,t,k):
    b=Board(c,146,480,77,4,4)
    erased=k.on(t,'erase one short')
    b.grid(MISSING_EDGE if erased else None,axes=True)
    if erased:
        rubbed=k.progress(t,'erase one short',.85)
        if rubbed<1:
            tip=b.xy((1+rubbed,2))
            line(c,tip,b.xy((2,2)),GRID,2)
            circle(c,tip[0],tip[1]-5,5,CORAL)
        b.gap();mx,my=b.xy((1.5,2))
        arrow(c,mx+108,my-67,mx+3,my-5,CORAL)
        label(c,538,201,'Missing unit edge',28,CORAL,True)
        label(c,538,250,'(1, 2) to (2, 2)',33,INK,True)
    # The intact-board thumbnails are explicitly separate from the damaged board.
    if k.on(t,'before the chalk'):
        label(c,538,326,'Before the erasure',25,MUTED,True)
        cues=['sixteen small','nine of side two','four of side three','one of side four']
        for i,word in enumerate(cues):
            if k.on(t,word):
                mini=Board(c,544+i*171,432,17,4,4);mini.grid()
                mini.outline((0,0,i+1),TEAL,3,k.progress(t,word,.45))
                label(c,580+i*171,464,(4-i)**2,28,TEAL,True,'center')
    if k.on(t,'thirty altogether'):footer(c,'Intact board: 16 + 9 + 4 + 1 = 30')


def broken(c,t,k):
    b=Board(c,120,481,79,4,4);b.grid(MISSING_EDGE,axes=True)
    if t<k.at('for a side of length two'):
        if k.on(t,'just above'):
            s=(1,1,1) if k.on(t,'just below') else (1,2,1)
            b.outline(s,CORAL,8,missing=MISSING_EDGE);b.gap()
            label(c,652,224,'Unit squares',37,INK,True)
            for idx,(y,phrase) in enumerate([(2,'just above'),(1,'just below')]):
                if k.on(t,phrase):
                    sample=Board(c,690+200*idx,424,42,3,3);sample.grid(MISSING_EDGE)
                    sample.outline((1,y,1),CORAL,5,missing=MISSING_EDGE);sample.gap()
                    label(c,753+200*idx,466,'Above' if idx==0 else 'Below',22,MUTED,False,'center')
    else:
        cases=[(0,2,2),(1,2,2),(0,0,2),(1,0,2)]
        label(c,651,185,'Side-two squares',30,INK,True)
        if k.on(t,'draw a horizontal side') and not k.on(t,'the left edge'):
            line(c,b.xy((0,2)),b.xy((1,2)),CORAL,7)
        if k.on(t,'the left edge'):
            # Each row chooses a direction; columns distinguish the starting x.
            first=k.at('the left edge');second=k.at('one step across')
            up=k.at('extend up');down=k.at('or down')
            starts=[up,up+.32,down,down+.32]
            if t<up:
                # Only part of either two-unit candidate side still has chalk.
                if t<second:line(c,b.xy((0,2)),b.xy((1,2)),CORAL,7)
                else:line(c,b.xy((2,2)),b.xy((3,2)),CORAL,7)
            revealed=[i for i,a in enumerate(starts) if t>=a]
            if revealed:
                active=cases[revealed[-1]]
                b.outline(active,CORAL,8,ease((t-starts[revealed[-1]])/.45),MISSING_EDGE)
            for i,((x,y,s),a) in enumerate(zip(cases,starts)):
                if t<a:continue
                bx=707+(i%2)*185;by=339+(i//2)*142
                small=Board(c,bx,by,22,4,4);small.grid(MISSING_EDGE)
                small.outline((x,y,s),CORAL,4,ease((t-a)/.35),MISSING_EDGE);small.gap()
            label(c,751,213,'start x = 0',19,MUTED,False,'center')
            if t>=second:label(c,936,213,'start x = 1',19,MUTED,False,'center')
            if t>=up:label(c,691,296,'up',19,MUTED,False,'right')
            if t>=down:label(c,691,439,'down',19,MUTED,False,'right')
    b.gap()
    if k.on(t,'four more outlines'):footer(c,'Broken boundaries: 2 unit squares + 4 side-two squares',CORAL)


def big_frames(c,t,k):
    b=Board(c,121,480,79,4,4);b.grid(MISSING_EDGE,axes=True)
    if k.on(t,'side three') and not k.on(t,'middle line'):
        b.outline((0,0,3),TEAL,7,k.progress(t,'side three'))
    if k.on(t,'middle line'):
        line(c,b.xy((-.05,2)),b.xy((-.47,2)),GOLD,3)
        if k.on(t,'two cells up'):
            a=b.xy((-.42,2));arrow(c,*a,*b.xy((-.42,4)),GOLD)
        if k.on(t,'or down'):
            a=b.xy((-.42,2));arrow(c,*a,*b.xy((-.42,0)),GOLD)
        label(c,651,220,'Room from the middle',31,INK,True)
        if k.on(t,'two cells up'):label(c,651,290,'2 cells up',29,GOLD,True)
        if k.on(t,'or down'):label(c,651,344,'2 cells down',29,GOLD,True)
    if k.on(t,'large squares'):
        squares=placements(4,4,3)+placements(4,4,4)
        n,s,p=sequence(t,k.at('large squares'),k.at('so twenty-four'),squares)
        b.outline(s,TEAL,7,p,MISSING_EDGE)
    if k.on(t,'so twenty-four'):
        panel(c,610,190,584,237,WASH)
        label(c,900,236,'Complete squares',30,GREEN,True,'center')
        label(c,900,308,'30 − 2 − 4 = 24',46,TEAL,True,'center')
        label(c,900,375,'14 + 5 + 4 + 1 = 24',28,INK,False,'center')
    b.gap()
    if k.on(t,'count by side length'):footer(c,'Choose a size. Trace the entire boundary.')


ART=[smalls,slide,unit_positions,growth,original,broken,big_frames]


def captions_at(t,captions,starts):
    i=bisect_right(starts,t)-1
    return captions[i]['text'] if i>=0 and t<captions[i]['end'] else ''


def frame(t,film):
    timeline,script,scenes,starts,caption_starts=film
    i=max(0,bisect_right(starts,t)-1)
    c=Image.new('RGB',(WIDTH,HEIGHT),PAPER)
    label(c,63,45,'GRID GEOMETRY',21,GREEN,True)
    label(c,63,104,script['scenes'][i]['heading'],43,INK,True,'left',True)
    line(c,(64,147),(1216,147),RULE,2)
    ART[i](c,t,scenes[i])
    ImageDraw.Draw(c).rectangle(pixels(c,(0,603,1280,720)),fill=INK)
    message=captions_at(t,timeline['captions'],caption_starts)
    if message:
        rows=['']
        for word in message.split():
            new=(rows[-1]+' '+word).strip()
            if rows[-1] and face(30).getlength(new)>1140:rows.append(word)
            else:rows[-1]=new
        if len(rows)>2:raise ValueError('Caption did not fit: '+message)
        for j,row in enumerate(rows):label(c,640,661+(j-(len(rows)-1)/2)*37,row,30,'#fffaf1',False,'center')
    return c


def load(timeline,script):
    assert len(timeline['scenes'])==len(script['scenes'])==len(ART)
    scenes=[Speech(s) for s in timeline['scenes']]
    for truth,actual in zip(script['scenes'],scenes,strict=True):
        assert actual.tokens==re.findall(r'[a-z0-9]+',truth['narration'].casefold()),truth['n']
    return timeline,script,scenes,[s.start for s in scenes],[x['start'] for x in timeline['captions']]


def render(recording,output):
    timeline=json.loads((recording/'timeline.json').read_text())
    script=json.loads((recording/'script.json').read_text())
    if script['id']!='S209' or timeline.get('id')!='S209':
        raise ValueError('S209 needs its own spoken-word alignment')
    if timeline.get('narration_reference')!='0f3304a393ee504e9fa22537267ac03f150569a5fab0859616f261d009513362':
        raise ValueError('The aligned performance has a different voice reference.')
    film=load(timeline,script)
    for scene in timeline['scenes']:frame(scene['speech_end'],film)
    output.mkdir(parents=True,exist_ok=True)
    path=output/'S209.mp4'
    args=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{WIDTH}x{HEIGHT}','-framerate','30','-i','-',
          '-i',str(recording/'narration.flac'),'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast',
          '-crf','18','-threads','3','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',str(path)]
    with subprocess.Popen(args,stdin=subprocess.PIPE) as enc:
        for n in range(math.ceil(FPS*timeline['duration'])):enc.stdin.write(frame(n/FPS,film).tobytes())
        enc.stdin.close()
        if enc.wait():raise RuntimeError('S209 render failed')
    poster_t=film[2][1].at('two larger squares')
    frame(poster_t,film).save(output/'S209-poster.jpg',quality=92)
    shutil.copyfile(recording/'captions.vtt',output/'S209.vtt')
    guide={'title':script['title'],'seconds':math.ceil(FPS*timeline['duration'])/FPS,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
           'bridge':'Try tracing a large square with your finger. Does the missing chalk break its outline or lie inside it?',
           'transcript':[s['narration'] for s in script['scenes']],
           'chapters':[{'title':s['heading'],'start':speech.start if i else 0} for i,(s,speech) in enumerate(zip(script['scenes'],film[2]))]}
    (output/'S209-guide.json').write_text(json.dumps(guide,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('recording',type=Path);arg.add_argument('output',type=Path)
    opts=arg.parse_args();render(opts.recording,opts.output)

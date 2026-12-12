"""Rebuild S051's eight diagrams against the published lampmaker narration.

Usage: python tools/video/render_lampmaker.py S051.mp4 S051.vtt output-directory
Inputs are the MP4 and VTT assets of lesson-film-s051-c8fc428e46b4.
"""
import argparse
from bisect import bisect_right
from functools import lru_cache
import hashlib
from pathlib import Path
import re
import subprocess

from PIL import Image, ImageDraw, ImageFont

# Scene positions use a 1280 × 720 design grid. Rasterise shapes and type at master resolution.
SIZE = (1920, 1080)
SCALE = SIZE[0] / 1280
FPS = 30
FRAMES = 4565
SOURCE_SHA = 'c8fc428e46b435dc69c4e5aab0b28b998a0b4ca43f25933df6c5a11bcc434e82'
NAVY, ROOF, PANEL, LINE = '#152838', '#203948', '#264552', '#62808a'
WHITE, MIST, GOLD, MINT, CORAL = '#fff7e3', '#c5d7d7', '#ffc970', '#91e2cc', '#ffad9e'
STARTS = [0, 16.92, 34.2, 51, 68.76, 87.48, 106.68, 124.28]
TITLES = ['How many lanterns are in the shop?', 'One night or every night?',
          'Add one spare group', 'Find the stock from the next shelf',
          'When can the order be filled?', 'What if one night is lost?',
          'Which shelf is missing?', 'How big was the first shelf?']


def px(value):
    return round(value * SCALE)


def bounds(*coordinates):
    return tuple(px(value) for value in coordinates)


@lru_cache(maxsize=80)
def font(size, bold=False, serif=False):
    face = 'DejaVuSerif' if serif else 'DejaVuSans'
    return ImageFont.truetype(face + ('-Bold' if bold else '') + '.ttf', px(size))


@lru_cache(maxsize=900)
def lettering(value, size, colour, bold, serif):
    # Cache captions, labels and equations; only their positions change across frames.
    face = font(size, bold, serif)
    left, top, right, bottom = face.getbbox(value)
    tile = Image.new('RGBA', (max(1, right-left), max(1, bottom-top)))
    ImageDraw.Draw(tile).text((-left, -top), value, font=face, fill=colour)
    return tile


def ink(canvas, x, y, value, size=30, colour=WHITE, bold=False, align='left', serif=False):
    tile = lettering(str(value), size, colour, bold, serif)
    x = px(x) - {'left': 0, 'center': tile.width/2, 'right': tile.width}[align]
    canvas.paste(tile, (round(x),round(px(y)-tile.height/2)), tile)


def ease(t, start, duration=.55):
    p = min(1., max(0., (t-start)/duration))
    return p*p*(3-2*p)


def rect(c, x, y, w, h, fill, radius=12, outline=None):
    if w>0 and h>0:
        ImageDraw.Draw(c).rounded_rectangle(bounds(x,y,x+w,y+h),
                                             radius=max(0,px(min(radius,w/2,h/2))), fill=fill,
                                             outline=outline,width=px(2) if outline else 1)


def line(c, coords, colour=LINE, width=3):
    ImageDraw.Draw(c).line([bounds(x,y) for x,y in coords], fill=colour, width=px(width))


def lantern(c, x, y, scale, colour=GOLD):
    if scale<.06: return
    d=ImageDraw.Draw(c)
    def xy(a,b): return bounds(x+a*scale, y+b*scale)
    def poly(points, fill): d.polygon([xy(*p) for p in points], fill)
    d.arc([xy(-12,-29),xy(12,-6)],180,360,fill=colour,width=max(1,px(3*scale)))
    poly([(-18,-14),(18,-14),(13,15),(-13,15)],colour)
    poly([(-12,-9),(12,-9),(8,11),(-8,11)],ROOF)
    poly([(-6,8),(-1,-5),(5,4),(4,10),(-4,10)],colour)
    poly([(-18,15),(18,15),(18,19),(-18,19)],colour)


def note(c, value):
    ink(c,640,553,value,31,MINT,True,'center')


def shop(c,t):
    # Each shelf represents new work from one night; finished shelves stay in the shop.
    d=ImageDraw.Draw(c)
    d.arc(bounds(738,155,1186,585),180,360,fill=LINE,width=px(5))
    line(c,[(738,370),(738,468),(1186,468),(1186,370)],LINE,5)
    d.ellipse(bounds(913,199,981,267), fill=GOLD)
    d.ellipse(bounds(933,186,1001,254), fill=NAVY)
    for x,y in [(834,254),(1030,241),(1080,302)]:
        line(c,[(x-5,y),(x+5,y)],MIST,2)
        line(c,[(x,y-5),(x,y+5)],MIST,2)
    for n,qty,start,y in [(1,3,.7,279),(2,6,4.3,414)]:
        if t<start: continue
        ink(c,78,y-48,'Night '+str(n),26,MIST,True)
        line(c,[(77,y+32),(666,y+32)],LINE,5)
        for j in range(qty):
            p=ease(t,start+.24*j)
            lantern(c,140+82*j,y+15*(1-p),1.24*p,GOLD if n==1 else MINT)
    if t>9.05: ink(c,959,391,'Nothing leaves',27,WHITE,True,'center')
    if t>13.25: note(c,'Stock after two nights = 3 + 6 = 9')


def ledger(c,t):
    for i,(new,stock,start) in enumerate([(3,3,17),(6,9,19.9),(12,21,20.65),(24,45,27.75)]):
        if t<start: continue
        x=74+i*288; y=180+24*(1-ease(t,start))
        rect(c,x,y,259,266,PANEL,18)
        ink(c,x+130,y+42,'NIGHT '+str(i+1),25,MIST,True,'center')
        ink(c,x+130,y+114,new,63,GOLD,True,'center')
        ink(c,x+130,y+167,'new lanterns',24,WHITE,False,'center')
        line(c,[(x+24,y+197),(x+235,y+197)])
        if t>24.2 and (i<3 or t>30.67):
            ink(c,x+130,y+230,'Stock  '+str(stock),27,MINT,True,'center')
    if t>30.67: note(c,'21 already on hand + 24 new = 45 in stock')
    elif t>24.2: note(c,'3 + 6 + 12 = 21 in stock')
    elif t>22: note(c,'The third night adds 12.')


def ribbon(c,t):
    # All bars use one scale and share exact boundaries, including the spare piece.
    x0,unit,y=114,21.8,285
    spare=t>=39.68
    first=x0 if spare else x0+3*unit
    groups=[3,3,6,12,24] if spare else [3,6,12,24]
    merged=0
    for boundary,count in [(42.35,1),(45.15,2),(47.7,3),(49.25,4)]:
        if t>=boundary: merged=count
    if merged:groups=[sum(groups[:merged+1])]+groups[merged+1:]
    x=first
    for i,count in enumerate(groups):
        w=unit*count
        colour=MINT if spare and i==0 else GOLD
        rect(c,x+1,y,w-2,74,colour,4)
        ink(c,x+w/2,y+37,count,29,NAVY,True,'center')
        for k in range(1,count):
            line(c,[(x+unit*k,y+62),(x+unit*k,y+73)],NAVY,1)
        if spare and i==0 and not merged: ink(c,x+w/2,y-33,'spare',23,MINT,True,'center')
        x+=w
    if t<39.68:
        if t>36.95:note(c,'3 + 6 + 12 + 24 = 45')
    else:
        if merged==0:note(c,'Put the spare 3 beside the first 3.')
        else:note(c,['','3 + 3 = 6','6 + 6 = 12','12 + 12 = 24','24 + 24 = 48'][merged])


def next_shelf(c,t):
    ink(c,640,202,'Stock through tonight',39,MIST,True,'center')
    if t>=54.77:
        ink(c,640,281,'+ the first shelf',45,GOLD,False,'center')
    if t>=57.08:
        line(c,[(260,329),(1020,329)],LINE,4)
        ink(c,640,386,'= tomorrow’s shelf',49,MINT,True,'center')
    if t>=58.76:
        # Two equal blocks show why tomorrow's output doubles from 96 to 192.
        rect(c,284,442,345,55,PANEL,6)
        ink(c,456,470,'96',30,GOLD,True,'center')
        if t>=61.22:
            progress=ease(t,61.22,.7)
            rect(c,635,442,345*progress,55,PANEL,6)
            if progress>.5:ink(c,808,470,'96',30,GOLD,True,'center')
        if t<61.22:note(c,'Night 6 makes 96 lanterns.')
        elif t<65.46:note(c,'Night 7 would make 2 × 96 = 192.')
        else:note(c,'Stock after night 6 = 192 − 3 = 189')


def order(c,t):
    left,right,y=100,1180,369
    x=lambda n:left+(right-left)*n/200
    line(c,[(left,y),(right,y)],MIST,4)
    for n in (0,50,100,150,200):
        line(c,[(x(n),y-7),(x(n),y+10)],MIST,3)
        ink(c,x(n),y+35,n,23,MIST,False,'center')
    line(c,[(x(100),206),(x(100),y-12)],CORAL,3)
    ink(c,x(100),178,'Order needs 100',31,CORAL,True,'center')
    phase=ease(t,75.25,.8)
    if phase:
        stock=93*phase+(189-93)*ease(t,77.58,1)
        rect(c,left,y-44,x(stock)-left,29,MINT,5)
        ink(c,x(stock),y-80,'Night 6 · 189' if t>=78.58 else 'Night 5 · 93' if t>=76.05 and t<77.58 else '',27,WHITE,True,'center')
    if 71.88<=t<75.25:
        ink(c,640,478,'After night 5: next shelf − first shelf = 96 − 3',28,MIST,False,'center')
    if t>80.76:note(c,'93 < 100 ≤ 189  ·  Fill the order after night 6.')
    elif t>71.88:note(c,'Look at everything in stock at sunrise.')


def outage(c,t):
    xs=[80+n*192 for n in range(6)]
    for i,(x,value) in enumerate(zip(xs,[3,6,12,24,48,96])):
        rect(c,x,198,160,200,PANEL,15)
        ink(c,x+80,237,'Night '+str(i+1),25,MIST,True,'center')
        if i==3:
            ink(c,x+80,305,'×',64,CORAL,True,'center')
            ink(c,x+80,364,'power cut',23,CORAL,False,'center')
        elif i<3 or (i==4 and t>=92.95) or (i==5 and t>=95.62):
            ink(c,x+80,310,value,46,GOLD,True,'center')
    if t>=103.55:note(c,'189 − 24 = 165 lanterns in stock')
    elif t>=98.35:note(c,'Only the 24 from night 4 are missing.')
    elif t>=90.65:note(c,'The calendar keeps going.')


def missing(c,t):
    x,y,unit=117,237,5.5
    rect(c,x,y,189*unit,68,ROOF,6,LINE)
    if t>=109.3:
        rect(c,x,y,141*unit*ease(t,109.3,.9),68,MINT,6)
        if t>109.95:ink(c,x+141*unit/2,y+34,'Ledger: 141',32,NAVY,True,'center')
    if t>=114.62:
        ink(c,x+189*unit,y-38,'Full stock: 189',29,MIST,True,'right')
    if t>=116.24:
        rect(c,x+141*unit,y,48*unit,68,CORAL,6)
        ink(c,x+165*unit,y+34,'Missing: 48',28,NAVY,True,'center')
    if t>=118.2:
        for i,v in enumerate([3,6,12,24,48,96]):
            xpos=102+i*183
            colour=GOLD if i==4 and t>=121.05 else PANEL
            rect(c,xpos,370,164,100,colour)
            fg=NAVY if colour==GOLD else WHITE
            ink(c,xpos+82,397,'Night '+str(i+1),20,fg,False,'center')
            ink(c,xpos+82,442,v,34,fg,True,'center')
    if t>=121.04:note(c,'Exactly one shelf held 48. It was night 5.')


def reverse(c,t):
    if t<133.07:
        ink(c,640,301,'? lanterns in the first group',48,GOLD,True,'center')
        if t>=129.08:note(c,'Six nights together make 315 lanterns.')
        return
    for i,(q,start) in enumerate([(1,133.06),(2,133.92),(4,134.59),(8,135.34),(16,136.19),(32,137.32)]):
        if t<start:continue
        x=100+i*184
        ink(c,x+78,208,'Night '+str(i+1),24,MIST,True,'center')
        for k in range(q):
            a=k%8;b=k//8
            rect(c,x+4+a*19,328-b*24,16,18,GOLD,3)
        ink(c,x+78,404,str(q)+' group'+('s' if q>1 else ''),25,GOLD,True,'center')
    if t>=144.87:note(c,'315 ÷ 63 = 5 lanterns in the first group')
    elif t>=140.76:note(c,'315 lanterns ÷ 63 equal groups = ?')
    elif t>=139.54:note(c,'1 + 2 + 4 + 8 + 16 + 32 = 63 groups')
    if t>147.2:ink(c,640,481,'For any doubling run: stock = next shelf − first shelf.',27,MIST,False,'center')


SCENES=[shop,ledger,ribbon,next_shelf,order,outage,missing,reverse]


def read_captions(path):
    def seconds(text):
        h,m,s=text.split(':')
        return 3600*int(h)+60*int(m)+float(s)
    return [(seconds(a),seconds(b),' '.join(body.split())) for a,b,body in
            re.findall(r'([\d:.]+) --> ([\d:.]+)\n([^\n]+(?:\n[^\n]+)*)',path.read_text())]


def frame(t,captions):
    c=Image.new('RGB',SIZE,NAVY)
    scene=bisect_right(STARTS,t)-1
    if t<.4:scene=0
    ink(c,68,52,'THE NIGHT-SHIFT LAMPMAKER',25,GOLD,True)
    ink(c,68,109,TITLES[scene],46,WHITE,True,serif=True)
    line(c,[(68,150),(1212,150)],LINE,2)
    SCENES[scene](c,t)
    rect(c,0,604,1280,116,'#0d1c29',0)
    for start,end,message in captions:
        if start<=t<end:
            words=message.split();lines=['']
            for word in words:
                segment=(lines[-1]+' '+word).strip()
                if font(31).getlength(segment)>px(1140) and lines[-1]:
                    lines.append(word)
                else: lines[-1]=segment
            for i,row in enumerate(lines):
                ink(c,640,661+(i-(len(lines)-1)/2)*39,row,31,WHITE,False,'center')
            break
    return c


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('captions',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    if hashlib.sha256(args.source.read_bytes()).hexdigest()!=SOURCE_SHA:
        raise ValueError('Expected the published 152-second lampmaker performance.')
    captions=read_captions(args.captions)
    assert len(captions)==55 and captions[-1][1]==147.07, 'Unexpected caption edition'
    args.output.mkdir(parents=True,exist_ok=True)
    destination=args.output/'S051.mp4'
    command=['ffmpeg','-y','-nostdin','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{SIZE[0]}x{SIZE[1]}',
             '-framerate',str(FPS),'-i','-','-i',str(args.source),'-map','0:v:0','-map','1:a:0',
             '-c:v','libx264','-threads','3','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',
             '-c:a','copy','-movflags','+faststart',str(destination)]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as encoder:
        for n in range(FRAMES):
            encoder.stdin.write(frame(n/FPS,captions).tobytes())
        encoder.stdin.close()
        if encoder.wait():raise RuntimeError('Video encoder failed')
    frame(8.8,[]).save(args.output/'S051-poster.jpg',quality=90)
    (args.output/'S051.vtt').write_bytes(args.captions.read_bytes())


if __name__=='__main__':main()

"""A progressive ballast gantry for missing, weighted and structured means."""

BACKGROUND = ('#102536', '#07131d')
PAPER, SKY, MINT, CORAL, GOLD, INK, EDGE, STEEL = (
    '#fbf3df', '#8fd5ef', '#94ddc2', '#ff9c8d', '#f5c967',
    '#10202d', '#607b91', '#9eb0bd'
)
HEAD = (
    'Balance the full load', 'Recover the hidden crate',
    'Two decks have different counts', 'Do not average the two means',
    'Use symmetry in an odd run', 'Build the seven readings',
    'Track one changed reading', 'Choose the shortest reliable route'
)
BRIDGE = ('The gantry keeps total and count on separate gauges. Which quantity changes, '
          'and can symmetry replace a long calculation?')


def check_maths():
    assert sum((6, 10, 14)) / 3 == 10
    assert 5 * 18 - sum((11, 16, 19, 23)) == 21
    assert 3 * 12 + 7 * 18 == 162 and 162 / 10 == 16.2
    values = list(range(25, 38, 2))
    assert values == [25, 27, 29, 31, 33, 35, 37]
    assert sum(values) == 217 and sum(values) / len(values) == 31
    assert (217 + 14) / 7 == 33


def text(a, s, x, y, size=32, col=PAPER, alpha=1, align='left'):
    a.label(s, x, y, size, col, alpha, align=align, bold=True)


def crate(a, x, y, value, colour=SKY, alpha=1, width=112, height=82):
    a.box(x, y, width, height, fill='#1d394b', edge=colour, radius=12, opacity=alpha)
    a.line([(x+12, y+14), (x+width-12, y+height-14)], colour, 2)
    a.line([(x+width-12, y+14), (x+12, y+height-14)], colour, 2)
    text(a, value, x+width/2, y+height/2, 34, PAPER, alpha, align='center')


def gauge(a, x, y, title, value, colour, alpha=1, width=250):
    a.box(x, y, width, 138, fill='#172f40', edge=EDGE, radius=18, opacity=alpha)
    text(a, title, x+width/2, y+32, 21, colour, alpha, align='center')
    a.line([(x+18, y+57), (x+width-18, y+57)], EDGE, 2)
    text(a, value, x+width/2, y+97, 45, PAPER, alpha, align='center')


def gantry(a, x1, x2, y, alpha=1):
    a.line([(x1, y), (x2, y)], STEEL, 9)
    a.line([(x1+25, y), (x1+25, y+95)], STEEL, 7)
    a.line([(x2-25, y), (x2-25, y+95)], STEEL, 7)


def draw(a, n, c):
    a.label(HEAD[n-1], 64, 70, 43, PAPER, bold=True)
    a.line([(64, 125), (1214, 125)], EDGE, 3)

    if n == 1:
        gantry(a, 120, 760, 190)
        for i, value in enumerate(('6', '10', '14')):
            x = 170 + i*205
            show = c.reveal(('six', 'ten and fourteen', 'ten and fourteen')[i])
            a.line([(x+56, 190), (x+56, 265)], STEEL, 4)
            crate(a, x, 265, value, (SKY, MINT, GOLD)[i], show)
        a.arrow((305, 430), (305, 510), GOLD, c.reveal('Sharing thirty equally'), 5)
        a.arrow((510, 430), (510, 510), GOLD, c.reveal('Sharing thirty equally'), 5)
        a.arrow((715, 430), (715, 510), GOLD, c.reveal('Sharing thirty equally'), 5)
        for x in (249, 454, 659):
            crate(a, x, 510, '10', MINT, c.reveal('ten kilograms per hook'))
        gauge(a, 872, 190, 'TOTAL', '30 kg', GOLD, c.reveal('total is thirty'))
        gauge(a, 872, 356, 'COUNT', '3 hooks', SKY, c.reveal('across three hooks'))
        text(a, '30 ÷ 3 = 10', 997, 570, 43, MINT, c.reveal('mean is the equal-share'), align='center')

    elif n == 2:
        for i, value in enumerate(('11', '16', '19', '23', '?')):
            crate(a, 70+i*145, 205, value, CORAL if value == '?' else SKY,
                  c.reveal('Four labels') if value != '?' else c.reveal('hidden crate'), 112)
        gauge(a, 850, 172, 'MEAN × COUNT', '18 × 5 = 90', GOLD, c.reveal('ninety kilograms'), 300)
        text(a, '11 + 16 + 19 + 23 = 69', 120, 390, 40, PAPER, c.reveal('total sixty-nine'))
        a.arrow((630, 408), (827, 408), EDGE, c.reveal('must weigh'), 5)
        crate(a, 915, 382, '21', MINT, c.reveal('twenty-one kilograms'), 150, 100)
        text(a, '90 − 69 = 21', 640, 563, 54, GOLD, c.reveal('ninety minus sixty-nine'), align='center')

    elif n == 3:
        text(a, 'UPPER DECK', 255, 170, 25, SKY, align='center')
        text(a, 'LOWER DECK', 940, 170, 25, GOLD, align='center')
        for i in range(3):
            crate(a, 80+i*130, 225, '12', SKY, c.reveal('three crates'), 102)
        for i in range(7):
            crate(a, 530+(i%4)*145, 225+(i//4)*112, '18', GOLD, c.reveal('seven crates'), 102)
        text(a, '3 × 12 = 36', 255, 455, 40, SKY, c.reveal('thirty-six'), align='center')
        text(a, '7 × 18 = 126', 940, 455, 40, GOLD, c.reveal('one hundred and twenty-six'), align='center')
        text(a, '(36 + 126) ÷ 10 = 16.2 kg', 640, 575, 51, MINT, c.reveal('sixteen point two'), align='center')

    elif n == 4:
        text(a, '(12 + 18) ÷ 2 = 15', 320, 218, 48, CORAL, c.reveal('gives fifteen'), align='center')
        cross = c.reveal('equal weight')
        if cross > .02:
            a.line([(115, 177), (520, 278)], CORAL, 9)
            a.line([(520, 177), (115, 278)], CORAL, 9)
        a.line([(650, 276), (1130, 276)], EDGE, 7)
        for i in range(10):
            x = 674 + i*44
            colour = SKY if i < 3 else GOLD
            a.box(x, 245, 34, 62, fill=colour, edge=INK, radius=7, opacity=c.reveal('seven of the ten'))
        a.line([(986, 220), (986, 342)], MINT, 6)
        text(a, '12', 650, 375, 28, SKY)
        text(a, '16.2', 986, 375, 34, MINT, c.reveal('sixteen point two'), align='center')
        text(a, '18', 1130, 375, 28, GOLD, align='right')
        text(a, 'more crates pull the mean closer', 890, 489, 35, PAPER, c.reveal('closer to eighteen'), align='center')
        text(a, 'Equal counts are the only shortcut.', 640, 573, 36, GOLD, c.reveal('only when'), align='center')

    elif n == 5:
        text(a, 'seven consecutive odd readings', 640, 177, 31, SKY, c.reveal('Seven consecutive odd'), align='center')
        xs = [190+i*150 for i in range(7)]
        for i, x in enumerate(xs):
            a.box(x, 272, 88, 88, fill='#19384a', edge=EDGE, radius=44, opacity=1)
            if i == 3:
                text(a, '31', x+44, 316, 37, GOLD, c.reveal('thirty-one'), align='center')
            else:
                text(a, '?', x+44, 316, 35, STEEL, c.reveal('readings'), align='center')
        for i in range(6):
            text(a, '+2', (xs[i]+xs[i+1])/2+44, 409, 24, MINT, c.reveal('step by two'), align='center')
        a.line([(xs[3]+44, 220), (xs[3]+44, 252)], GOLD, 5)
        text(a, 'mean = middle reading', 640, 513, 46, GOLD, c.reveal('middle reading'), align='center')

    elif n == 6:
        values = (25, 27, 29, 31, 33, 35, 37)
        for i, value in enumerate(values):
            x = 145+i*145
            crate(a, x, 220, str(value), GOLD if value == 31 else SKY,
                  c.reveal(str(value)) if value in (31,) else c.reveal('Three odd readings'), 104)
        text(a, '25 + 37 = 62', 280, 398, 31, MINT, c.reveal('Opposite pairs'))
        text(a, '27 + 35 = 62', 640, 398, 31, MINT, c.reveal('Opposite pairs'), align='center')
        text(a, '29 + 33 = 62', 1000, 398, 31, MINT, c.reveal('Opposite pairs'), align='right')
        text(a, '217 ÷ 7 = 31', 640, 548, 55, GOLD, c.reveal('two hundred and seventeen divided'), align='center')

    elif n == 7:
        gauge(a, 90, 185, 'OLD TOTAL', '217', SKY, c.reveal('two hundred and seventeen'), 280)
        gauge(a, 910, 185, 'NEW TOTAL', '231', GOLD, c.reveal('two hundred and thirty-one'), 280)
        a.arrow((400, 255), (880, 255), EDGE, c.reveal('increases by fourteen'), 5)
        crate(a, 560, 188, '+14', CORAL, c.reveal('increases by fourteen'), 160, 100)
        text(a, 'count stays 7', 640, 370, 36, PAPER, c.reveal('count remains seven'), align='center')
        text(a, 'mean change = 14 ÷ 7 = 2', 640, 470, 48, MINT, c.reveal('which is two'), align='center')
        text(a, '31 + 2 = 33', 640, 573, 55, GOLD, c.reveal('new mean is thirty-three'), align='center')

    else:
        rows = (
            ('MISSING', 'mean × count, then subtract', SKY, 'missing value'),
            ('GROUPS', 'combine totals and counts', GOLD, 'unequal groups'),
            ('SPACED', 'use the symmetric centre', MINT, 'equally spaced'),
            ('CHANGE', 'total change ÷ count', CORAL, 'one reading changes')
        )
        for i, (key, rule, colour, cue) in enumerate(rows):
            y = 165 + i*104
            show = c.reveal(cue)
            a.box(92, y, 210, 72, fill=colour, edge=INK, radius=14, opacity=show)
            text(a, key, 197, y+36, 24, INK, show, align='center')
            text(a, rule, 345, y+37, 31, colour, show)
        text(a, 'Does the answer fit', 1010, 288, 33, PAPER, c.reveal('Always check'), align='center')
        text(a, 'the distribution?', 1010, 355, 43, GOLD, c.reveal('where the distribution'), align='center')


def poster(draw):
    return draw(8, 1)

"""A progressive evidence gallery for truth-teller and liar deductions."""

BACKGROUND = ('#112b32', '#07171c')
PAPER, AQUA, MINT, CORAL, GOLD, INK, EDGE, SLATE = (
    '#fbf4df', '#83d7dd', '#91ddb7', '#ff9288', '#f4c864',
    '#10242a', '#58747d', '#a8bbc0'
)
HEAD = (
    'Pin truth to the speaker', 'Reverse a known liar',
    'Test both identity cases', 'Keep the consistent branch',
    'Follow a four-guide chain', 'Check every statement',
    'Negate the whole claim', 'Build a reliable truth map'
)
BRIDGE = ('A badge and its whole sentence must agree. Which relationship can you pin down '
          'before testing the remaining cases?')


def check_maths():
    two = []
    for nia in (False, True):
        for omar in (False, True):
            if nia == (nia == omar) and omar == (not nia):
                two.append((nia, omar))
    assert two == [(False, True)]
    four = []
    for pru in (False, True):
        for rafi in (False, True):
            for sela in (False, True):
                for toma in (False, True):
                    ok = (pru == (not rafi) and rafi == (not sela)
                          and sela == toma and toma == (pru == sela))
                    if ok:
                        four.append((pru, rafi, sela, toma))
    assert four == [(True, False, True, True)]
    locations = ('east', 'west', 'north')
    possible = [place for place in locations if not (place in ('east', 'west'))]
    assert possible == ['north']


def text(a, s, x, y, size=32, col=PAPER, alpha=1, align='left'):
    a.label(s, x, y, size, col, alpha, align=align, bold=True)


def person(a, x, y, name, state='?', colour=AQUA, alpha=1):
    a.box(x, y, 150, 178, fill='#17363d', edge=colour, radius=18, opacity=alpha)
    a.circle((x+75, y+52), 30, colour, opacity=alpha)
    a.line([(x+42, y+116), (x+75, y+88), (x+108, y+116)], colour, 7)
    text(a, name, x+75, y+139, 23, PAPER, alpha, align='center')
    badge = {'T': MINT, 'L': CORAL}.get(state, SLATE)
    a.box(x+48, y+151, 54, 25, fill=badge, edge=INK, radius=8, opacity=alpha)
    text(a, state, x+75, y+163, 16, INK, alpha, align='center')


def claim(a, x, y, words, colour=AQUA, alpha=1, width=310):
    a.box(x, y, width, 86, fill='#183740', edge=colour, radius=16, opacity=alpha)
    text(a, words, x+width/2, y+43, 23, PAPER, alpha, align='center')


def chest(a, x, y, label, colour=AQUA, alpha=1):
    a.box(x, y, 190, 132, fill='#1a3b43', edge=colour, radius=14, opacity=alpha)
    a.line([(x+18, y+39), (x+172, y+39)], colour, 5)
    a.circle((x+95, y+70), 8, GOLD, opacity=alpha)
    text(a, label, x+95, y+108, 25, colour, alpha, align='center')


def cross(a, x, y, w, h, alpha=1):
    if alpha > .02:
        a.line([(x, y), (x+w, y+h)], CORAL, 9)
        a.line([(x+w, y), (x, y+h)], CORAL, 9)


def draw(a, n, c):
    a.label(HEAD[n-1], 64, 70, 43, PAPER, bold=True)
    a.line([(64, 125), (1214, 125)], EDGE, 3)

    if n == 1:
        person(a, 95, 190, 'GUIDE A', 'T', MINT, c.reveal('truthful guide'))
        person(a, 95, 405, 'GUIDE B', 'L', CORAL, c.reveal('liar always'))
        claim(a, 340, 210, 'sentence is TRUE', MINT, c.reveal('true statement'), 390)
        claim(a, 340, 425, 'sentence is FALSE', CORAL, c.reveal('false statement'), 390)
        a.line([(250, 278), (340, 253)], MINT, 5)
        a.line([(250, 493), (340, 468)], CORAL, 5)
        a.box(810, 216, 350, 286, fill='#173138', edge=GOLD, radius=22,
              opacity=c.reveal('badge and the whole'))
        text(a, 'BADGE', 985, 270, 24, GOLD, c.reveal('badge and the whole'), align='center')
        text(a, '↕', 985, 345, 46, AQUA, c.reveal('must agree'), align='center')
        text(a, 'WHOLE SENTENCE', 985, 425, 24, GOLD, c.reveal('whole sentence'), align='center')
        text(a, 'CONSISTENT?', 985, 555, 35, MINT, c.reveal('test whether'), align='center')

    elif n == 2:
        person(a, 70, 215, 'KNOWN GUIDE', 'L', CORAL)
        claim(a, 270, 185, '“The seal is in COPPER.”', CORAL, c.reveal('says'), 500)
        chest(a, 300, 385, 'COPPER', GOLD, c.reveal('copper or silver'))
        chest(a, 600, 385, 'SILVER', AQUA, c.reveal('copper or silver'))
        cross(a, 310, 390, 170, 120, c.reveal('Cross out copper'))
        a.circle((695, 447), 22, GOLD, opacity=c.reveal('silver case'))
        a.line([(695, 447), (695, 536)], GOLD, 5)
        text(a, 'SEAL', 695, 565, 28, GOLD, c.reveal('silver case'), align='center')
        text(a, 'liar → claim false', 1010, 300, 34, CORAL, c.reveal('speaker lies'), align='center')
        text(a, 'one case survives', 1010, 420, 34, MINT, c.reveal('must be'), align='center')

    elif n == 3:
        person(a, 75, 190, 'NIA', '?', AQUA)
        person(a, 75, 410, 'OMAR', '?', GOLD)
        claim(a, 280, 190, '“Omar and I are the SAME type.”', AQUA, c.reveal('Nia says'), 540)
        claim(a, 280, 410, '“Nia is a LIAR.”', GOLD, c.reveal('Omar says'), 540)
        a.box(900, 175, 300, 390, fill='#173138', edge=EDGE, radius=20, opacity=1)
        text(a, 'TEST: NIA = T', 1050, 225, 28, MINT, c.reveal('supposing Nia is truthful'), align='center')
        text(a, 'same type', 1050, 315, 25, AQUA, c.reveal('Omar truthful too'), align='center')
        text(a, 'OMAR = T', 1050, 355, 30, MINT, c.reveal('Omar truthful too'), align='center')
        text(a, '“Nia lies” = FALSE', 1050, 440, 26, CORAL, c.reveal('false claim'), align='center')
        cross(a, 925, 485, 250, 58, c.reveal('contradicts itself'))

    elif n == 4:
        a.box(70, 175, 520, 390, fill='#18343b', edge=CORAL, radius=20, opacity=1)
        text(a, 'REJECTED BRANCH', 330, 220, 28, CORAL, align='center')
        person(a, 120, 280, 'NIA', 'T', MINT)
        person(a, 355, 280, 'OMAR', 'T', MINT)
        text(a, 'Omar’s sentence is false', 330, 505, 25, CORAL, align='center')
        cross(a, 95, 250, 470, 290, c.reveal('other branch'))
        a.box(660, 175, 520, 390, fill='#18343b', edge=MINT, radius=20,
              opacity=c.reveal('other branch'))
        text(a, 'CONSISTENT BRANCH', 920, 220, 28, MINT, c.reveal('other branch'), align='center')
        person(a, 710, 280, 'NIA', 'L', CORAL, c.reveal('Nia is a liar'))
        person(a, 945, 280, 'OMAR', 'T', MINT, c.reveal('Omar has the opposite'))
        text(a, 'same-type claim: FALSE', 920, 495, 24, AQUA, c.reveal('statement must be false'), align='center')
        text(a, '“Nia lies”: TRUE', 920, 530, 24, GOLD, c.reveal('claim that Nia lies is now true'), align='center')

    elif n == 5:
        names = ('PRU', 'RAFI', 'SELA', 'TOMA')
        xs = (80, 370, 660, 950)
        for x, name in zip(xs, names):
            person(a, x, 185, name, '?', AQUA)
        labels = ('Rafi lies', 'Sela lies', 'Toma is truthful', 'Pru = Sela')
        for x, label in zip(xs, labels):
            claim(a, x-30, 400, label, GOLD, c.reveal(label.split()[0]), 210)
        a.line([(230, 270), (370, 270)], CORAL, 6)
        text(a, 'OPPOSITE', 300, 245, 19, CORAL, c.reveal('Pru and Rafi must be opposite'), align='center')
        a.line([(520, 270), (660, 270)], CORAL, 6)
        text(a, 'OPPOSITE', 590, 245, 19, CORAL, c.reveal('Rafi and Sela must also be opposite'), align='center')
        a.line([(155, 585), (735, 585)], MINT, 6)
        text(a, 'two opposites → PRU and SELA match', 445, 560, 25, MINT,
             c.reveal('Therefore Pru and Sela have the same type'), align='center')
        text(a, 'TOMA = T', 1050, 590, 30, GOLD, c.reveal("Toma's statement is true"), align='center')

    elif n == 6:
        rows = (
            ('PRU', 'T', 'Rafi lies', 'TRUE', MINT, 'Pru truthful'),
            ('RAFI', 'L', 'Sela lies', 'FALSE', CORAL, 'Rafi a liar'),
            ('SELA', 'T', 'Toma tells truth', 'TRUE', MINT, 'Sela is truthful'),
            ('TOMA', 'T', 'Pru and Sela match', 'TRUE', MINT, 'Truthful Toma')
        )
        for i, (name, badge, words, value, colour, cue) in enumerate(rows):
            y = 160 + i*105
            show = c.reveal(cue)
            a.box(78, y, 1120, 76, fill='#18343b', edge=colour, radius=14, opacity=show)
            text(a, name, 110, y+38, 24, PAPER, show)
            a.box(250, y+18, 54, 38, fill=colour, edge=INK, radius=9, opacity=show)
            text(a, badge, 277, y+37, 20, INK, show, align='center')
            text(a, words, 370, y+38, 25, AQUA, show)
            text(a, value, 1125, y+38, 23, colour, show, align='right')
        text(a, 'T  ·  L  ·  T  ·  T', 640, 620, 38, GOLD, c.reveal('only consistent row'), align='center')

    elif n == 7:
        person(a, 60, 190, 'KNOWN GUIDE', 'L', CORAL)
        claim(a, 270, 175, '“The key is EAST or WEST.”', CORAL, c.reveal('known liar now says'), 600)
        for x, label, colour in ((260, 'EAST', GOLD), (545, 'WEST', AQUA), (830, 'NORTH', MINT)):
            chest(a, x, 365, label, colour, c.reveal('east, west and north'))
        cross(a, 270, 375, 170, 110, c.reveal('Cross out east and west'))
        cross(a, 555, 375, 170, 110, c.reveal('Cross out east and west'))
        text(a, 'KEY', 925, 425, 31, GOLD, c.reveal('leaving north'), align='center')
        text(a, 'OR is false → both alternatives are false', 640, 565, 34, MINT,
             c.reveal('both named alternatives must be false'), align='center')
        text(a, 'False AND: at least one part fails', 640, 615, 24, SLATE,
             c.reveal('false and statement'), align='center')

    else:
        rows = (
            ('1', 'WRITE', 'When is the whole sentence true?', AQUA, 'whole sentence'),
            ('2', 'LINK', 'same type or opposite type?', GOLD, 'same or opposite'),
            ('3', 'TEST', 'stop when a contradiction appears', CORAL, 'contradicts'),
            ('4', 'CHECK', 'every speaker and every clue', MINT, 'every speaker'),
            ('5', 'NEGATE', 'apply the correct AND / OR rule', SLATE, 'compound claims')
        )
        for i, (num, key, rule, colour, cue) in enumerate(rows):
            y = 148 + i*92
            show = c.reveal(cue)
            a.circle((112, y+34), 27, colour, opacity=show)
            text(a, num, 112, y+34, 20, INK, show, align='center')
            text(a, key, 172, y+34, 24, colour, show)
            text(a, rule, 390, y+34, 27, PAPER, show)
        text(a, 'one map · no contradictions', 1015, 335, 34, GOLD,
             c.reveal('Keep a case only'), align='center')


def poster(draw):
    return draw(8, 1)

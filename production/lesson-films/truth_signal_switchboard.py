"""An animated truth-signal switchboard for speakers, claims and hidden choices."""

from itertools import product

BACKGROUND = ('#102438', '#07121f')
PAPER, GREEN, CORAL, CYAN, GOLD, INK, EDGE, BLUE = (
    '#f7f0dc', '#83dfad', '#ff927f', '#79d7ee', '#f2c866',
    '#0c1b28', '#537188', '#3f86bc'
)
HEAD = (
    'A truthful claim joins matching signals', 'A lying claim crosses the signals',
    'Anchor a short signal chain', 'Check every complete statement',
    'Separate a speaker from a hidden key', 'Handle and without overcorrecting',
    'Solve a four-person signal circuit', 'Transfer the method to a parcel puzzle'
)
BRIDGE = ('The switchboard turns each complete claim into a same-type or opposite-type link. '
          'Which signal can you anchor, and does every full statement survive the final audit?')


def check_maths():
    easy = []
    for pia, quin, rafi in product((False, True), repeat=3):
        if rafi and pia == quin and quin == (not rafi):
            easy.append((pia, quin, rafi))
    assert easy == [(False, False, True)]

    key_cases = []
    for sela, tao, key_a in product((False, True), repeat=3):
        sela_claim = tao and not key_a
        tao_claim = key_a
        if sela == sela_claim and tao == tao_claim and sela + tao == 1:
            key_cases.append((sela, tao, key_a))
    assert key_cases == [(False, True, True)]

    circuit = []
    for noor, oli, pia, remy in product((False, True), repeat=4):
        if (noor == oli and oli == (not pia) and
                pia == (remy == noor) and remy == pia):
            circuit.append((noor, oli, pia, remy))
    assert circuit == [(True, True, False, False)]

    parcel = []
    for lio, mina, niko, east in product((False, True), repeat=4):
        if (lio == ((not mina) and east) and mina == niko and
                niko == (not east) and lio + mina + niko == 2):
            parcel.append((lio, mina, niko, east))
    assert parcel == [(False, True, True, False)]


def text(a, value, x, y, size=31, colour=PAPER, alpha=1, align='left'):
    a.label(str(value), x, y, size, colour, alpha, align=align, bold=True)


def lamp(a, x, y, name, state=None, alpha=1, small=False):
    radius = 31 if small else 43
    colour = EDGE if state is None else (GREEN if state else CORAL)
    a.dot(x, y, radius, colour, alpha)
    a.dot(x, y, radius - 10, INK, alpha)
    a.dot(x, y, radius - 17, colour, alpha)
    text(a, name, x, y + radius + 31, 24 if small else 27, PAPER, alpha, align='center')
    if state is not None:
        text(a, 'TRUTH' if state else 'LIAR', x, y + radius + 62,
             18, colour, alpha, align='center')


def link(a, start, end, same=True, alpha=1):
    colour = GREEN if same else CORAL
    if same:
        a.line([start, end], colour, 8, alpha)
    else:
        a.dashed(start, end, colour, 7, 15, 10, alpha)
        mid = ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)
        text(a, '×', mid[0], mid[1] - 5, 35, colour, alpha, align='center')


def speech(a, x, y, width, quote, colour=CYAN, alpha=1):
    a.box(x, y, width, 88, fill='#183247', edge=colour, radius=18, opacity=alpha)
    a.polygon([(x + 36, y + 88), (x + 61, y + 88), (x + 47, y + 112)],
              '#183247', colour, 2)
    text(a, quote, x + width / 2, y + 45, 25, PAPER, alpha, align='center')


def status_card(a, x, y, title, body, colour, alpha=1, width=280):
    a.box(x, y, width, 102, fill='#173044', edge=colour, radius=15, opacity=alpha)
    text(a, title, x + width / 2, y + 28, 19, colour, alpha, align='center')
    text(a, body, x + width / 2, y + 70, 28, PAPER, alpha, align='center')


def draw(a, n, c):
    a.label(HEAD[n - 1], 64, 70, 42, PAPER, bold=True)
    a.line([(64, 125), (1214, 125)], EDGE, 3)

    if n == 1:
        show = c.reveal('green means truthful')
        lamp(a, 210, 295, 'PIA', None, show)
        lamp(a, 550, 295, 'QUIN', None, show)
        speech(a, 110, 470, 300, '“Quin is truthful.”', CYAN, c.reveal('Pia says'))
        link(a, (255, 295), (505, 295), True, c.reveal('signals match'))
        status_card(a, 745, 168, 'IF PIA IS TRUTHFUL', 'Pia = Quin = truth', GREEN,
                    c.reveal('If Pia is truthful'), 390)
        status_card(a, 745, 306, 'IF PIA IS LYING', 'Pia = Quin = liar', CORAL,
                    c.reveal('If Pia is lying'), 390)
        text(a, 'SAME-TYPE LINK', 940, 512, 39, GREEN,
             c.reveal('same-type link'), align='center')

    elif n == 2:
        show = c.reveal('Quin says')
        lamp(a, 205, 300, 'QUIN', None, show)
        lamp(a, 560, 300, 'RAFI', None, show)
        speech(a, 105, 470, 300, '“Rafi is lying.”', CORAL, show)
        link(a, (250, 300), (515, 300), False, c.reveal('opposite'))
        status_card(a, 748, 168, 'IF QUIN IS TRUTHFUL', 'Rafi = liar', GREEN,
                    c.reveal('If Quin is truthful'), 390)
        status_card(a, 748, 306, 'IF QUIN IS LYING', 'Rafi = truthful', CORAL,
                    c.reveal('If Quin is lying'), 390)
        text(a, 'OPPOSITE-TYPE LINK', 943, 512, 37, CORAL,
             c.reveal('opposite-type link'), align='center')

    elif n == 3:
        show = c.reveal('Link the two claims')
        lamp(a, 175, 304, 'PIA', None, show)
        lamp(a, 455, 304, 'QUIN', None, show)
        lamp(a, 735, 304, 'RAFI', True, c.reveal('Rafi is truthful'))
        link(a, (218, 304), (412, 304), True, c.reveal('same type'))
        link(a, (498, 304), (692, 304), False, c.reveal('opposite types'))
        lamp(a, 455, 304, 'QUIN', False, c.reveal('Quin is a liar'))
        lamp(a, 175, 304, 'PIA', False, c.reveal('Pia is a liar'))
        a.arrow((822, 304), (1110, 304), GOLD, c.reveal('Work backwards'), 5)
        text(a, 'ANCHOR', 966, 260, 22, GOLD, c.reveal('final lamp'), align='center')
        text(a, 'R = T  →  Q = L  →  P = L', 640, 526, 35, PAPER,
             c.reveal('entire chain'), align='center')

    elif n == 4:
        rows = (
            ('PIA', False, '“Quin is truthful”', 'FALSE ✓', 'Liar Pia'),
            ('QUIN', False, '“Rafi is lying”', 'FALSE ✓', 'Liar Quin'),
            ('RAFI', True, 'known truthful', 'TRUE ✓', 'known truthful'),
        )
        for i, (name, state, claim, result, cue) in enumerate(rows):
            y = 168 + i * 125
            alpha = c.reveal(cue)
            a.box(85, y, 1090, 92, fill='#173044', edge=GREEN if state else CORAL,
                  radius=16, opacity=alpha)
            lamp(a, 150, y + 43, name, state, alpha, True)
            text(a, claim, 265, y + 45, 27, PAPER, alpha)
            text(a, result, 1095, y + 45, 27, GREEN, alpha, align='right')
        text(a, 'ALL THREE CHECK', 630, 573, 39, GREEN,
             c.reveal('Every speaker now behaves consistently'), align='center')

    elif n == 5:
        show = c.reveal('Exactly one of Sela and Tao')
        lamp(a, 170, 275, 'SELA', None, show)
        lamp(a, 455, 275, 'TAO', None, show)
        speech(a, 76, 430, 320, '“Tao truthful AND key B”', CYAN, c.reveal('Sela says'))
        speech(a, 407, 430, 260, '“Key in A”', CYAN, c.reveal('Tao says'))
        for i, label in enumerate(('A', 'B')):
            x = 790 + i * 230
            a.box(x, 190, 160, 160, fill='#20394a', edge=GOLD, radius=12, opacity=show)
            text(a, label, x + 80, 270, 60, GOLD, show, align='center')
        a.dot(870, 270, 18, GOLD, c.reveal('Test box A first'))
        lamp(a, 455, 275, 'TAO', True, c.reveal('making Tao truthful'))
        lamp(a, 170, 275, 'SELA', False, c.reveal('Sela is the liar'))
        text(a, 'EXACTLY ONE GREEN', 950, 477, 31, GREEN,
             c.reveal('Exactly one signal is green'), align='center')
        text(a, 'KEY = A', 950, 538, 42, GOLD, c.reveal('key is in A'), align='center')

    elif n == 6:
        show = c.reveal('A statement joined by and')
        status_card(a, 85, 168, 'PART 1', 'Tao is truthful', GREEN, show, 305)
        status_card(a, 445, 168, 'PART 2', 'Key is in B', CORAL, show, 305)
        a.box(805, 168, 365, 102, fill='#173044', edge=CORAL, radius=15, opacity=show)
        text(a, 'TRUE  AND  FALSE', 988, 204, 24, PAPER, show, align='center')
        text(a, '= FALSE', 988, 244, 30, CORAL, show, align='center')
        text(a, 'A liar needs ≥ 1 false part', 390, 372, 34, GOLD,
             c.reveal('at least one false part'), align='center')
        status_card(a, 730, 335, 'TRY KEY B', 'Tao false · Sela false', CORAL,
                    c.reveal('If the key were in B'), 405)
        text(a, '0 truthful  ✗', 932, 492, 33, CORAL,
             c.reveal('no truthful speaker'), align='center')
        text(a, 'BOX A IS UNIQUE', 390, 532, 39, GREEN,
             c.reveal('only consistent case'), align='center')

    elif n == 7:
        show = c.reveal('harder circuit')
        positions = {'NOOR': (200, 250), 'OLI': (500, 250),
                     'PIA': (500, 465), 'REMY': (200, 465)}
        link(a, positions['NOOR'], positions['OLI'], True, c.reveal('Noor says'))
        link(a, positions['OLI'], positions['PIA'], False, c.reveal('Oli says'))
        link(a, positions['PIA'], positions['REMY'], True, c.reveal('Remy says'))
        for name, pos in positions.items():
            state = name in ('NOOR', 'OLI')
            lamp(a, *pos, name, state if c.reveal('Try Noor and Oli as truthful') else None, show, True)
        speech(a, 700, 165, 430, 'Pia: “Remy and Noor match.”', CYAN, c.reveal('Pia says'))
        status_card(a, 700, 305, 'PIA TESTS', 'Remy ≠ Noor', CORAL,
                    c.reveal('same-type claim'), 430)
        text(a, 'FALSE CLAIM ✓', 915, 448, 36, GREEN,
             c.reveal('claim about Remy and Noor is false'), align='center')
        text(a, 'T   T   L   L', 915, 526, 34, PAPER,
             c.reveal('Pia and Remy are liars'), align='center')

    else:
        show = c.reveal('final parcel')
        names = [('LIO', False, 160), ('MINA', True, 390), ('NIKO', True, 620)]
        for name, state, x in names:
            lamp(a, x, 270, name, state if c.reveal('parcel is west') else None, show, True)
        speech(a, 62, 420, 270, '“Mina lies AND east”', CYAN, c.reveal('Lio says'))
        speech(a, 342, 420, 240, '“Niko truthful”', CYAN, c.reveal('Mina says'))
        speech(a, 592, 420, 240, '“Not east”', CYAN, c.reveal('Niko says'))
        a.box(900, 185, 250, 170, fill='#173044', edge=GOLD, radius=18, opacity=show)
        text(a, 'PARCEL', 1025, 222, 21, GOLD, show, align='center')
        text(a, 'WEST', 1025, 291, 48, GOLD, c.reveal('parcel is west'), align='center')
        text(a, '2 TRUTHFUL ✓', 1025, 426, 34, GREEN,
             c.reveal('exactly two truthful'), align='center')
        text(a, 'LINK → TEST → COUNT → AUDIT', 650, 570, 31, PAPER,
             c.reveal('Build links'), align='center')


def poster(draw):
    return draw(8, 1)

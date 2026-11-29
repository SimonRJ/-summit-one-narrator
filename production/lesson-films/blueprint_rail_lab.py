"""A moving blueprint laboratory for lines, crossings, rectangles and linked dimensions."""

BACKGROUND = ('#173047', '#081522')
PAPER, CYAN, MINT, CORAL, GOLD, INK, EDGE, BLUE = (
    '#fbf4df', '#80d9ef', '#9be0bd', '#ff9b8c', '#f4ca69',
    '#102232', '#5f7c91', '#4e91c7'
)
HEAD = (
    'Lines, crossings and cells', 'Choose four boundary rails',
    'Apply the width restriction', 'Add one new rail',
    'Count squares by size', 'Fix the perimeter',
    'Combine area with a fixed edge', 'Audit the four boundaries'
)
BRIDGE = ('The blueprint rail lab pairs boundaries before it multiplies. Which rails are fixed, '
          'which remain free, and does the restriction link width to height?')


def check_maths():
    assert 6 * 4 == 24 and (6 - 1) * (4 - 1) == 15
    assert (4 * 3 // 2) * (3 * 2 // 2) == 18
    assert 5 * 4 // 2 - 4 == 6
    assert 5 * (4 * 3 // 2) == 30
    square_counts = [(5 - side + 1) * (4 - side + 1) for side in range(1, 5)]
    assert square_counts == [20, 12, 6, 2] and sum(square_counts) == 40
    perimeter_counts = [(6 - w + 1) * (5 - h + 1) for w, h in ((1, 5), (2, 4), (3, 3), (4, 2), (5, 1))]
    assert perimeter_counts == [6, 10, 12, 12, 10] and sum(perimeter_counts) == 50
    assert (7 - 2 + 1) + (7 - 4 + 1) == 10


def text(a, value, x, y, size=32, colour=PAPER, alpha=1, align='left'):
    a.label(str(value), x, y, size, colour, alpha, align=align, bold=True)


def card(a, x, y, width, height, title, value, colour=CYAN, alpha=1):
    a.box(x, y, width, height, fill='#1c3548', edge=colour, radius=16, opacity=alpha)
    text(a, title, x + width / 2, y + 27, 21, colour, alpha, align='center')
    text(a, value, x + width / 2, y + height - 37, 39, PAPER, alpha, align='center')


def grid(a, x, y, cols, rows, cell, alpha=1, line_colour=EDGE, dots=False):
    for col in range(cols + 1):
        a.line([(x + col * cell, y), (x + col * cell, y + rows * cell)], line_colour, 3, alpha)
    for row in range(rows + 1):
        a.line([(x, y + row * cell), (x + cols * cell, y + row * cell)], line_colour, 3, alpha)
    if dots:
        for col in range(cols + 1):
            for row in range(rows + 1):
                a.dot(x + col * cell, y + row * cell, 4.5, CYAN, alpha)


def frame(a, x, y, cell, left, top, right, bottom, colour=GOLD, alpha=1, width=7):
    a.line([
        (x + left * cell, y + top * cell),
        (x + right * cell, y + top * cell),
        (x + right * cell, y + bottom * cell),
        (x + left * cell, y + bottom * cell),
        (x + left * cell, y + top * cell),
    ], colour, width, alpha)


def table_row(a, y, first, second, third, alpha=1, accent=CYAN):
    a.box(692, y, 462, 55, fill='#1b3345', edge=EDGE, radius=10, opacity=alpha)
    text(a, first, 748, y + 28, 25, accent, alpha, align='center')
    text(a, second, 900, y + 28, 25, PAPER, alpha, align='center')
    text(a, third, 1084, y + 28, 28, GOLD, alpha, align='center')


def draw(a, n, c):
    a.label(HEAD[n - 1], 64, 70, 43, PAPER, bold=True)
    a.line([(64, 125), (1214, 125)], EDGE, 3)

    if n == 1:
        show = c.reveal('six vertical rails')
        grid(a, 92, 178, 5, 3, 78, show, BLUE, c.reveal('Rails cross at points') > .02)
        text(a, '6 vertical rails', 287, 470, 26, CYAN, show, align='center')
        text(a, '4 horizontal rails', 287, 514, 26, MINT, show, align='center')
        card(a, 632, 174, 224, 150, 'CROSSINGS', '6 × 4 = 24', CYAN, c.reveal('twenty-four crossings'))
        card(a, 892, 174, 258, 150, 'CELLS', '5 × 3 = 15', MINT, c.reveal('five columns and three rows'))
        text(a, 'lines create points', 744, 405, 31, CYAN, c.reveal('Count lines and spaces separately'))
        text(a, 'spaces create cells', 744, 474, 31, MINT, c.reveal('Count lines and spaces separately'))
        a.line([(606, 439), (1163, 439)], EDGE, 2, c.reveal('Count lines and spaces separately'))

    elif n == 2:
        show = c.reveal('Every grid rectangle')
        grid(a, 91, 188, 3, 2, 128, show, EDGE)
        frame(a, 91, 188, 128, 1, 0, 3, 2, GOLD, c.reveal('two vertical boundary rails'))
        for col in (1, 3):
            a.dot(91 + col * 128, 188, 9, CYAN, c.reveal('two vertical boundary rails'))
        for row in (0, 2):
            a.dot(91, 188 + row * 128, 9, MINT, c.reveal('two horizontal boundary rails'))
        card(a, 570, 174, 248, 142, 'VERTICAL PAIRS', 'C(4,2) = 6', CYAN, c.reveal('six vertical pairs'))
        card(a, 862, 174, 248, 142, 'HORIZONTAL PAIRS', 'C(3,2) = 3', MINT, c.reveal('three horizontal pairs'))
        text(a, '6 × 3 = 18 rectangles', 840, 451, 51, GOLD, c.reveal('eighteen rectangles'), align='center')
        text(a, 'left · right · top · bottom', 840, 536, 27, PAPER, c.reveal('Every grid rectangle'), align='center')

    elif n == 3:
        show = c.reveal('full height')
        grid(a, 82, 176, 4, 3, 82, show, EDGE)
        frame(a, 82, 176, 82, 0, 0, 2, 3, CYAN, c.reveal('at least two columns wide'))
        frame(a, 82, 176, 82, 1, 0, 4, 3, GOLD, c.reveal('at least two columns wide'))
        text(a, 'top fixed', 246, 151, 22, MINT, c.reveal('top and bottom rails are fixed'), align='center')
        text(a, 'bottom fixed', 246, 450, 22, MINT, c.reveal('top and bottom rails are fixed'), align='center')
        card(a, 544, 169, 244, 142, 'ALL VERTICAL PAIRS', 'C(5,2) = 10', CYAN, c.reveal('ten pairs'))
        card(a, 839, 169, 244, 142, 'WIDTH ONE', '4 forbidden', CORAL, c.reveal('four adjacent pairs'))
        text(a, '10 − 4 = 6 panels', 815, 423, 52, GOLD, c.reveal('six panels'), align='center')
        text(a, 'fixed top × fixed bottom = 1', 815, 518, 29, MINT, c.reveal('one choice'), align='center')

    elif n == 4:
        base = c.reveal('four-column by three-row blueprint')
        grid(a, 72, 178, 4, 3, 74, base, EDGE)
        added = c.reveal('one new vertical rail')
        a.line([(72 + 5 * 74, 178), (72 + 5 * 74, 400)], CORAL, 8, added)
        text(a, 'NEW', 442, 146, 24, CORAL, added, align='center')
        frame(a, 72, 178, 74, 1, 1, 5, 3, GOLD, c.reveal('must use that rail'))
        for col in range(5):
            a.arrow((72 + col * 74, 451), (72 + 5 * 74, 451), CYAN, c.reveal('five older vertical rails'), 2)
        card(a, 557, 176, 250, 145, 'LEFT BOUNDARY', '5 choices', CYAN, c.reveal('five older vertical rails'))
        card(a, 854, 176, 250, 145, 'TOP AND BOTTOM', 'C(4,2) = 6', MINT, c.reveal('six top-and-bottom pairs'))
        text(a, '5 × 6 = 30 new rectangles', 830, 457, 49, GOLD, c.reveal('thirty new rectangles'), align='center')

    elif n == 5:
        show = c.reveal('five-column by four-row board')
        grid(a, 66, 169, 5, 4, 61, show, EDGE)
        frame(a, 66, 169, 61, 0, 0, 1, 1, CYAN, c.reveal('unit squares'))
        frame(a, 66, 169, 61, 1, 1, 3, 3, MINT, c.reveal('Side two'))
        frame(a, 66, 169, 61, 2, 0, 5, 3, CORAL, c.reveal('side three'))
        frame(a, 66, 169, 61, 0, 0, 4, 4, GOLD, c.reveal('side four'))
        table_row(a, 157, 'SIDE', 'POSITIONS', 'COUNT', show, CYAN)
        for index, (side, places, count, cue) in enumerate((
            ('1', '5 × 4', '20', 'twenty'),
            ('2', '4 × 3', '12', 'twelve'),
            ('3', '3 × 2', '6', 'six'),
            ('4', '2 × 1', '2', 'two'),
        )):
            table_row(a, 220 + index * 63, side, places, count, c.reveal(cue), (CYAN, MINT, CORAL, GOLD)[index])
        text(a, '20 + 12 + 6 + 2 = 40', 900, 544, 43, GOLD, c.reveal('forty squares'), align='center')

    elif n == 6:
        show = c.reveal('six-column by five-row board')
        grid(a, 54, 177, 6, 5, 48, show, EDGE)
        frame(a, 54, 177, 48, 0, 0, 1, 5, CYAN, c.reveal('w plus h is six'))
        frame(a, 54, 177, 48, 1, 1, 4, 4, GOLD, c.reveal('five ordered side pairs'))
        table_row(a, 151, 'w × h', 'POSITIONS', 'COUNT', show, CYAN)
        rows = (
            ('1 × 5', '6 × 1', '6'),
            ('2 × 4', '5 × 2', '10'),
            ('3 × 3', '4 × 3', '12'),
            ('4 × 2', '3 × 4', '12'),
            ('5 × 1', '2 × 5', '10'),
        )
        for index, row in enumerate(rows):
            table_row(a, 212 + index * 58, *row, c.reveal('five ordered side pairs'), (CYAN, MINT, GOLD, CORAL, CYAN)[index])
        text(a, 'TOTAL 50', 900, 552, 43, GOLD, c.reveal('total is fifty'), align='center')

    elif n == 7:
        show = c.reveal('seven-column by four-row board')
        grid(a, 60, 173, 7, 4, 50, show, EDGE)
        a.line([(60, 173), (410, 173)], GOLD, 9, c.reveal('top edge must lie on the top'))
        frame(a, 60, 173, 50, 0, 0, 2, 4, CYAN, c.reveal('width two with height four'))
        frame(a, 60, 173, 50, 3, 0, 7, 2, CORAL, c.reveal('width four with height two'))
        card(a, 511, 168, 260, 150, '2 BY 4 FRAME', '6 positions', CYAN, c.reveal('six horizontal positions'))
        card(a, 824, 168, 260, 150, '4 BY 2 FRAME', '4 positions', CORAL, c.reveal('second has four'))
        text(a, 'vertical shifts = 1', 797, 408, 31, MINT, c.reveal('fixed top'))
        text(a, '6 + 4 = 10 frames', 797, 507, 50, GOLD, c.reveal('ten frames qualify'), align='center')

    else:
        rows = (
            ('BOUNDARIES', 'left · right · top · bottom', CYAN, 'name its left'),
            ('FIXED', 'one choice', MINT, 'fixed rails one choice'),
            ('LINKED SIZE', 'list allowed pairs', CORAL, 'list the allowed size pairs'),
            ('CASES', 'multiply, then add', GOLD, 'multiply within each case'),
        )
        for index, (key, rule, colour, cue) in enumerate(rows):
            y = 159 + index * 103
            alpha = c.reveal(cue)
            a.box(91, y, 230, 70, fill=colour, edge=INK, radius=14, opacity=alpha)
            text(a, key, 206, y + 35, 24, INK, alpha, align='center')
            text(a, rule, 370, y + 36, 31, colour, alpha)
        frame(a, 903, 212, 74, 0, 0, 3, 3, GOLD, c.reveal('new rail'), 8)
        a.line([(1125, 212), (1125, 434)], CORAL, 9, c.reveal('new rail'))
        text(a, 'audit first', 1014, 505, 31, PAPER, c.reveal('Then multiply'))
        text(a, 'count second', 1014, 558, 39, GOLD, c.reveal('Then multiply'))


def poster(draw):
    return draw(8, 1)

"""An animated control-room ledger for totals, counts, targets and overlapping means."""

BACKGROUND = ('#16283a', '#09131e')
PAPER, SKY, MINT, CORAL, GOLD, INK, EDGE, BLUE = (
    '#fbf3df', '#8fd5ef', '#94ddc2', '#ff9c8d', '#f5c967',
    '#10202d', '#607b91', '#508fc9'
)
HEAD = (
    'Keep total and count together', 'Repair the missing reading',
    'Remove an outlier safely', 'Plan a target mean',
    'The pair needs a total', 'Two rosters overlap',
    'Recover the shared average', 'Write the ledger first'
)
BRIDGE = ('The control-room ledger always keeps a count beside its total. Which total must be '
          'rebuilt, and does any reading enter more than one group?')


def check_maths():
    visible = [19, 22, 25, 27]
    assert 5 * 24 - sum(visible) == 27
    assert (7 * 18 - 30) // 6 == 16
    assert 10 * 17 - 8 * 15 == 50
    assert (23 + 27) / 2 == 25 and (8 * 15 + 50) / 10 == 17
    blue_total, gold_total, union_total = 6 * 14, 5 * 18, 9 * 16
    overlap_count = 6 + 5 - 9
    overlap_total = blue_total + gold_total - union_total
    assert (blue_total, gold_total, union_total) == (84, 90, 144)
    assert overlap_count == 2 and overlap_total == 30 and overlap_total / overlap_count == 15


def text(a, s, x, y, size=32, col=PAPER, alpha=1, align='left'):
    a.label(s, x, y, size, col, alpha, align=align, bold=True)


def card(a, x, y, value, colour=SKY, alpha=1, width=118):
    a.box(x, y, width, 86, fill='#20384a', edge=colour, radius=14, opacity=alpha)
    text(a, value, x + width/2, y + 43, 35, colour, alpha, align='center')


def ledger(a, x, y, count, total, colour=MINT, alpha=1):
    a.box(x, y, 310, 170, fill='#1d3344', edge=EDGE, radius=18, opacity=alpha)
    text(a, 'COUNT', x+78, y+37, 22, SKY, alpha, align='center')
    text(a, 'TOTAL', x+230, y+37, 22, GOLD, alpha, align='center')
    a.line([(x+155, y+18), (x+155, y+151)], EDGE, 2)
    a.line([(x+20, y+63), (x+290, y+63)], EDGE, 2)
    text(a, count, x+78, y+111, 47, colour, alpha, align='center')
    text(a, total, x+230, y+111, 47, colour, alpha, align='center')


def circle(a, cx, cy, radius, fill, outline, alpha=1):
    box = [a.px(cx-radius), a.px(cy-radius), a.px(cx+radius), a.px(cy+radius)]
    a.draw.ellipse(box, fill=fill, outline=outline, width=a.px(4))


def token_row(a, x, y, values, colour=SKY, alpha=1, gap=78):
    for i, value in enumerate(values):
        card(a, x+i*gap, y, value, colour, alpha, width=66)


def draw(a, n, c):
    a.label(HEAD[n-1], 64, 70, 43, PAPER, bold=True)
    a.line([(64, 125), (1214, 125)], EDGE, 3)

    if n == 1:
        shown = c.reveal('receives several sensor readings')
        token_row(a, 106, 205, ['12', '18', '21', '17'], SKY, shown, 108)
        ledger(a, 752, 188, '4', '68', MINT, c.reveal('total and count'))
        a.arrow((540, 249), (711, 249), GOLD, c.reveal('displays their mean'), 4)
        text(a, '68 ÷ 4 = 17', 280, 421, 51, GOLD, c.reveal('divided by'))
        text(a, 'change the total?', 744, 422, 29, SKY, c.reveal('either one changes'))
        text(a, 'change the count?', 744, 482, 29, CORAL, c.reveal('either one changes'))
        text(a, 'rebuild the mean', 744, 554, 34, MINT, c.reveal('rebuild the mean'))

    elif n == 2:
        token_row(a, 78, 194, ['19', '22', '25', '27', '?'], SKY, c.reveal('Five pressure readings'), 116)
        ledger(a, 811, 175, '5', '120', GOLD, c.reveal('one hundred and twenty'))
        text(a, '19 + 22 + 25 + 27', 104, 369, 31, PAPER, c.reveal('Four visible readings'))
        text(a, '= 93', 470, 369, 40, SKY, c.reveal('ninety-three'))
        a.arrow((580, 389), (764, 389), EDGE, c.reveal('hidden reading'), 4)
        card(a, 861, 391, '27', MINT, c.reveal('twenty-seven'), width=150)
        text(a, '120 − 93 = 27', 536, 548, 49, GOLD, c.reveal('one hundred and twenty minus'))

    elif n == 3:
        ledger(a, 82, 179, '7', '126', MINT, c.reveal('one hundred and twenty-six'))
        token_row(a, 470, 205, ['15', '17', '18', '14', '16', '16', '30'], SKY, c.reveal('Seven temperature'), 92)
        bad = c.reveal('faulty report of thirty')
        if bad > .02:
            a.line([(1037, 192), (1100, 302)], CORAL, 8)
            a.line([(1100, 192), (1037, 302)], CORAL, 8)
        text(a, '126 − 30 = 96', 218, 415, 45, GOLD, c.reveal('subtract thirty'))
        text(a, '7 − 1 = 6', 770, 415, 45, CORAL, c.reveal('one from the count'))
        text(a, '96 ÷ 6 = 16', 506, 542, 55, MINT, c.reveal('corrected mean of sixteen'))

    elif n == 4:
        ledger(a, 95, 175, '8', '120', SKY, c.reveal('existing total'))
        ledger(a, 872, 175, '10', '170', GOLD, c.reveal('target total'))
        a.arrow((435, 259), (832, 259), EDGE, c.reveal('Two new tests'), 5)
        card(a, 535, 191, '+?', CORAL, c.reveal('Two new tests'), width=116)
        card(a, 671, 191, '+?', CORAL, c.reveal('Two new tests'), width=116)
        text(a, '8 × 15', 250, 391, 35, SKY, c.reveal('eight times fifteen'), align='center')
        text(a, '10 × 17', 1027, 391, 35, GOLD, c.reveal('ten times seventeen'), align='center')
        text(a, '170 − 120 = 50', 640, 526, 54, MINT, c.reveal('fifty minutes'), align='center')

    elif n == 5:
        text(a, 'The new pair needs TOTAL 50', 640, 183, 36, GOLD, c.reveal('total is fifty'), align='center')
        card(a, 256, 263, '25', MINT, c.reveal('average of twenty-five'), width=150)
        card(a, 442, 263, '25', MINT, c.reveal('average of twenty-five'), width=150)
        text(a, 'or', 640, 306, 32, PAPER, c.reveal('They do not both'))
        card(a, 688, 263, '23', SKY, c.reveal('twenty-three'), width=150)
        card(a, 874, 263, '27', SKY, c.reveal('twenty-seven'), width=150)
        text(a, '120 + 50 = 170', 332, 466, 39, PAPER, c.reveal('one hundred and twenty plus'))
        text(a, '170 ÷ 10 = 17', 785, 466, 45, GOLD, c.reveal('divided by ten'))
        a.line([(630, 531), (650, 531)], EDGE, 4)
        text(a, 'whole-system check', 640, 570, 29, MINT, c.reveal('Check the whole system'), align='center')

    elif n == 6:
        appear = c.reveal('two maintenance rosters overlap')
        if appear > .02:
            circle(a, 495, 361, 205, '#214c70', BLUE, appear)
            circle(a, 785, 361, 205, '#665221', GOLD, appear)
        text(a, 'BLUE', 385, 205, 28, SKY, appear, align='center')
        text(a, 'GOLD', 895, 205, 28, GOLD, appear, align='center')
        text(a, '6 × 14 = 84', 356, 359, 36, SKY, c.reveal('eighty-four'), align='center')
        text(a, '5 × 18 = 90', 926, 359, 36, GOLD, c.reveal('ninety'), align='center')
        text(a, '9 × 16 = 144', 640, 467, 39, MINT, c.reveal('one hundred and forty-four'), align='center')
        text(a, '6 + 5 − 9 = 2 shared', 640, 564, 38, PAPER, c.reveal('share two inspections'), align='center')

    elif n == 7:
        text(a, 'Blue total', 220, 196, 27, SKY)
        text(a, '84', 220, 255, 54, SKY)
        text(a, '+', 366, 252, 45, PAPER, c.reveal('Adding the roster totals'))
        text(a, 'Gold total', 510, 196, 27, GOLD)
        text(a, '90', 510, 255, 54, GOLD)
        text(a, '−', 650, 252, 45, PAPER, c.reveal('Subtract the union'))
        text(a, 'Union total', 805, 196, 27, MINT)
        text(a, '144', 805, 255, 54, MINT)
        text(a, '=', 970, 252, 45, PAPER, c.reveal('leaves thirty'))
        text(a, '30', 1095, 255, 54, CORAL, c.reveal('leaves thirty'))
        a.arrow((640, 327), (640, 414), EDGE, c.reveal('two shared inspections'), 4)
        card(a, 459, 427, '11', SKY, c.reveal('two shared inspections'), width=140)
        card(a, 681, 427, '19', GOLD, c.reveal('two shared inspections'), width=140)
        text(a, '30 ÷ 2 = 15', 640, 568, 52, GOLD, c.reveal('which is fifteen'), align='center')

    else:
        rows = (
            ('COUNT', 'How many values?', SKY, 'two-column ledger'),
            ('TOTAL', 'mean × count', GOLD, 'Convert each mean'),
            ('CHANGE', 'update both columns', CORAL, 'Update the count'),
            ('OVERLAP', 'subtract repeats', MINT, 'overlapping groups')
        )
        for i, (key, rule, colour, cue) in enumerate(rows):
            y = 166 + i*104
            show = c.reveal(cue)
            if show <= .02:
                continue
            a.box(108, y, 202, 72, fill=colour, edge=INK, radius=14, opacity=show)
            text(a, key, 209, y+36, 25, INK, show, align='center')
            text(a, rule, 362, y+37, 31, colour, show)
        text(a, 'divide once', 975, 331, 35, PAPER, c.reveal('divide only once'), align='center')
        text(a, 'at the end', 975, 395, 49, GOLD, c.reveal('at the end'), align='center')
        a.arrow((760, 365), (864, 365), EDGE, c.reveal('divide only once'), 5)


def poster(draw):
    return draw(8, 1)

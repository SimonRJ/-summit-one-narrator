"""Word-timed illustrations for The mosaic maker's six dominoes (S159).

Render with render_recorded.py and the S159-recording.zip from the release
mosaic-panels-20261125-6c8f88d1d66d. Coordinates are zero-based (row, column).
"""

import math

from stage import between

BACKGROUND = ("#202c2d", "#364543")
CREAM, INK, WOOD = "#f7e9c6", "#162b2a", "#aa805a"
DARK, LIGHT, CHIP = "#407572", "#e3cda6", "#192524"
GOLD = "#ffcd70"
COLOURS = ["#e4aa68", "#9bdbb7", "#daa0b0", "#b9b1ec", "#ead275", "#8ac5dc", "#d29d79"]
BRIDGE = "Watch the maker chip two corners from a four-by-four panel. How can you prove the largest number of dominoes that fit?"
TITLES = [
    "A narrow offcut", "Can four dominoes turn the corners?", "A placement around the hole",
    "Two corners chip away", "Which colour runs out?", "Build the maximum",
    "Move one chip", "A bound needs a placement",
]
RING = [((0, 0), (0, 1)), ((0, 2), (1, 2)), ((2, 1), (2, 2)), ((1, 0), (2, 0))]
SIX = [((0, 1), (0, 2)), ((1, 0), (2, 0)), ((1, 1), (1, 2)),
       ((2, 1), (2, 2)), ((3, 0), (3, 1)), ((1, 3), (2, 3))]
LEAST_COLOUR = [(0, 0), (3, 3)]
EVEN_COLOURS = [(0, 0), (0, 3)]
SEVEN = [((0, 1), (0, 2))] + [((r, c), (r, c + 1)) for r in (1, 2, 3) for c in (0, 2)]


def uncovered(side, pieces, chips):
    free = {(r, c) for r in range(side) for c in range(side)} - set(chips)
    for p, q in pieces:
        assert {p, q} <= free
        assert abs(p[0] - q[0]) + abs(p[1] - q[1]) == 1
        free -= {p, q}
    return free


def check_maths():
    assert uncovered(3, RING, [(1, 1)]) == set()
    assert uncovered(4, SIX, LEAST_COLOUR) == {(0, 3), (3, 2)}
    assert uncovered(4, SEVEN, EVEN_COLOURS) == set()
    assert sum((r + c) % 2 == 0 for r, c in uncovered(4, [], LEAST_COLOUR)) == 6


def board(a, x, y, size, cols, rows, chips=(), checkered=False):
    a.box(x-8, y-8, cols*size+16, rows*size+16, fill=WOOD, radius=6)
    for r in range(rows):
        for c in range(cols):
            left, top = x+c*size, y+r*size
            colour = DARK if checkered and (r+c) % 2 == 0 else LIGHT
            a.box(left+2, top+2, size-4, size-4, radius=4, fill=CHIP if (r,c) in chips else colour)
            if (r, c) in chips:
                cx, cy = left+size/2, top+size/2
                a.line([(cx-9, cy-9), (cx+9, cy+9)], WOOD, 3)
                a.line([(cx-9, cy+9), (cx+9, cy-9)], WOOD, 3)


def place(a, x, y, size, pairs, progress):
    for i, (p, q) in enumerate(pairs):
        phase = min(1, max(0, progress-i))
        if not phase:
            continue
        row, col = min(p[0],q[0]), min(p[1],q[1])
        xx, yy = x+col*size+5+(1-phase)*18, y+row*size+5-(1-phase)*16
        width, height = (abs(p[1]-q[1])+1)*size-10, (abs(p[0]-q[0])+1)*size-10
        a.box(xx, yy, width, height, radius=9, fill=COLOURS[i], edge=INK, stroke=3, opacity=phase)
        for rr, cc in (p,q):
            a.dot(xx+(cc-col+.5)*size-5, yy+(rr-row+.5)*size-5, size*.065, INK, phase)


def outline(a, x, y, size, cell, amount=1):
    if amount:
        r, c = cell
        a.box(x+c*size+4, y+r*size+4, size-8, size-8, radius=5,
              fill=None, edge=GOLD, stroke=5, opacity=amount)


def turning_tile(a, m):
    # Pivot over a dark cell. The far end moves between its light neighbours.
    theta = math.pi/2*m.reveal("either way", duration=1)
    u, v = (math.cos(theta), math.sin(theta)), (-math.sin(theta), math.cos(theta))
    x, y, size = 766, 435, 53
    board(a, x, y, size, 2, 2, checkered=True)
    px, py = x+size/2, y+size/2
    points = [(px+size*(s*u[0]+t*v[0]), py+size*(s*u[1]+t*v[1]))
              for s,t in [(-.43,-.42),(1.43,-.42),(1.43,.42),(-.43,.42)]]
    a.polygon(points, COLOURS[0], INK, width=2)
    for d in (0, 1):
        a.dot(px+d*size*u[0], py+d*size*u[1], 3.8, INK)
    a.label("1 dark", 910, 462, 27, CREAM, bold=True)
    a.label("1 light", 910, 507, 27, CREAM, bold=True)


def inventory(a, dark, light, alpha=1):
    a.label("Dark squares", 690, 240, 29, CREAM)
    a.label("Light squares", 690, 310, 29, CREAM)
    a.label(str(dark), 960, 240, 45, COLOURS[1], alpha, bold=True)
    a.label(str(light), 960, 310, 45, COLOURS[0], alpha, bold=True)


def draw(a, n, m):
    a.label("MOSAIC WORKSHOP", 78, 51, 22, "#c6b995", bold=True)
    a.label(TITLES[n-1], 75, 102, 46, CREAM, bold=True)
    if n == 1:
        board(a, 200, 240, 135, 5, 1)
        place(a, 200, 240, 135, [((0,0),(0,1)),((0,2),(0,3))],
              2*m.reveal("Two dominoes slide", duration=1.1))
        a.label("5 spaces    2 dominoes    1 uncovered", 550, 460, 34, CREAM,
                m.reveal("one space bare"), align="center")
        return
    if n in (2, 3):
        board(a, 160, 175, 120, 3, 3, [(1,1)])
        if n == 2:
            progress = m.reveal("pointing right", .55) + m.reveal("turn the next", .55)
        else:
            progress = 2 + m.reveal("third domino", .55) + m.reveal("fourth points", .55)
        place(a, 160, 175, 120, RING, progress)
        a.label("3 × 3", 720, 245, 47, CREAM, bold=True)
        a.label("9 − 1 = 8 spaces", 720, 330, 35, CREAM)
        if n == 3:
            a.label("4 dominoes fit", 720, 423, 39, COLOURS[1], m.reveal("All eight"), bold=True)
        return
    if n == 8:
        for i,(chips,pieces) in enumerate([(LEAST_COLOUR,SIX),(EVEN_COLOURS,SEVEN)]):
            x = 202 + 550*i
            board(a, x, 182, 74, 4, 4, chips, True)
            place(a, x, 182, 74, pieces, len(pieces))
            a.label(f"{len(pieces)} fit", x+148, 540, 43, COLOURS[i], align="center", bold=True)
        return

    x, y, size = 170, 172, 98
    if n == 4:
        chips = LEAST_COLOUR[:int(m.t >= m.at("top left"))+int(m.t >= m.at("bottom right"))]
        board(a, x, y, size, 4, 4, chips)
        a.label("16 − 2 = 14 spaces", 685, 275, 38, CREAM, m.reveal("Fourteen spaces"))
        a.label("Can 7 fit?", 685, 375, 43, COLOURS[0], m.reveal("Seven is"), bold=True)
    elif n == 5:
        first_chip = m.at("Both chipped corners")
        chips = LEAST_COLOUR if m.t >= first_chip else []
        board(a, x, y, size, 4, 4, chips, True)
        if m.t < first_chip:
            trace = m.reveal("Trace the diagonal", .95)
            for i in range(4):
                outline(a, x, y, size, (i,i), min(1,max(0,4*trace-i)))
            inventory(a, 8, 8, m.reveal("eight dark"))
        else:
            inventory(a, 6, 8, m.reveal("leaving six"))
        if m.t >= m.at("Turn a domino"):
            turning_tile(a, m)
    elif n == 6:
        board(a, x, y, size, 4, 4, LEAST_COLOUR, True)
        start, finish = m.at("watch six"), m.at("Two light spaces")
        count = 6*between(m.t, start, finish-start-.14)
        place(a, x, y, size, SIX, count)
        inventory(a, 6, 8)
        a.label(f"Placed: {int(count)}", 690, 438, 42, CREAM, bold=True)
        outline(a, x, y, size, (0,3), m.reveal("top right"))
        outline(a, x, y, size, (3,2), m.reveal("bottom row"))
    elif n == 7:
        chips = list(LEAST_COLOUR)
        if m.t >= m.at("back the bottom right"):
            chips.remove((3,3))
        if m.t >= m.at("top right instead"):
            chips.append((0,3))
        board(a, x, y, size, 4, 4, chips, True)
        count = m.reveal("Join the two", .9) + 6*m.reveal("other three rows", 2.3)
        place(a, x, y, size, SEVEN, count)
        inventory(a, 7, 7, m.reveal("opposite colours"))
        a.label("1 + 2 + 2 + 2 = 7", 685, 434, 36, COLOURS[1],
                between(m.t, m.at("other three rows")+2.3, .25), bold=True)


def poster(draw_frame):
    return draw_frame(130, 1.5)

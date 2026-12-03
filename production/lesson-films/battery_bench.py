"""A robot battery test bench turns simultaneous equations into matched physical modules."""

BACKGROUND = ("#171a2b", "#090b16")
BRIDGE = "At the battery bench, duplicate the first module test until one component count matches the second test. Which matched modules disappear, and what does the remaining difference measure?"
HEAD = (
    "Match identical parts before subtracting",
    "The same dock appears in both tests",
    "Cancel the dock; measure only the extra cells",
    "Duplicate a whole test to match solar modules",
    "The unmatched storage cells reveal one value",
    "A harder pair needs two scale factors",
    "Recover both modules and build equal loads",
    "Scale whole tests, cancel, then check",
)
PAPER, CYAN, AMBER, LIME, RED, PANEL, DIM = (
    "#f6f1e7", "#68d5ff", "#ffb84d", "#8ee89a", "#ff6f7d", "#252a44", "#65708d"
)


def check_maths():
    assert (73 - 46) // 3 == 9 and 46 - 2 * 9 == 28
    assert [(s, b) for s in range(41) for b in range(41) if 2 * s + 3 * b == 36 and 4 * s + 2 * b == 40] == [(6, 8)]
    assert [(c, z) for c in range(71) for z in range(71) if 3 * c + 2 * z == 54 and 2 * c + 5 * z == 69] == [(12, 9)]
    assert 3 * 12 == 4 * 9 == 36


def label(a, text, x, y, size=34, colour=PAPER, alpha=1, align="left"):
    a.label(text, x, y, size, colour, alpha, align=align, bold=True)


def cell(a, x, y, colour=AMBER, text="", alpha=1, scale=1):
    w, h = 74 * scale, 94 * scale
    a.box(x, y, w, h, fill=colour, radius=14 * scale, opacity=alpha)
    a.box(x + w * .34, y - 10 * scale, w * .32, 13 * scale, fill=colour, radius=5 * scale, opacity=alpha)
    a.box(x + 9 * scale, y + 11 * scale, w - 18 * scale, h - 22 * scale, fill="#ffffff", radius=10 * scale, opacity=.09 * alpha)
    if text:
        label(a, text, x + w / 2, y + h / 2, 22 * scale, "#171a2b", alpha, "center")


def dock(a, x, y, alpha=1):
    a.box(x, y, 250, 116, fill=CYAN, radius=22, opacity=alpha)
    a.box(x + 22, y + 18, 206, 80, fill="#17283c", radius=15, opacity=alpha)
    label(a, "DOCK", x + 125, y + 58, 25, CYAN, alpha, "center")


def module_row(a, x, y, solar, storage, scale=1, alpha=1):
    gap = 64 * scale
    for i in range(solar):
        a.box(x + i * gap, y, 52 * scale, 52 * scale, fill=CYAN, radius=11 * scale, opacity=alpha)
        label(a, "S", x + i * gap + 26 * scale, y + 26 * scale, 19 * scale, "#142236", alpha, "center")
    offset = x + solar * gap + 18 * scale
    for i in range(storage):
        cell(a, offset + i * gap, y - 15 * scale, AMBER, "B", alpha, .58 * scale)


def readout(a, x, y, text, colour=LIME, alpha=1, width=260):
    a.box(x, y, width, 104, fill=PANEL, radius=20, opacity=alpha)
    label(a, "TEST READOUT", x + width / 2, y + 28, 19, PAPER, alpha, "center")
    label(a, text, x + width / 2, y + 70, 38, colour, alpha, "center")


def draw(a, n, c):
    label(a, HEAD[n - 1], 68, 72, 43)
    a.line([(68, 120), (1210, 120)], DIM, 2)
    if n == 1:
        module_row(a, 105, 212, 2, 3, 1)
        readout(a, 876, 190, "36 units")
        module_row(a, 105, 407, 4, 2, 1)
        readout(a, 876, 385, "40 units")
        p = c.reveal("matched parts")
        a.box(92, 178, 284, 338, fill=CYAN, radius=22, opacity=.08 * p)
        label(a, "match a component", 635, 285, 34, CYAN, p, "center")
        label(a, "subtract in one direction", 635, 408, 31, PAPER, c.reveal("same direction"), "center")
    elif n == 2:
        dock(a, 95, 220)
        cell(a, 387, 232, AMBER, "9")
        cell(a, 475, 232, AMBER, "9")
        readout(a, 855, 222, "46 kg")
        dock(a, 95, 420)
        for i in range(5):
            cell(a, 387 + i * 88, 432, AMBER, "?", 1, .82)
        readout(a, 855, 422, "73 kg")
        label(a, "same dock", 220, 579, 28, CYAN, c.reveal("same dock"), "center")
    elif n == 3:
        p = c.reveal("Cancel the matching dock")
        dock(a, 80, 208, 1 - .75 * p)
        dock(a, 80, 413, 1 - .75 * p)
        for i in range(3):
            cell(a, 430 + i * 100, 292, AMBER, "9", p)
        label(a, "73 − 46 = 27 kg", 948, 245, 38, PAPER, p, "center")
        label(a, "3 cells = 27 kg", 948, 345, 38, AMBER, c.reveal("three extra cells"), "center")
        label(a, "1 cell = 9 kg", 948, 445, 42, LIME, c.reveal("nine kilograms"), "center")
        label(a, "dock = 46 − 2 × 9 = 28 kg", 640, 570, 32, CYAN, c.reveal("twenty-eight"), "center")
    elif n == 4:
        module_row(a, 92, 213, 2, 3, 1)
        readout(a, 858, 190, "36")
        label(a, "× 2", 762, 265, 36, LIME, c.reveal("Duplicate the entire first test"), "center")
        module_row(a, 92, 424, 4, 2, 1)
        readout(a, 858, 400, "40")
        label(a, "2S + 3B = 36", 585, 335, 30, PAPER, 1, "center")
        label(a, "4S + 2B = 40", 585, 541, 30, PAPER, 1, "center")
    elif n == 5:
        p = c.reveal("four solar modules cancel")
        module_row(a, 100, 188, 4, 6, .82)
        readout(a, 912, 172, "72", LIME, 1, 238)
        module_row(a, 100, 384, 4, 2, .82)
        readout(a, 912, 368, "40", LIME, 1, 238)
        a.box(88, 164, 252, 346, fill=CYAN, radius=22, opacity=.09 * p)
        label(a, "4B = 32", 650, 310, 44, AMBER, c.reveal("four storage cells remain"), "center")
        label(a, "B = 8", 650, 400, 47, LIME, c.reveal("eight units"), "center")
        label(a, "2S + 24 = 36  →  S = 6", 650, 510, 34, CYAN, c.reveal("six units"), "center")
    elif n == 6:
        module_row(a, 95, 204, 3, 2, .92)
        readout(a, 865, 185, "54")
        label(a, "× 5", 765, 244, 34, LIME, c.reveal("multiply the first test by five"), "center")
        module_row(a, 95, 414, 2, 5, .92)
        readout(a, 865, 395, "69")
        label(a, "× 2", 765, 454, 34, LIME, c.reveal("second by two"), "center")
        label(a, "15C + 10Z = 270", 585, 310, 29, PAPER, c.reveal("ten silver modules"), "center")
        label(a, " 4C + 10Z = 138", 585, 520, 29, PAPER, c.reveal("ten silver modules"), "center")
    elif n == 7:
        p = c.reveal("eleven copper modules")
        label(a, "15C + 10Z", 280, 212, 38, CYAN, 1, "center")
        label(a, "− (4C + 10Z)", 280, 282, 38, CORAL if 'CORAL' in globals() else RED, 1, "center")
        a.line([(98, 318), (462, 318)], DIM, 3)
        label(a, "11C = 132", 280, 369, 43, LIME, p, "center")
        label(a, "C = 12,  Z = 9", 280, 460, 39, PAPER, c.reveal("copper is twelve"), "center")
        label(a, "equal loads", 900, 206, 29, PAPER, c.reveal("equal type totals"), "center")
        for i in range(3):
            a.box(690 + i * 79, 266, 62, 62, fill=CYAN, radius=12)
            label(a, "12", 721 + i * 79, 297, 20, "#142236", 1, "center")
        label(a, "=", 937, 297, 39, PAPER, 1, "center")
        for i in range(4):
            cell(a, 980 + i * 60, 274, AMBER, "9", 1, .52)
        label(a, "3 × 12 = 4 × 9 = 36", 930, 448, 35, GOLD if 'GOLD' in globals() else AMBER, c.reveal("thirty-six"), "center")
    else:
        label(a, "1", 150, 214, 36, CYAN)
        label(a, "Scale whole tests", 220, 214, 34, PAPER)
        label(a, "2", 150, 316, 36, AMBER)
        label(a, "Cancel one matched component", 220, 316, 34, PAPER, c.reveal("Cancel one matched component"))
        label(a, "3", 150, 418, 36, LIME)
        label(a, "Recover the other value", 220, 418, 34, PAPER, c.reveal("recover the other"))
        label(a, "4", 150, 520, 36, RED)
        label(a, "Check both original tests", 220, 520, 34, PAPER, c.reveal("check both original tests"))
        readout(a, 850, 221, "matched", CYAN, 1, 300)
        readout(a, 850, 384, "checked", LIME, c.reveal("check both original tests"), 300)


def poster(draw):
    return draw(5, 1)

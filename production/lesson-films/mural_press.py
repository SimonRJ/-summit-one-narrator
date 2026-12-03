"""A moving mural press makes sequence gaps, paired totals and missing rows visible."""

BACKGROUND = ("#10262b", "#08171c")
BRIDGE = "At the mural press, match the shortest strip with the longest. Why does every outside pair keep the same total as the next pair moving inward?"
HEAD = (
    "Terms sit on marks; increases sit between",
    "Count seven gaps to the eighth mark",
    "Start once, then add the gaps",
    "Fold twelve strips into outside pairs",
    "Every pair carries the same tile total",
    "An odd list leaves one middle strip",
    "Recover a missing strip from the full run",
    "Use its value to locate its row",
)
PAPER, MINT, CORAL, GOLD, CYAN, INK, DIM = (
    "#f6f1e7", "#6ee7c8", "#ff806f", "#ffd166", "#5bc0eb", "#15262d", "#557078"
)


def check_maths():
    assert 4 + 7 * 3 == 25
    rows = [14 + 3 * i for i in range(12)]
    assert rows[-1] == 47 and sum(rows) == 366
    odd = [17 + 2 * i for i in range(9)]
    assert sum(odd) == 225 and odd[4] == 25 and odd[-1] == 33
    run = [6 + 4 * i for i in range(10)]
    assert sum(run) == 240 and 240 - 206 == 34 and run.index(34) + 1 == 8


def label(a, text, x, y, size=34, colour=PAPER, alpha=1, align="left"):
    a.label(text, x, y, size, colour, alpha, align=align, bold=True)


def strip(a, x, y, value, colour=MINT, alpha=1, scale=10, height=28):
    width = value * scale
    a.box(x, y, width, height, fill=colour, radius=9, opacity=alpha)
    label(a, str(value), x + width - 18, y + height / 2, 20, INK, alpha, "center")


def card(a, x, y, title, value, colour=GOLD, alpha=1, width=290):
    a.box(x, y, width, 112, fill="#18363d", radius=20, opacity=alpha)
    label(a, title, x + width / 2, y + 31, 20, PAPER, alpha, "center")
    label(a, value, x + width / 2, y + 77, 38, colour, alpha, "center")


def draw(a, n, c):
    label(a, HEAD[n - 1], 68, 72, 43)
    a.line([(68, 120), (1210, 120)], DIM, 2)
    if n == 1:
        for i in range(8):
            x = 106 + i * 139
            a.box(x, 292, 62, 92, fill=MINT if i == 0 else "#254850", radius=14, opacity=1)
            label(a, str(i + 1), x + 31, 338, 25, INK if i == 0 else PAPER, 1, "center")
            if i < 7:
                a.line([(x + 67, 338), (x + 134, 338)], GOLD, 5)
        label(a, "8 terms", 330, 470, 34, MINT, 1, "center")
        label(a, "7 gaps", 907, 470, 34, GOLD, c.reveal("seven gaps"), "center")
        label(a, "The increase belongs between marks", 640, 564, 31, PAPER, c.reveal("between neighbouring terms"), "center")
    elif n == 2:
        for i in range(8):
            x = 115 + i * 139
            a.line([(x, 235), (x, 425)], CYAN if i in (0, 7) else DIM, 5)
            label(a, str(4 + 3 * i), x, 461, 24, PAPER, c.reveal("four metres") if i == 0 else 1, "center")
            if i < 7:
                p = c.reveal("three metres apart")
                a.box(x + 13, 314, 112, 42, fill=GOLD, radius=12, opacity=p)
                label(a, "+3", x + 69, 335, 21, INK, p, "center")
        card(a, 456, 516, "FROM MARK 1 TO MARK 8", "7 gaps", GOLD, c.reveal("seven equal gaps"), 368)
    elif n == 3:
        p = c.reveal("Seven gaps of three metres")
        card(a, 123, 220, "START", "4 m", CYAN)
        label(a, "+", 455, 277, 49, PAPER, p, "center")
        card(a, 508, 220, "SEVEN GAPS", "7 × 3 m", GOLD, p)
        label(a, "=", 832, 277, 49, PAPER, c.reveal("twenty-five metres"), "center")
        card(a, 884, 220, "EIGHTH MARK", "25 m", MINT, c.reveal("twenty-five metres"), 292)
        label(a, "term 8 uses 8 − 1 increases", 640, 454, 38, PAPER, c.reveal("eight minus one"), "center")
        label(a, "Never multiply by the term number itself", 640, 547, 30, CORAL, c.reveal("not eight increases"), "center")
    elif n == 4:
        rows = [14 + 3 * i for i in range(12)]
        for i, value in enumerate(rows):
            y = 150 + i * 35
            colour = CYAN if i < 6 else CORAL
            strip(a, 96, y, value, colour, 1, 10, 25)
            label(a, f"row {i + 1}", 78, y + 12, 17, PAPER, 1, "right")
        label(a, "14, 17, 20, …, 47", 966, 253, 37, PAPER, 1, "center")
        label(a, "12 rows", 966, 343, 39, GOLD, c.reveal("twelve printed strips"), "center")
        label(a, "pair the outside rows", 966, 435, 30, MINT, c.reveal("Fold the run"), "center")
    elif n == 5:
        pairs = [(14, 47), (17, 44), (20, 41), (23, 38), (26, 35), (29, 32)]
        for i, (left, right) in enumerate(pairs):
            y = 164 + i * 66
            strip(a, 92, y, left, CYAN, 1, 7, 28)
            strip(a, 352, y, right, CORAL, 1, 7, 28)
            label(a, "61", 695, y + 14, 25, GOLD, c.reveal("sixty-one"), "center")
        card(a, 818, 210, "SIX EQUAL PAIRS", "6 × 61", GOLD, c.reveal("six pairs"), 350)
        card(a, 818, 378, "TOTAL TILES", "366", MINT, c.reveal("three hundred sixty-six"), 350)
    elif n == 6:
        rows = [17 + 2 * i for i in range(9)]
        for i, value in enumerate(rows):
            y = 158 + i * 47
            colour = GOLD if i == 4 else (CYAN if i < 4 else CORAL)
            strip(a, 102, y, value, colour, 1, 11, 30)
        label(a, "9 rows", 875, 213, 37, PAPER, 1, "center")
        label(a, "total 225", 875, 295, 42, GOLD, c.reveal("two hundred twenty-five"), "center")
        label(a, "middle = 225 ÷ 9 = 25", 875, 390, 35, MINT, c.reveal("twenty-five"), "center")
        label(a, "17  ↔  25  ↔  33", 875, 490, 38, PAPER, c.reveal("seventeen") , "center")
    elif n == 7:
        run = [6 + 4 * i for i in range(10)]
        for i, value in enumerate(run):
            x = 90 + (i % 5) * 146
            y = 183 + (i // 5) * 148
            missing = i == 7
            a.box(x, y, 118, 100, fill="#27444a" if missing else MINT, radius=16, opacity=1)
            label(a, "?" if missing else str(value), x + 59, y + 51, 35, GOLD if missing else INK, 1, "center")
            label(a, str(i + 1), x + 59, y + 122, 18, PAPER, 1, "center")
        card(a, 860, 193, "COMPLETE RUN", "240", CYAN, c.reveal("two hundred forty"), 314)
        card(a, 860, 353, "VISIBLE TILES", "206", CORAL, c.reveal("two hundred six"), 314)
        label(a, "240 − 206 = ?", 1017, 541, 38, GOLD, c.reveal("missing strip"), "center")
    else:
        p = c.reveal("thirty-four tiles")
        card(a, 113, 197, "MISSING VALUE", "240 − 206 = 34", MINT, p, 424)
        card(a, 113, 379, "GAPS FROM 6", "(34 − 6) ÷ 4 = 7", GOLD, c.reveal("seven increases"), 424)
        a.line([(631, 252), (631, 488)], DIM, 3)
        label(a, "7 gaps means row 8", 900, 278, 45, PAPER, c.reveal("row eight"), "center")
        for i in range(8):
            x = 680 + i * 67
            a.box(x, 383, 46, 62, fill=GOLD if i == 7 else "#27444a", radius=10, opacity=1)
            label(a, str(i + 1), x + 23, 414, 20, INK if i == 7 else PAPER, 1, "center")
        label(a, "count terms • count gaps • pair ends", 900, 548, 28, MINT, c.reveal("Count terms"), "center")


def poster(draw):
    return draw(5, 1)

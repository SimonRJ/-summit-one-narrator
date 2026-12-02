"""A luminous score wall separates shared totals, leads, penalties and transfers."""

BACKGROUND = ("#161f31", "#0c1320")
BRIDGE = "On the lantern wall, build every score from the lowest column. Which extra cap belongs to Silver, and why does Gold's cap include both leads?"
HEAD = (
    "Read totals and leads",
    "Lift off the extra points",
    "Share, then restore",
    "Build every lead from one base",
    "Remove all caps together",
    "A transfer changes two columns",
    "Penalty first, transfer second",
    "Track the total and the gap",
)
PAPER, AMBER, BLUE, COPPER, SILVER, GOLD, RED, DIM = (
    "#f6f1e7", "#ffbd59", "#61bdf2", "#d98559", "#b8c5d6", "#f4d36a", "#ef6f6c", "#607087"
)


def check_maths():
    assert (58 - 10) // 2 == 24 and (58 + 10) // 2 == 34
    assert [(c, c + 7, c + 16) for c in range(93) if 3 * c + 23 == 92] == [(23, 30, 39)]
    assert (39 - 4, 30 + 4) == (35, 34)
    assert ((124 + 18) // 2, (124 - 18) // 2) == (71, 53)
    assert (66 - 10, 53 + 10) == (56, 63)


def label(a, text, x, y, size=34, colour=PAPER, alpha=1, align="left"):
    a.label(text, x, y, size, colour, alpha, align=align, bold=True)


def column(a, x, base, value, colour, name, alpha=1, scale=6):
    height = value * scale
    a.box(x, base - height, 126, height, fill=colour, radius=18, opacity=alpha)
    a.box(x + 13, base - height + 12, 100, max(8, height - 24), fill="#ffffff", radius=12, opacity=0.08 * alpha)
    label(a, str(round(value)), x + 63, base - height - 32, 31, colour, alpha, "center")
    label(a, name, x + 63, base + 31, 25, PAPER, alpha, "center")


def cap(a, x, y, value, colour, alpha=1, width=126):
    a.box(x, y, width, 48, fill=colour, radius=14, opacity=alpha)
    label(a, "+" + str(value), x + width / 2, y + 24, 25, "#172033", alpha, "center")


def total_card(a, value, subtitle, alpha=1):
    a.box(836, 183, 332, 155, fill="#202d45", radius=25, opacity=alpha)
    label(a, "SHARED TOTAL", 1002, 218, 23, SILVER, alpha, "center")
    label(a, str(value), 1002, 270, 56, PAPER, alpha, "center")
    label(a, subtitle, 1002, 316, 22, SILVER, alpha, "center")


def draw(a, n, c):
    label(a, HEAD[n - 1], 68, 72, 45)
    a.line([(68, 120), (1210, 120)], DIM, 2)
    base = 530
    if n == 1:
        column(a, 188, base, 34, AMBER, "Amber")
        column(a, 392, base, 24, BLUE, "Blue")
        p = c.reveal("shared total")
        total_card(a, 58, "34 + 24", p)
        label(a, "lead = 10", 640, 454, 35, GOLD, c.reveal("the lead"), "center")
    elif n == 2:
        p = c.reveal("Lift the ten-point cap")
        column(a, 166, base, 24, AMBER, "Amber base")
        column(a, 370, base, 24, BLUE, "Blue")
        cap(a, 166, base - 24 * 6 - 54 - 95 * p, 10, AMBER, 1)
        total_card(a, 48, "58 − 10", c.reveal("forty-eight"))
        label(a, "48 ÷ 2 = ?", 1000, 414, 39, PAPER, c.reveal("each equal column"), "center")
    elif n == 3:
        p = c.reveal("Restore the ten-point cap")
        column(a, 165, base, 24 + 10 * p, AMBER, "Amber")
        column(a, 370, base, 24, BLUE, "Blue")
        label(a, "24 + 34 = 58", 836, 242, 38, PAPER, c.reveal("twenty-four plus thirty-four"))
        label(a, "34 − 24 = 10", 836, 352, 38, GOLD, c.reveal("thirty-four minus twenty-four"))
    elif n == 4:
        column(a, 128, base, 23, COPPER, "Copper")
        column(a, 330, base, 30, SILVER, "Silver")
        column(a, 532, base, 39, GOLD, "Gold")
        cap(a, 330, base - 23 * 6 - 45, 7, SILVER, c.reveal("seven more"))
        cap(a, 532, base - 23 * 6 - 45, 16, GOLD, c.reveal("sixteen above"))
        total_card(a, 92, "3 bases + 7 + 16")
    elif n == 5:
        p = c.reveal("Remove all twenty-three extra points")
        column(a, 127, base, 23, COPPER, "Copper")
        column(a, 329, base, 23 + 7 * (1 - p), SILVER, "Silver")
        column(a, 531, base, 23 + 16 * (1 - p), GOLD, "Gold")
        label(a, "92 − 23 = 69", 1000, 232, 41, PAPER, p, "center")
        label(a, "69 ÷ 3 = 23", 1000, 322, 41, GOLD, c.reveal("twenty-three"), "center")
        label(a, "23, 30, 39", 1000, 431, 43, PAPER, c.reveal("thirty-nine"), "center")
    elif n == 6:
        p = c.reveal("passes four points")
        column(a, 242, base, 39 - 4 * p, GOLD, "Gold")
        column(a, 510, base, 30 + 4 * p, SILVER, "Silver")
        x = 340 + 165 * p
        a.box(x, 183, 78, 42, fill=GOLD, radius=12, opacity=1)
        label(a, "4", x + 39, 204, 24, "#182033", 1, "center")
        label(a, "39 − 30 = 9", 1002, 270, 35, PAPER, 1 - p, "center")
        label(a, "35 − 34 = 1", 1002, 365, 35, GOLD, p, "center")
        label(a, "gap changes by 2 × 4", 1002, 454, 30, SILVER, c.reveal("changes the gap by eight"), "center")
    elif n == 7:
        p = c.reveal("loses five points")
        column(a, 175, base, 71 - 5 * p, BLUE, "North", scale=5)
        column(a, 410, base, 53, AMBER, "South", scale=5)
        a.box(714, 185, 415, 92, fill="#202d45", radius=20)
        label(a, "124 total, lead 18", 922, 230, 34, PAPER, 1, "center")
        label(a, "71, 53  →  66, 53", 922, 339, 36, GOLD, p, "center")
        label(a, "target lead: South +7", 922, 432, 35, RED, c.reveal("South leads by seven"), "center")
    else:
        p = c.reveal("ten points move")
        column(a, 174, base, 66 - 10 * p, BLUE, "North", scale=5)
        column(a, 410, base, 53 + 10 * p, AMBER, "South", scale=5)
        label(a, "+13  →  −7", 902, 216, 50, PAPER, 1, "center")
        label(a, "20 ÷ 2 = 10", 902, 319, 43, GOLD, c.reveal("change of twenty"), "center")
        label(a, "56 + 63 = 119", 902, 420, 37, SILVER, p, "center")
        label(a, "TOTAL and GAP are different clues", 640, 579, 31, PAPER, c.reveal("track totals separately"), "center")


def poster(draw):
    return draw(4, 1)

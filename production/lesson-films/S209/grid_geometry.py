"""Enumerate grid-line squares and their actual unit-edge boundaries."""
from itertools import combinations, product

MISSING_EDGE = ((1, 2), (2, 2))


def boundary(x, y, size):
    sides = {
        'bottom': [((a, y), (a + 1, y)) for a in range(x, x + size)],
        'right': [((x + size, b), (x + size, b + 1)) for b in range(y, y + size)],
        'top': [((a, y + size), (a + 1, y + size)) for a in range(x, x + size)],
        'left': [((x, b), (x, b + 1)) for b in range(y, y + size)]
    }
    assert sum(map(len, sides.values())) == 4 * size
    return sides


def placements(width, height, side):
    return [(x, y, side) for y in range(height - side + 1) for x in range(width - side + 1)]


def audit(width=4, height=4, missing=MISSING_EDGE):
    all_squares = [s for size in range(1, min(width, height) + 1)
                   for s in placements(width, height, size)]
    found = {}
    for square in all_squares:
        sides = boundary(*square)
        hits = [name for name, edges in sides.items() if missing in edges]
        assert len(hits) <= 1
        found[square] = hits[0] if hits else None
    # Independent exhaustive vertex-set check. This visits every combination of four
    # distinct grid intersections; order and boundary membership are tested separately.
    points = list(product(range(width+1), range(height+1)))
    independent = set()
    for vertices in combinations(points, 4):
        xs=sorted({p[0] for p in vertices}); ys=sorted({p[1] for p in vertices})
        if len(xs)!=2 or len(ys)!=2 or xs[1]-xs[0]!=ys[1]-ys[0]:continue
        if set(vertices) != set(product(xs,ys)):continue
        a,b=missing
        if a[1]==b[1] and a[1] in ys and xs[0]<=a[0]<b[0]<=xs[1]:continue
        if a[0]==b[0] and a[0] in xs and ys[0]<=a[1]<b[1]<=ys[1]:continue
        independent.add((xs[0],ys[0],xs[1]-xs[0]))
    assert independent == {s for s,hit in found.items() if not hit}
    return found


if __name__=='__main__':
    import json
    rows=audit()
    assert len(rows)==30
    assert {s for s,hit in rows.items() if hit}=={(1,1,1),(1,2,1),(0,0,2),(1,0,2),(0,2,2),(1,2,2)}
    assert [sum(not side for sq,side in rows.items() if sq[2]==size) for size in range(1,5)]==[14,5,4,1]
    from pathlib import Path
    Path(__file__).with_name('enumerated-squares.json').write_text(json.dumps([
        {'lower_left':list(s[:2]),'side_length':s[2],'boundary':boundary(*s),'missing_on':hit}
        for s,hit in rows.items()], separators=(',',':'))+'\n')
    print(f'30 squares; all 120 sides and {sum(4*s[2] for s in rows)} unit-edge occurrences inspected')
    print([(s,b) for s,b in rows.items() if b])

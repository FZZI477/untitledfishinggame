"""Sprite archetypes: each function draws one kind of creature or item.
All face right. Coordinates are on the 48px work grid; the final sprite
is auto-cropped and centred into 32x32, so keep everything under ~30px.
"""
import math
from draw import (Sprite, ellipse, circle, rect, poly, line, path, star, grow,
                  hexc, light, dark, mix, INK)

WHITE = "#f4f4ec"
BLACK = "#141228"
GLOW = "#fff27a"


def _eye(s, x, y, size=2, col=WHITE, pupil=BLACK):
    if size >= 3:
        s.fill(rect(x - 1, y - 1, x + 1, y + 1), col, shade=False)
        s.fill(rect(x, y - 1, x + 1, y), pupil, shade=False)
    else:
        s.fill(rect(x, y, x + 1, y + 1), col, shade=False)
        s.dot(x + 1, y, pupil); s.dot(x + 1, y + 1, pupil)


# ======================================================================
# FISH
# ======================================================================
def fish(s, body, belly=None, fin=None, L=24, H=12, tail="fork", dorsal="low",
         anal=True, pattern=None, eye=2, mouth="line", extras=(), p=2.2,
         cx=24, cy=24, eyecol=WHITE):
    fin = fin or mix(hexc(body), dark(hexc(body)), 0.6)
    x0, x1 = cx - L / 2, cx + L / 2
    top, bot = cy - H / 2, cy + H / 2
    # --- fins behind the body
    tl = max(5, L * 0.28) if tail != "round" else max(4, L * 0.2)
    th = H * 0.5
    if tail == "fork":
        s.fill(poly([(x0 + 3, cy - 1), (x0 - tl, cy - th - 1), (x0 - tl + 3, cy), (x0 - tl, cy + th + 1), (x0 + 3, cy + 1)]), fin)
    elif tail == "round":
        s.fill(poly([(x0 + 3, cy - 2), (x0 - tl + 1, cy - th), (x0 - tl, cy - th + 2), (x0 - tl, cy + th - 2), (x0 - tl + 1, cy + th), (x0 + 3, cy + 2)]), fin)
    elif tail == "fan":
        s.fill(poly([(x0 + 3, cy), (x0 - tl, cy - th - 2), (x0 - tl + 1, cy), (x0 - tl, cy + th + 2)]), fin)
    elif tail == "long":
        s.fill(poly([(x0 + 3, cy - 1), (x0 - tl - 4, cy - th - 4), (x0 - tl, cy), (x0 - tl - 4, cy + th + 4), (x0 + 3, cy + 1)]), fin)
    elif tail == "point":
        s.fill(poly([(x0 + 3, cy - 2), (x0 - tl, cy), (x0 + 3, cy + 2)]), fin)
    if dorsal == "low":
        s.fill(poly([(cx - L * 0.28, top + 2), (cx - L * 0.12, top - 3), (cx + L * 0.12, top + 1)]), fin)
    elif dorsal == "tall":
        s.fill(poly([(cx - L * 0.25, top + 2), (cx - L * 0.2, top - 9), (cx + L * 0.12, top + 1)]), fin)
    elif dorsal == "spiky":
        pts = [(cx - L * 0.35, top + 2)]
        for i in range(5):
            xx = cx - L * 0.32 + i * L * 0.13
            pts += [(xx, top - 5), (xx + L * 0.065, top + 1)]
        pts.append((cx + L * 0.25, top + 2))
        s.fill(poly(pts), fin)
    elif dorsal == "sail":
        s.fill(poly([(cx - L * 0.35, top + 2), (cx - L * 0.15, top - 8), (cx + L * 0.1, top - 6), (cx + L * 0.25, top + 1)]), fin)
    elif dorsal == "ridge":
        s.fill(poly([(cx - L * 0.45, top + 2), (cx - L * 0.4, top - 2), (cx + L * 0.25, top - 1), (cx + L * 0.3, top + 2)]), fin)
    if anal == "tall":
        s.fill(poly([(cx - L * 0.25, bot - 2), (cx - L * 0.2, bot + 9), (cx + L * 0.1, bot - 1)]), fin)
    elif anal:
        s.fill(poly([(cx - L * 0.25, bot - 1), (cx - L * 0.18, bot + 3), (cx + L * 0.02, bot - 1)]), fin)
    # --- body
    bm = ellipse(cx, cy, L / 2, H / 2, p)
    s.fill(bm, body)
    if belly:
        s.fill({q for q in bm if q[1] >= cy + H * 0.12}, belly)
    # --- pattern
    if pattern:
        kind = pattern[0]
        if kind == "bands":                      # vertical bands, e.g. clownfish
            _, xs, col, w = (pattern + (2,))[:4]
            for bx in xs:
                band = {q for q in bm if bx <= q[0] < bx + w}
                edge = {q for q in bm if q[0] in (bx - 1, bx + w)}
                s.fill(edge, BLACK, shade=False)
                s.fill(band, col)
        elif kind == "bars":                     # thin dark bars, no edge
            _, xs, col = pattern
            for bx in xs:
                s.fill({q for q in bm if q[0] == bx}, col, shade=False)
        elif kind == "spots":
            _, col, n = pattern
            pts = sorted(bm)
            for _ in range(n):
                x, y = s.rng.choice(pts)
                if ellipse(cx, cy, L / 2 - 2, H / 2 - 2, p).__contains__((x, y)):
                    s.dot(x, y, col)
        elif kind == "stripe":                   # horizontal stripe
            _, col = pattern[:2]
            yy = pattern[2] if len(pattern) > 2 else 0
            s.fill({q for q in bm if q[1] in (int(cy + yy), int(cy + yy) - 1) and q[0] < x1 - 3}, col, shade=False)
        elif kind == "split":                    # front/back halves
            _, col = pattern
            s.fill({q for q in bm if q[0] < cx}, col)
        elif kind == "rainbow":
            cols = pattern[1]
            w = L / len(cols)
            for i, c in enumerate(cols):
                s.fill({q for q in bm if x0 + i * w <= q[0] < x0 + (i + 1) * w}, c)
        elif kind == "front":                    # coloured face
            _, col = pattern
            s.fill({q for q in bm if q[0] > cx + L * 0.18}, col)
    # --- details
    if "gill" in extras:
        gx = int(cx + L * 0.2)
        s.fill({q for q in bm if q[0] == gx and abs(q[1] + 0.5 - cy) < H * 0.32}, dark(dark(hexc(body))), shade=False)
    if "pec" in extras or True:
        s.fill(poly([(cx + 1, cy + 1), (cx - 4, cy + 4), (cx - 1, cy + 1)]), fin)
    ex, ey = int(x1 - L * 0.18), int(cy - H * 0.22)
    if mouth == "teeth":
        m = poly([(x1 + 1, cy - 2), (x1 - 4, cy + 1), (x1 + 1, cy + 4)])
        s.erase(m)
        s.fill(m & grow(bm, 1), "#5a1020", shade=False)
        for i in range(0, 5, 2):
            s.dot(x1 - 3 + i, cy - 1 + i // 3, WHITE)
            s.dot(x1 - 3 + i, cy + 2 + 0, WHITE)
    elif mouth == "line":
        s.dot(x1 - 1, cy + 1, dark(dark(hexc(body)))); s.dot(x1 - 2, cy + 1, dark(dark(hexc(body))))
    elif mouth == "big":
        s.fill(line(x1 - 5, cy + 1, x1, cy, 1), "#5a1020", shade=False)
    if eye:
        _eye(s, ex, ey, eye, col=eyecol)
    if "lure" in extras:
        s.fill(path([(ex - 1, top + 1), (ex - 1, top - 4), (ex + 3, top - 7), (ex + 6, top - 6)]), dark(hexc(body)), shade=False)
        s.fill(rect(ex + 6, top - 6, ex + 7, top - 5), GLOW, shade=False)
        s.dot(ex + 6, top - 6, "#ffffff")
    if "whiskers" in extras:
        s.fill(path([(x1 - 1, cy + 1), (x1 + 2, cy + 4), (x1 + 3, cy + 7)]), "#3a2a20", shade=False)
        s.fill(path([(x1 - 2, cy), (x1 + 1, cy - 2), (x1 + 4, cy - 1)]), "#3a2a20", shade=False)
    if "bill" in extras:
        s.fill(poly([(x1 - 2, cy - 2), (x1 + 11, cy - 1), (x1 - 2, cy + 1)]), light(hexc(body)) if True else body)
    if "saw" in extras:
        s.fill(rect(int(x1 - 1), int(cy - 1), int(x1 + 9), int(cy)), "#b8a98a")
        for i in range(0, 10, 2):
            s.dot(x1 + i, cy - 2, WHITE); s.dot(x1 + i, cy + 1, WHITE)
    if "crescent" in extras:
        c = ellipse(cx - 1, cy - 1, 3.5, 3.5) - ellipse(cx + 1, cy - 2, 3, 3)
        s.fill(c, "#fff2b0", shade=False)
    if "sparkle" in extras:
        for (x, y) in ((cx - 6, top - 3), (cx + 6, bot + 2), (x0 - 2, top)):
            s.dot(x, y, "#ffffff")
    if "steam" in extras:
        for i, sx in enumerate((cx - 4, cx + 1, cx + 6)):
            s.fill(path([(sx, top - 2), (sx - 1, top - 4), (sx, top - 6)]), "#dfe6f0", shade=False)
    return bm


def cooked(s, col, dish=None, burnt=False, **kw):
    fish(s, col, belly=light(hexc(col)), fin=dark(hexc(col)), L=22, H=10, cy=22, **kw)
    if burnt:
        for _ in range(16):
            x, y = s.rng.choice(sorted(s.px))
            s.dot(x, y, "#1c1410")
    if dish == "plate":
        s.fill(ellipse(24, 29, 15, 3.2), "#e8e4dc")
    elif dish == "bowl":
        s.fill(ellipse(24, 29, 14, 5) - ellipse(24, 24, 14, 5), "#6aa0c8")
    elif dish == "leaf":
        s.fill(ellipse(24, 29, 15, 3), "#4f8a3a")


def skelefish(s, bone="#e8e0c8", L=24, cx=24, cy=24, glow=None):
    x0, x1 = cx - L / 2, cx + L / 2
    s.fill(poly([(x0 + 1, cy), (x0 - 5, cy - 5), (x0 - 3, cy), (x0 - 5, cy + 5)]), bone)
    s.fill(rect(int(x0), cy, int(x1 - 6), cy + 1), bone)
    for i, x in enumerate(range(int(x0 + 3), int(x1 - 6), 3)):
        h = int(5 * math.sin(math.pi * (x - x0) / (L - 4))) + 1
        s.fill(rect(x, cy - h, x, cy + h + 1), bone)
    head = ellipse(x1 - 3, cy, 5, 5)
    s.fill(head, bone)
    s.fill(rect(int(x1 - 2), cy - 2, int(x1 - 1), cy - 1), glow or BLACK, shade=False)
    m = poly([(x1 + 3, cy), (x1 - 3, cy + 2), (x1 + 3, cy + 4)])
    s.erase(m)
    if glow:
        s.fill(grow(rect(int(x1 - 2), cy - 2, int(x1 - 1), cy - 1)) - rect(int(x1 - 2), cy - 2, int(x1 - 1), cy - 1) & head, mix(hexc(glow), hexc(bone), .5), shade=False)


# ======================================================================
# SHARKS, WHALES, DOLPHINS
# ======================================================================
def _streamline(cx, cy, L, H, nose_p=1.6):
    m = set()
    rf, rb = L * 0.45, L * 0.55
    for y in range(48):
        for x in range(48):
            dx = x + 0.5 - cx
            if dx >= 0:
                nx, p = dx / rf, nose_p
            else:
                nx, p = -dx / rb, 2.2
            ry = H / 2 * (1 - 0.55 * max(0, -dx / rb) ** 1.5)
            ny = (y + 0.5 - cy) / ry
            if nx ** p + abs(ny) ** 2 <= 1:
                m.add((x, y))
    return m


def shark(s, body, belly=WHITE, L=28, H=10, variant=None, mouth="line", pattern=None, cx=24, cy=24):
    body = hexc(body); fin = dark(body)
    x0, x1 = cx - L * 0.55, cx + L * 0.45
    top = cy - H / 2
    s.fill(poly([(x0 + 5, cy - 1), (x0 - 4, cy - H * 0.95), (x0 + 1, cy + 1)]), fin)
    s.fill(poly([(x0 + 5, cy), (x0 - 2, cy + H * 0.65), (x0 + 1, cy - 1)]), fin)
    s.fill(poly([(cx - 5, top + 2), (cx - 3, top - 6), (cx - 1, top - 6), (cx + 3, top + 1)]), fin)
    bm = _streamline(cx, cy, L, H)
    s.fill(bm, body)
    s.fill({q for q in bm if q[1] >= cy + 1 and q[0] > x0 + 3}, belly)
    if pattern == "spots":
        for _ in range(10):
            x, y = s.rng.choice(sorted(q for q in bm if q[1] < cy))
            s.dot(x, y, light(body))
    if pattern == "stripes":
        for bx in range(int(cx - 8), int(cx + 6), 4):
            s.fill({q for q in bm if q[0] in (bx, bx + 1) and q[1] < cy}, dark(body), shade=False)
    s.fill(poly([(cx + 2, cy + 1), (cx - 3, cy + H * 0.85), (cx + 6, cy + 1)]), fin)
    gx = int(cx + L * 0.12)
    for i in range(3):
        s.fill(rect(gx + i * 2, int(cy - 1), gx + i * 2, int(cy + 1)), dark(dark(body)), shade=False)
    ex, ey = int(x1 - 5), int(cy - 2)
    if variant == "hammer":
        hm = rect(int(x1 - 4), int(cy - 6), int(x1 - 1), int(cy + 5))
        s.fill(hm, body)
        s.dot(x1 - 3, cy - 6, BLACK); s.dot(x1 - 3, cy + 5, BLACK)
    else:
        s.dot(ex, ey, BLACK); s.dot(ex, ey - 1, WHITE) if False else None
    if mouth == "jaws":
        m = poly([(x1 + 2, cy - 1), (x1 - 7, cy + 1), (x1 - 1, cy + 5)])
        s.erase(m)
        s.fill(m & grow(bm, 2), "#6a1428", shade=False)
        for i in range(0, 7, 2):
            s.dot(x1 - 6 + i, cy + 0 + i // 3, WHITE)
            s.dot(x1 - 5 + i, cy + 3 + (i > 3), WHITE)
    elif mouth == "wide":
        s.fill(rect(int(x1 - 8), int(cy + 1), int(x1 - 1), int(cy + 3)), "#3a1030", shade=False)
        s.fill(rect(int(x1 - 7), int(cy + 2), int(x1 - 2), int(cy + 2)), "#9adfff", shade=False)
    else:
        s.fill(line(x1 - 7, cy + 1, x1 - 2, cy + 1), dark(dark(body)), shade=False)
    if variant == "saw":
        s.fill(rect(int(x1 - 1), int(cy - 1), int(x1 + 9), int(cy)), "#b8a98a")
        for i in range(0, 10, 2):
            s.dot(x1 + i, cy - 2, WHITE); s.dot(x1 + i, cy + 1, WHITE)
    if variant == "spiral":
        sp = ellipse(x1 - 6, cy + 4, 3, 3) - ellipse(x1 - 6, cy + 4, 1.4, 1.4)
        s.fill(sp, "#f0e2b0", shade=False)
    if variant == "scar":
        for (a, b) in ((cx - 4, cy - 3), (cx + 2, cy - 2)):
            s.fill(line(a, b, a + 3, b + 2), "#c8a8a8", shade=False)
    return bm


def whale(s, body, belly="#d8e4f0", L=28, H=14, grooves=False, scars=False, cx=24, cy=24, spout=False):
    body = hexc(body); fin = dark(body)
    x0, x1 = cx - L / 2, cx + L / 2
    s.fill(poly([(x0 + 3, cy - 1), (x0 - 6, cy - 5), (x0 - 4, cy), (x0 - 7, cy + 2), (x0 + 3, cy + 2)]), fin)
    bm = ellipse(cx + 1, cy, L / 2, H / 2, 2.4) & {q for q in ellipse(cx, cy, L / 2 + 2, H / 2, 2) }
    bm = ellipse(cx + 1, cy, L / 2, H / 2, 2.4)
    # taper tail
    bm = {q for q in bm if not (q[0] < cx - L * 0.2 and abs(q[1] + 0.5 - cy) > H / 2 * (1 - (cx - L * 0.2 - q[0]) / (L * 0.35)))}
    s.fill(bm, body)
    s.fill({q for q in bm if q[1] >= cy + H * 0.18}, belly)
    if grooves:
        for yy in range(int(cy + H * 0.25), int(cy + H / 2), 2):
            s.fill({q for q in bm if q[1] == yy and q[0] > cx - 2}, dark(hexc(belly)), shade=False)
    if scars:
        for (a, b) in ((cx - 5, cy - 3), (cx, cy - 4), (cx + 4, cy - 2)):
            s.fill(line(a, b, a + 3, b + 2), "#a89c98", shade=False)
    s.fill(poly([(cx + 2, cy + 2), (cx - 3, cy + 6), (cx + 1, cy + 3)]), fin)
    s.dot(x1 - 4, cy - 1, BLACK)
    s.fill(line(x1 - 6, cy + 2, x1, cy + 1), dark(dark(body)), shade=False)
    if spout:
        s.fill(path([(x1 - 8, cy - H / 2), (x1 - 8, cy - H / 2 - 4)]), "#bfe8ff", shade=False)
        s.dot(x1 - 9, cy - H / 2 - 5, "#bfe8ff"); s.dot(x1 - 7, cy - H / 2 - 5, "#bfe8ff")
    return bm


def dolphin(s, body, belly="#e8eef4", cx=24, cy=24, L=26, H=9, glow=None):
    body = hexc(body); fin = dark(body)
    x0, x1 = cx - L / 2, cx + L / 2
    s.fill(poly([(x0 + 3, cy - 1), (x0 - 5, cy - 5), (x0 - 3, cy), (x0 - 5, cy + 4), (x0 + 3, cy + 1)]), fin)
    s.fill(poly([(cx - 4, cy - H / 2 + 2), (cx - 4, cy - H / 2 - 5), (cx + 2, cy - H / 2 + 1)]), fin)
    bm = _streamline(cx - 2, cy, L - 4, H, 2.0)
    s.fill(bm, body)
    s.fill({q for q in bm if q[1] >= cy + 1}, belly)
    s.fill(poly([(x1 - 4, cy), (x1 + 3, cy + 1), (x1 - 4, cy + 2)]), body)
    s.fill(poly([(cx + 1, cy + 2), (cx - 3, cy + 6), (cx + 2, cy + 3)]), fin)
    s.dot(x1 - 5, cy - 1, BLACK)
    s.fill(line(x1 - 4, cy + 1, x1 + 2, cy + 1), dark(dark(body)), shade=False)
    if glow:
        for _ in range(8):
            x, y = s.rng.choice(sorted(bm))
            s.dot(x, y, glow)
    return bm


# ======================================================================
# EELS / SERPENTS
# ======================================================================
def eel(s, body, belly=None, fin=None, L=28, T=3.5, amp=3, freq=1.6, cx=24, cy=24, split=None,
        bones=False, teeth=False, head_r=None):
    body = hexc(body)
    x0, x1 = cx - L / 2, cx + L / 2
    m = set(); edge_top = set()
    for x in range(int(x0), int(x1)):
        t = (x - x0) / L
        yc = cy + amp * math.sin(t * math.pi * 2 * freq / 2 * 2)
        half = T * (0.35 + 0.65 * t)
        for y in range(int(yc - half - 1), int(yc + half + 2)):
            if abs(y + 0.5 - yc) <= half:
                m.add((x, y))
        edge_top.add((x, int(yc - half - 1)))
    hr = head_r or T * 1.3
    yh = cy + amp * math.sin(math.pi * 2 * freq)
    head = ellipse(x1, yh, hr * 1.4, hr)
    if fin and not bones:
        s.fill({q for q in edge_top if q[0] < x1 - 3}, fin, shade=False)
    if bones:
        s.fill({q for q in m if (q[0] % 3 == 0) or abs(q[1] + 0.5 - (cy + amp * math.sin((q[0] - x0) / L * math.pi * 2 * freq))) < 1}, body)
    else:
        s.fill(m, body)
        if split:
            s.fill({q for q in m if q[0] < cx}, split)
        if belly:
            s.fill({q for q in m if (q[0], q[1] + 1) not in m or (q[0], q[1] + 2) not in m}, belly)
    s.fill(head, body if not split else body)
    s.fill(rect(int(x1), int(yh - hr * 0.5), int(x1 + 1), int(yh - hr * 0.5) + 1), WHITE if not bones else BLACK, shade=False)
    s.dot(x1 + 1, yh - hr * 0.5, BLACK if not bones else "#ff4040")
    if teeth:
        mm = poly([(x1 + hr * 1.6, yh), (x1, yh + 1), (x1 + hr * 1.6, yh + hr)])
        s.erase(mm)
        s.dot(x1 + 1, yh + 1, WHITE); s.dot(x1 + 3, yh + 1, WHITE)
    else:
        s.fill(line(x1 + 1, yh + 1, x1 + hr * 1.2, yh + 1), dark(dark(body)), shade=False)
    return m | head


def serpent_neck(s, col, pts, w=4, head_dir=1, eye="#ffd040"):
    s.fill(path(pts, w), col)
    hx, hy = pts[-1]
    head = ellipse(hx + 2 * head_dir, hy, 3.5, 2.5)
    s.fill(head, col)
    s.fill(poly([(hx + 1 * head_dir, hy + 1), (hx + 6 * head_dir, hy + 1), (hx + 1 * head_dir, hy + 3)]), col)
    s.dot(hx + 2 * head_dir, hy - 1, eye)
    s.fill(poly([(hx - 1 * head_dir, hy - 2), (hx - 3 * head_dir, hy - 5), (hx, hy - 2)]), dark(hexc(col)))


def waves(s, y=34, x0=10, x1=38, col="#3a8fd8"):
    m = set()
    for x in range(x0, x1):
        h = 2 + int(1.5 * math.sin(x * 0.9))
        m |= {(x, yy) for yy in range(y - h, y + 2)}
    s.fill(m, col)
    for x in range(x0 + 1, x1, 5):
        s.dot(x, y - 3 - int(1.5 * math.sin(x * 0.9)) + 1, "#e8f6ff")


# ======================================================================
# FLAT / ROUND CREATURES
# ======================================================================
def ray(s, body, belly=None, spots=None, cx=24, cy=22, w=14, h=9):
    body = hexc(body)
    s.fill(line(cx, cy + h - 1, cx, cy + h + 7), dark(body), shade=False)
    m = poly([(cx, cy - h), (cx + w, cy + 1), (cx + 2, cy + h), (cx - 2, cy + h), (cx - w, cy + 1)])
    s.fill(m, body)
    s.fill(poly([(cx - 3, cy - h + 1), (cx - 5, cy - h - 3), (cx - 1, cy - h + 2)]), dark(body))
    s.fill(poly([(cx + 3, cy - h + 1), (cx + 5, cy - h - 3), (cx + 1, cy - h + 2)]), dark(body))
    if spots:
        for _ in range(9):
            x, y = s.rng.choice(sorted(m))
            if (x, y - 1) in m and (x, y + 1) in m:
                s.dot(x, y, spots)
    s.dot(cx - 3, cy - h + 3, BLACK); s.dot(cx + 3, cy - h + 3, BLACK)


def flounder(s, body, spots, cx=24, cy=24):
    s.fill(ellipse(cx, cy, 14, 9), dark(hexc(body)))
    bm = ellipse(cx + 1, cy, 12, 7)
    s.fill(bm, body)
    s.fill(poly([(cx - 11, cy), (cx - 17, cy - 5), (cx - 17, cy + 5)]), dark(hexc(body)))
    for _ in range(12):
        x, y = s.rng.choice(sorted(bm))
        s.dot(x, y, spots)
    _eye(s, cx + 7, cy - 4); _eye(s, cx + 9, cy - 1)


def puffer(s, body, belly, spike="#e8d8a0", cx=24, cy=24, r=9, spots=None):
    for i in range(14):
        a = i / 14 * 2 * math.pi
        s.fill(line(cx + r * math.cos(a), cy + r * math.sin(a), cx + (r + 3) * math.cos(a), cy + (r + 3) * math.sin(a)), spike, shade=False)
    s.fill(poly([(cx - r + 1, cy), (cx - r - 5, cy - 4), (cx - r - 5, cy + 4)]), dark(hexc(body)))
    bm = circle(cx, cy, r)
    s.fill(bm, body)
    s.fill({q for q in bm if q[1] > cy + 2}, belly)
    if spots:
        for _ in range(10):
            x, y = s.rng.choice(sorted(q for q in bm if q[1] < cy + 1))
            s.dot(x, y, spots)
    _eye(s, cx + 3, cy - 4, 3)
    s.fill(rect(cx + r - 1, cy + 1, cx + r, cy + 2), "#c85050", shade=False)


def blob(s, body, cx=24, cy=24):
    bm = ellipse(cx, cy, 11, 8, 2.2)
    s.fill(bm, body)
    s.fill(ellipse(cx + 4, cy + 2, 4, 3.5), light(hexc(body)))
    s.dot(cx - 1, cy - 2, BLACK); s.dot(cx + 8, cy - 2, BLACK)
    s.fill(line(cx + 1, cy + 6, cx + 7, cy + 6), dark(dark(hexc(body))), shade=False)
    s.fill(poly([(cx - 10, cy + 2), (cx - 15, cy - 1), (cx - 14, cy + 5)]), dark(hexc(body)))


def eyeball(s, iris, cx=24, cy=24, r=10, tentacles=None, stars=False):
    if tentacles:
        for i in range(6):
            a = math.pi * (0.15 + i * 0.14)
            pts = [(cx + r * 0.8 * math.cos(a), cy + r * 0.8 * math.sin(a))]
            for k in range(1, 4):
                pts.append((cx + (r + k * 2.5) * math.cos(a + k * 0.2), cy + (r + k * 2.5) * math.sin(a + k * 0.2)))
            s.fill(path(pts, 2), tentacles)
    s.fill(circle(cx, cy, r), "#ece4ea")
    s.fill(circle(cx + 1, cy, r * 0.55), iris)
    s.fill(ellipse(cx + 1, cy, r * 0.18, r * 0.45), BLACK, shade=False)
    s.fill(rect(cx - 2, cy - 4, cx - 1, cy - 3), "#ffffff", shade=False)
    for i in range(4):
        s.dot(cx - r + 2 + i, cy + 3 + i % 2, "#d04050")
    if stars:
        for (x, y) in ((cx - 13, cy - 9), (cx + 12, cy - 10), (cx + 13, cy + 8), (cx - 12, cy + 9)):
            s.fill({(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)}, "#fff6a0", shade=False)


# ======================================================================
# ROUND ITEMS
# ======================================================================
def orb(s, col, r=9, cx=24, cy=24, ring=None, stars=None, shine=True):
    if ring:
        s.fill(circle(cx, cy, r + 2.5) - circle(cx, cy, r + 1), ring, shade=False)
    m = circle(cx, cy, r)
    col = hexc(col)
    for (x, y) in m:
        d = math.hypot(x + 0.5 - (cx - r * 0.35), y + 0.5 - (cy - r * 0.35)) / (r * 1.6)
        c = light(col) if d < 0.3 else col if d < 0.65 else dark(col)
        s.px[(x, y)] = c
    if stars:
        for _ in range(7):
            x, y = s.rng.choice(sorted(m))
            s.dot(x, y, stars)
    if shine:
        s.fill(rect(int(cx - r * 0.5), int(cy - r * 0.55), int(cx - r * 0.5) + 1, int(cy - r * 0.55) + 1), "#ffffff", shade=False)


def beachball(s, cx=24, cy=24, r=10):
    cols = ["#e83838", "#f4f4ec", "#3870e8", "#f4f4ec", "#f8c830", "#f4f4ec"]
    m = circle(cx, cy, r)
    for (x, y) in m:
        a = (math.atan2(y + 0.5 - cy, x + 0.5 - cx) + math.pi) / (2 * math.pi)
        s.px[(x, y)] = hexc(cols[int(a * 6) % 6])
    shade = {q for q in m if math.hypot(q[0] + 0.5 - cx + 3, q[1] + 0.5 - cy + 3) > r * 1.15}
    for q in shade:
        s.px[q] = dark(s.px[q])
    s.fill(circle(cx, cy, 2), "#f4f4ec", shade=False)
    s.fill(rect(cx - 5, cy - 6, cx - 4, cy - 5), "#ffffff", shade=False)


def sun(s, face=True, cx=24, cy=24):
    for i in range(12):
        a = i / 12 * 2 * math.pi
        s.fill(poly([(cx + 8 * math.cos(a - 0.22), cy + 8 * math.sin(a - 0.22)), (cx + 14 * math.cos(a), cy + 14 * math.sin(a)), (cx + 8 * math.cos(a + 0.22), cy + 8 * math.sin(a + 0.22))]), "#f89828")
    orb(s, "#f8d038", r=9, cx=cx, cy=cy, shine=False)
    if face:
        s.fill(rect(cx - 4, cy - 2, cx - 3, cy - 1), "#7a4010", shade=False)
        s.fill(rect(cx + 2, cy - 2, cx + 3, cy - 1), "#7a4010", shade=False)
        s.fill(path([(cx - 3, cy + 3), (cx - 1, cy + 4), (cx + 1, cy + 4), (cx + 3, cy + 3)]), "#7a4010", shade=False)


def moon(s, col="#d8dcf0", face=True, cx=24, cy=24):
    m = circle(cx, cy, 11) - circle(cx + 6, cy - 3, 9)
    s.fill(m, col)
    for (x, y) in ((cx - 6, cy + 3), (cx - 4, cy - 5), (cx - 1, cy + 7)):
        s.fill(rect(x, y, x + 1, y + 1), dark(hexc(col)), shade=False)
    if face:
        s.fill(rect(cx - 2, cy + 0, cx - 1, cy + 0), "#3a3a60", shade=False)
        s.fill(line(cx - 1, cy + 4, cx + 1, cy + 5), "#3a3a60", shade=False)


def starfish(s, col, spots="#fff0c0", cx=24, cy=25):
    m = star(cx, cy, 13, 5.5)
    s.fill(m, col)
    for (x, y) in sorted(m):
        if (x * 7 + y * 3) % 11 == 0 and (x, y - 1) in m and (x, y + 1) in m:
            s.dot(x, y, spots)


# ======================================================================
# STICK ITEMS
# ======================================================================
def stick(s, col, x0=12, y0=36, x1=36, y1=12, w=3):
    s.fill(line(x0, y0, x1, y1, w), col)


# ======================================================================
# ASCII TEMPLATES
# ======================================================================
def template(s, art, palette, cx=24, cy=24, shade=True, scale=None):
    rows = [r for r in art.strip("\n").split("\n")]
    if scale is None:  # grow small art so it sits at roughly fish size
        size = max(len(rows), max(len(r) for r in rows))
        scale = 2 if size <= 15 else 1.5 if size <= 20 else 1
    if scale != 1:
        h0 = len(rows); w0 = max(len(r) for r in rows)
        rows = ["".join((rows[int(y / scale)] + "." * w0)[int(x / scale)] for x in range(int(w0 * scale)))
                for y in range(int(h0 * scale))]
    h = len(rows); w = max(len(r) for r in rows)
    ox, oy = int(cx - w / 2), int(cy - h / 2)
    regions = {}
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in palette:
                regions.setdefault(ch, set()).add((x + ox, y + oy))
    for ch, col in palette.items():
        if ch in regions:
            flat = ch.isupper() or not shade
            s.fill(regions[ch], col, shade=not flat)

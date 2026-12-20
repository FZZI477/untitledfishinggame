"""Tiny pixel-art toolkit used to draw the game's 16-bit sprites from scratch.

Shapes are filled with one flat colour; every shape gets automatic 3-tone
shading (warm highlight on its top edge, cool shadow on its bottom edge),
and the finished sprite gets a 1px dark "selective" outline.
"""
import colorsys, math, random
from PIL import Image

INK = (20, 18, 40)
WORK = 48          # drawing area; the result is cropped and centred
OUT = 40           # final sprite size


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _hsv_shift(c, dv, ds, hue_to, hue_amt):
    r, g, b = (v / 255 for v in c)
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    if s > 0.08:  # hue-shift shading (shadows lean blue/purple, lights lean yellow)
        d = ((hue_to - h + 0.5) % 1.0) - 0.5
        h = (h + d * hue_amt) % 1.0
    s = min(1, max(0, s + ds))
    v = min(1, max(0, v + dv))
    return tuple(round(x * 255) for x in colorsys.hsv_to_rgb(h, s, v))


def light(c):
    return _hsv_shift(c, 0.16, -0.12, 1 / 6, 0.12)


def dark(c):
    return _hsv_shift(c, -0.24, 0.10, 0.70, 0.16)


def mix(a, b, t):
    return tuple(round(a[i] * (1 - t) + b[i] * t) for i in range(3))


# ---------------------------------------------------------------- masks
def ellipse(cx, cy, rx, ry, p=2.0):
    m = set()
    for y in range(WORK):
        for x in range(WORK):
            dx = (x + 0.5 - cx) / max(rx, 0.01)
            dy = (y + 0.5 - cy) / max(ry, 0.01)
            if abs(dx) ** p + abs(dy) ** p <= 1:
                m.add((x, y))
    return m


def circle(cx, cy, r):
    return ellipse(cx, cy, r, r)


def rect(x0, y0, x1, y1):
    x0, y0, x1, y1 = (int(round(v)) for v in (x0, y0, x1, y1))
    return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}


def poly(pts):
    m = set()
    n = len(pts)
    for y in range(WORK):
        for x in range(WORK):
            px, py = x + 0.5, y + 0.5
            inside = False
            j = n - 1
            for i in range(n):
                xi, yi = pts[i]; xj, yj = pts[j]
                if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi + 1e-9) + xi:
                    inside = not inside
                j = i
            if inside:
                m.add((x, y))
    return m


def line(x0, y0, x1, y1, w=1):
    m = set()
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
    for i in range(steps + 1):
        t = i / steps
        x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t
        for ox in range(w):
            for oy in range(w):
                m.add((int(math.floor(x + ox - (w - 1) / 2)), int(math.floor(y + oy - (w - 1) / 2))))
    return m


def path(points, w=1):
    m = set()
    for a, b in zip(points, points[1:]):
        m |= line(*a, *b, w=w)
    return m


def star(cx, cy, ro, ri, n=5, rot=-math.pi / 2):
    pts = []
    for i in range(n * 2):
        r = ro if i % 2 == 0 else ri
        a = rot + i * math.pi / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return poly(pts)


def grow(m, d=1):
    out = set(m)
    for _ in range(d):
        out |= {(x + dx, y + dy) for (x, y) in out for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))}
    return out


# ---------------------------------------------------------------- canvas
class Sprite:
    def __init__(self, seed=0):
        self.px = {}
        self.rng = random.Random(seed)

    def fill(self, mask, col, shade=True, flat=False):
        """Paint a shape. shade: auto highlight/shadow on its own edges."""
        if isinstance(col, str):
            col = hexc(col)
        for (x, y) in mask:
            if not (0 <= x < WORK and 0 <= y < WORK):
                continue
            c = col
            if shade and not flat:
                if (x, y - 1) not in mask:
                    c = light(col)
                elif (x, y + 1) not in mask or ((x, y + 2) not in mask and (x - 1, y + 1) not in mask):
                    c = dark(col)
            self.px[(x, y)] = c

    def dot(self, x, y, col):
        if isinstance(col, str):
            col = hexc(col)
        self.px[(int(x), int(y))] = col

    def erase(self, mask):
        for p in mask:
            self.px.pop(p, None)

    def mask(self):
        return set(self.px)

    def render(self, outline=True):
        if not self.px:
            return Image.new("RGBA", (OUT, OUT))
        if outline:
            ring = {}
            for (x, y), c in self.px.items():
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = (x + dx, y + dy)
                    if q not in self.px and q not in ring:
                        ring[q] = mix(dark(c), INK, 0.7)
            allpx = dict(self.px); allpx.update(ring)
        else:
            allpx = self.px
        xs = [p[0] for p in allpx]; ys = [p[1] for p in allpx]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        w, h = x1 - x0 + 1, y1 - y0 + 1
        if w > OUT or h > OUT:
            raise ValueError(f"sprite too large: {w}x{h}")
        ox = (OUT - w) // 2 - x0
        oy = (OUT - h) // 2 - y0
        im = Image.new("RGBA", (OUT, OUT))
        for (x, y), c in allpx.items():
            im.putpixel((x + ox, y + oy), tuple(c) + (255,))
        return im

#!/usr/bin/env python3
"""Builds every graphic for Full Fathom Five from 3D polygon models (standard library only).

Usage: build_assets.py OUTDIR

The tube is projected once, here. Each tube pixel stores a *depth slice* number (0-6)
rather than a color, so the game animates the whole tunnel by rewriting palettes.
A tile only ever touches two neighboring lanes, and palette N holds lanes N and N+1,
which lets all 12 lanes be lit independently.
"""
import math, os, struct, sys

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

LANES = 12
BEAT = 28              # frames per beat (7 frames per 16th note, 128 BPM)
APPROACH = BEAT * 4    # frames a note takes from the far end to the rim
OVERSHOOT = 15         # frames a missed note keeps flying past the rim
ZFAR = 3.4
GEM_MID = 5            # gems are centered this far above the tube wall
CHR_BASE, SPR_BASE = 0x0A00, 0x3400
CLAW_BASE = 0x6600     # 512-word aligned for 32x64 sprites; the title screen puts the logo here instead of the claw


def save(name, data):
    with open(os.path.join(OUT, name), 'wb') as f:
        f.write(data)


def words(ws):
    return struct.pack('<%dH' % len(ws), *ws)


# ---------------------------------------------------------------- web shapes
def web(rx, ry, cx, cy, radii):
    """Vertices for one quadrant (0, 30, 60, 90 degrees), mirrored to all four."""
    v = []
    for i in range(LANES):
        a = math.radians(30 * i)
        q = i % 6
        r = radii[q if q <= 3 else 6 - q]
        v.append((rx * r * math.cos(a), ry * r * math.sin(a)))
    return dict(v=v, cx=cx, cy=cy)


GAME = web(106, 98, 128, 112, [1, 1, 1, 1])
TITLE = web(126, 100, 128, 98, [1.0, .74, 1.0, .82])


def z_of(d):
    return 1 + d / APPROACH * (ZFAR - 1)


def render_web(w, name, stars):
    import random
    rnd = random.Random(7)
    pix = [[0] * 256 for _ in range(224)]
    lane_at = [[-1] * 256 for _ in range(224)]
    bayer = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
    V = w['v']
    for y in range(224):
        for x in range(256):
            dx, dy = x + .5 - w['cx'], y + .5 - w['cy']
            for i in range(LANES):
                a, b = V[i], V[(i + 1) % LANES]
                det = a[0] * b[1] - a[1] * b[0]
                p = (dx * b[1] - dy * b[0]) / det
                q = (a[0] * dy - a[1] * dx) / det
                if p >= 0 and q > 0:
                    break
            s = p + q
            if s <= 0 or s > 1.012 or 1 / s > ZFAR * 1.02:
                continue
            lane_at[y][x] = i
            r = math.hypot(dx, dy) / s
            near = min(abs(dx * v[1] - dy * v[0]) / math.hypot(*v) for v in (a, b))
            if (1 - s) * r < 1.2 or 1 / s > ZFAR * .97 or near < .36 + .5 * s:
                pix[y][x] = 15
                continue
            d = max(0, (1 / s - 1) / (ZFAR - 1) * APPROACH)
            fog = (d - 62) / 75
            if fog * 16 > bayer[y & 3][x & 3] + .5:
                continue
            pix[y][x] = 1 + int(d / 4) % 7 + 7 * (i & 1)
    for _ in range(stars):
        x, y = rnd.randrange(256), rnd.randrange(224)
        if all(lane_at[yy][xx] < 0 for yy in range(y & ~7, (y & ~7) + 8)
               for xx in range(x & ~7, (x & ~7) + 8)):
            pix[y][x] = rnd.randrange(1, 5)
    tiles, chrs, bat = {}, [], []
    for ty in range(28):
        for tx in range(32):
            count = {}
            t = [pix[ty * 8 + j][tx * 8:tx * 8 + 8] for j in range(8)]
            for j in range(8):
                for k in range(8):
                    l = lane_at[ty * 8 + j][tx * 8 + k]
                    if l >= 0:
                        count[l] = count.get(l, 0) + 1
            if count:
                pal = max(range(LANES), key=lambda n: (
                    count.get(n, 0) + count.get((n + 1) % LANES, 0), count.get(n, 0)))
            else:
                pal = 13
            data = [0] * 16
            for j in range(8):
                for k in range(8):
                    c = t[j][k]
                    for pl in range(4):
                        if c >> pl & 1:
                            data[j + (pl >> 1) * 8] |= 1 << (7 - k + (pl & 1) * 8)
            key = tuple(data)
            if key not in tiles:
                tiles[key] = len(chrs) // 16
                chrs += data
            bat.append(pal << 12 | (CHR_BASE // 16 + tiles[key]))
    assert CHR_BASE + len(chrs) <= SPR_BASE, (name, len(chrs))
    save(name + '.bat', words(bat))
    save(name + '.chr', words(chrs))
    print(name, 'tiles', len(chrs) // 16)
    return len(chrs)


# ---------------------------------------------------------------- polygons
class Canvas:
    def __init__(s, w, h):
        s.w, s.h, s.p = w, h, [[0] * w for _ in range(h)]

    def poly(s, pts, c):
        """Fill a convex polygon."""
        area = sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(pts, pts[1:] + pts[:1]))
        if abs(area) < .01:
            return
        if area < 0:
            pts = pts[::-1]
        x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
        y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
        e = list(zip(pts, pts[1:] + pts[:1]))
        for y in range(max(0, int(y0)), min(s.h, int(y1) + 2)):
            for x in range(max(0, int(x0)), min(s.w, int(x1) + 2)):
                px, py = x + .5, y + .5
                if all((b[0] - a[0]) * (py - a[1]) - (b[1] - a[1]) * (px - a[0]) >= -1e-6
                       for a, b in e):
                    s.p[y][x] = c

    def line(s, a, b, c):
        n = int(max(abs(a[0] - b[0]), abs(a[1] - b[1])) * 1.5) + 1
        for i in range(n + 1):
            x = int(a[0] + (b[0] - a[0]) * i / n)
            y = int(a[1] + (b[1] - a[1]) * i / n)
            if 0 <= x < s.w and 0 <= y < s.h:
                s.p[y][x] = c

    def outline(s, pts, c):
        for a, b in zip(pts, pts[1:] + pts[:1]):
            s.line(a, b, c)

    def cells(s, x0=0, y0=0, w=None, h=None):
        """Encode as PC Engine 16x16 sprite cells, row by row."""
        out = []
        for cy in range(y0, y0 + (h or s.h), 16):
            for cx in range(x0, x0 + (w or s.w), 16):
                for pl in range(4):
                    for j in range(16):
                        v = 0
                        for k in range(16):
                            v = v << 1 | (s.p[cy + j][cx + k] >> pl & 1)
                        out.append(v)
        return out


def lane_frame(i):
    a, b = GAME['v'][i], GAME['v'][i + 1]
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    e = ((b[0] - a[0]) / 2, (b[1] - a[1]) / 2)
    L = math.hypot(*e)
    n = (-e[1], e[0])
    if n[0] * m[0] + n[1] * m[1] > 0:
        n = (-n[0], -n[1])
    return m, e, (n[0] / L, n[1] / L)       # rim midpoint, half edge, inward normal


def project(frame, u, h, z):
    m, e, n = frame
    return ((m[0] + u * e[0] + h * n[0]) / z, (m[1] + u * e[1] + h * n[1]) / z)


spr = []            # common sprite data, loaded at SPR_BASE


def alloc(ws, align):
    while (SPR_BASE + len(spr)) % align:
        spr.append(0)
    a = SPR_BASE + len(spr)
    spr.extend(ws)
    return a


tables = {}


def build_notes():
    """Faceted gems: 3 orientations x 16 depths. The other 9 lanes are flips."""
    scales = [.29 + k * (1.08 - .29) / 15 for k in range(16)]
    shapes = []
    for o in range(3):
        f = lane_frame(o)
        for k, s in enumerate(scales):
            z = 1 / s
            size = 16
            while True:
                c = Canvas(size, size)
                o0 = project(f, 0, GEM_MID, z)
                P = lambda u, h, dz: tuple(
                    size / 2 + a - b for a, b in zip(project(f, u, h, z + dz), o0))
                bn = [P(-.38, 0, -.04), P(.38, 0, -.06)]
                bf = [P(.38, 0, .10), P(-.38, 0, .10)]
                tn = [P(-.2, 10, -.01), P(.2, 10, -.01)]
                tf = [P(.2, 10, .07), P(-.2, 10, .07)]
                allp = bn + bf + tn + tf
                if size == 32 or all(0 <= v < size for p in allp for v in p):
                    break
                size = 32
            assert all(-3 <= v <= size + 2 for p in allp for v in p), (o, k, allp)
            c.poly([bf[0], bf[1], tf[1], tf[0]], 5)
            c.poly([bn[0], tn[0], tf[1], bf[1]], 4)
            c.poly([bn[1], tn[1], tf[0], bf[0]], 2)
            c.poly(tn + tf, 6)
            c.poly([bn[0], bn[1], tn[1], tn[0]], 3)
            if s > .5:
                c.outline([bn[0], bn[1], tn[1], tn[0]], 1)
            c.line(bn[0], bn[1], 1)
            shapes.append((size, c.cells()))
    addr = [0] * len(shapes)
    for want in (32, 16):       # big ones first keeps the alignment tight
        for i, (size, d) in enumerate(shapes):
            if size == want:
                addr[i] = alloc(d, 256 if size == 32 else 64)
    tables['note_pat'] = ('unsigned int', [a >> 5 for a in addr])
    tables['note_big'] = ('unsigned char', [int(s == 32) for s, _ in shapes])
    px, py, fr = [], [], []
    for o in range(3):
        for d in range(-OVERSHOOT, APPROACH + 1):
            x, y = project(lane_frame(o), 0, GEM_MID, z_of(d))
            px.append(round(x))
            py.append(round(y))
    for d in range(-OVERSHOOT, APPROACH + 1):
        s = 1 / z_of(d)
        fr.append(min(range(16), key=lambda k: abs(scales[k] - s)))
    tables['pos_x'] = ('unsigned char', px)
    tables['pos_y'] = ('unsigned char', py)
    tables['depth_frame'] = ('unsigned char', fr)


def build_tails():
    a = []
    for r in (2.2, 3.6, 5.5):
        c = Canvas(16, 16)
        c.poly([(8, 8 - r), (8 + r, 8), (8, 8 + r), (8 - r, 8)], 3)
        c.poly([(8, 8 - r), (8 + r, 8), (8, 8)], 6)
        c.poly([(8, 8), (8, 8 + r), (8 - r, 8)], 5)
        a.append(alloc(c.cells(), 64) >> 5)
    tables['tail_pat'] = ('unsigned int', a)


def build_burst():
    a = []
    for f in range(4):
        c = Canvas(32, 32)
        for i in range(9):
            t = i * math.tau / 9 + f * .22
            r0, r1 = 1 + f * 3.4, 6 + f * 3.0 + (i % 3)
            wd = (.36, .26, .17, .10)[f]
            q = lambda r, t: (16 + r * math.cos(t), 16 + r * math.sin(t))
            c.poly([q(r0, t), q((r0 + r1) / 2, t - wd), q(r1, t), q((r0 + r1) / 2, t + wd)],
                   1 + (i + f) % 4)
        if f == 0:
            c.poly([(16, 9), (23, 16), (16, 23), (9, 16)], 1)
        a.append(alloc(c.cells(), 256) >> 5)
    tables['burst_pat'] = ('unsigned int', a)


def build_hub():
    """Spinning, lit octahedral star at the far end of the tube (90 degree symmetry)."""
    a = []
    ax = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    for f in range(8):
        t = f / 8 * math.pi / 2
        tris = []
        for sx in (1, -1):
            for sy in (1, -1):
                for sz in (1, -1):
                    base = [(sx, 0, 0), (0, sy * 1.0, 0), (0, 0, sz)]
                    tip = (sx * .72, sy * .72, sz * .72)
                    for i in range(3):
                        tris.append([base[i], base[(i + 1) % 3], tip])
        faces = []
        for tri in tris:
            pts = []
            for x, y, z in tri:
                x, z = x * math.cos(t) + z * math.sin(t), -x * math.sin(t) + z * math.cos(t)
                y, z = y * math.cos(.5) - z * math.sin(.5), y * math.sin(.5) + z * math.cos(.5)
                pts.append((x, y, z))
            u = [pts[1][i] - pts[0][i] for i in range(3)]
            v = [pts[2][i] - pts[0][i] for i in range(3)]
            n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
            c = [sum(p[i] for p in pts) / 3 for i in range(3)]
            if sum(a * b for a, b in zip(n, c)) < 0:
                n = [-q for q in n]
            L = math.sqrt(sum(q * q for q in n))
            if n[2] > 0:
                lit = max(0, (-.5 * n[0] - .6 * n[1] + .62 * n[2]) / L)
                faces.append((c[2], [(16 + p[0] * 12.5, 16 + p[1] * 12.5) for p in pts],
                              6 - min(5, int(lit * 6))))
        cv = Canvas(32, 32)
        for _, p, col in sorted(faces, key=lambda q: q[0]):
            cv.poly(p, col)
        a.append(alloc(cv.cells(), 256) >> 5)
    tables['hub_pat'] = ('unsigned int', a)


def build_claw():
    """64x64 claw, 3 orientations x (idle, strum), each stored as two 32x64 halves."""
    data, a = [], []
    for o in range(3):
        f = lane_frame(o)
        for strum in (0, 1):
            c = Canvas(64, 64)
            tip = 15 if not strum else 21
            back = -11 if not strum else -7
            # (u, h) outline of one arm, mirrored in u; h is toward the tube's axis
            arm = [[(0, back), (.62, back + 1), (.66, back + 8), (0, back + 6)],
                   [(.62, back + 1), (1.14, 0), (.92, 4), (.66, back + 8)],
                   [(1.14, 0), (.84, tip), (.92, 4)]]
            for dz, side in ((.10, True), (-.03, False)):
                for sgn in (1, -1):
                    for i, q in enumerate(arm):
                        p = [project(f, sgn * u, h, 1 + dz) for u, h in q]
                        p = [(32 + x - f[0][0], 32 + y - f[0][1]) for x, y in p]
                        c.poly(p, 5 if side else (2 if sgn > 0 else 3) + (strum and i == 2))
                        if not side:
                            c.outline(p, 1)
            for x0 in (0, 32):
                a.append((CLAW_BASE + len(data)) >> 5)
                data += c.cells(x0, 0, 32, 64)
    tables['claw_pat'] = ('unsigned int', a)
    assert CLAW_BASE + len(data) <= 0x7F00
    dx, dy = [], []             # rim position relative to a gem's center, per lane
    for i in range(LANES):
        q = i % 6
        o = q if q < 3 else 5 - q
        f = lane_frame(o)
        gx, gy = project(f, 0, GEM_MID, 1)
        dx.append(round((f[0][0] - gx) * (-1 if 3 <= i < 9 else 1)))
        dy.append(round((f[0][1] - gy) * (-1 if i >= 6 else 1)))
    tables['claw_dx'] = ('signed char', dx)
    tables['claw_dy'] = ('signed char', dy)
    save('claw.bin', words(data))


# ---------------------------------------------------------------- logo
R = lambda *v: list(v)
GLYPH = {       # convex pieces on a 10 x 12 grid
    'R': [R((0, 0), (3, 0), (3, 12), (0, 12)), R((3, 0), (8, 0), (10, 2.5), (3, 2.7)),
          R((7, 2), (10, 2.5), (10, 5), (7, 5)), R((3, 4.6), (10, 4.6), (8, 7.2), (3, 7.2)),
          R((3.6, 7), (7, 7), (10, 12), (6.4, 12))],
    'I': [R((1, 0), (9, 0), (8.2, 2.7), (1.8, 2.7)), R((3.5, 2), (6.5, 2), (6.5, 10), (3.5, 10)),
          R((1.8, 9.3), (8.2, 9.3), (9, 12), (1, 12))],
    'F': [R((0, 0), (3, 0), (3, 10), (0, 12)), R((3, 0), (10, 0), (8.6, 2.7), (3, 2.7)),
          R((3, 4.9), (8.4, 4.9), (7.2, 7.4), (3, 7.4))],
    'U': [R((0, 0), (3, 0), (3, 10), (0, 10)), R((7, 0), (10, 0), (10, 10), (7, 10)),
          R((0, 9.2), (10, 9.2), (10, 10), (8, 12), (2, 12), (0, 10))],
    'L': [R((0, 0), (3, 0), (3, 12), (0, 12)), R((3, 9.3), (10, 9.3), (8.6, 12), (3, 12))],
    'A': [R((2, 0), (8, 0), (10, 2), (0, 2)), R((0, 2), (3, 2), (3, 12), (0, 12)),
          R((7, 2), (10, 2), (10, 12), (7, 12)), R((3, 2), (7, 2), (7, 2.8), (3, 2.8)),
          R((3, 5.8), (7, 5.8), (7, 8.4), (3, 8.4))],
    'H': [R((0, 0), (3, 0), (3, 12), (0, 12)), R((7, 0), (10, 0), (10, 12), (7, 12)),
          R((3, 4.6), (7, 4.6), (7, 7.3), (3, 7.3))],
    'V': [R((0, 0), (3.2, 0), (6.2, 12), (4.2, 12)), R((6.8, 0), (10, 0), (5.8, 12), (3.8, 12))],
    'E': [R((0, 0), (3, 0), (3, 12), (0, 12)), R((3, 0), (10, 0), (8.6, 2.7), (3, 2.7)),
          R((3, 4.7), (8.6, 4.7), (7.6, 7.3), (3, 7.3)), R((3, 9.3), (8.6, 9.3), (10, 12), (3, 12))],
    'S': [R((2, 0), (10, 0), (8.6, 2.7), (2.6, 2.7)), R((2, 0), (3, 2.7), (3, 5), (0, 5), (0, 2)),
          R((0, 4.6), (8, 4.6), (10, 7.2), (2, 7.2)), R((7, 7), (10, 7), (10, 10), (8, 12), (7, 9.5)),
          R((1.4, 9.3), (7.6, 9.3), (8, 12), (0, 12))],
    'T': [R((0, 0), (10, 0), (8.8, 2.8), (1.2, 2.8)), R((3.5, 2), (6.5, 2), (6.5, 10), (5, 12), (3.5, 10))],
    'O': [R((2, 0), (8, 0), (10, 2), (0, 2)), R((0, 2), (3, 2), (3, 10), (0, 10)),
          R((7, 2), (10, 2), (10, 10), (7, 10)), R((0, 10), (10, 10), (8, 12), (2, 12)),
          R((3, 2), (7, 2), (7, 2.8), (3, 2.8)), R((3, 9.2), (7, 9.2), (7, 10), (3, 10))],
    'M': [R((0, 0), (3, 0), (3, 12), (0, 12)), R((7, 0), (10, 0), (10, 12), (7, 12)),
          R((2, 0), (3, 0), (5.6, 5), (5, 8), (3, 4.6)), R((8, 0), (7, 0), (4.4, 5), (5, 8), (7, 4.6))],
}


def build_logo():
    data, rows = [], []
    # word, sprite height, top margin, glyph scale, height above the vanishing point
    for word, H, top, gx, gy, vy in (('FULL', 32, 3, 3.2, 1.95, 32), ('FATHOM', 48, 4, 3.3, 3.2, 8),
                                     ('FIVE', 32, 5, 3.2, 1.95, -32)):
        W = (len(word) * 40 + 31) & ~31
        left = (W - len(word) * 40) / 2
        c = Canvas(W, H)
        front = Canvas(W, H)

        def draw(cv, scale, ox, oy, col):
            for i, ch in enumerate(word):
                for piece in GLYPH[ch]:
                    pts = []
                    for x, y in piece:
                        X = left + i * 40 + 3.5 + x * gx - W / 2
                        Y = top + y * gy - H / 2
                        pts.append((W / 2 + X * scale + ox, H / 2 + Y * scale + oy))
                    cv.poly(pts, col)
        for k in range(9, 0, -1):           # extrude toward the vanishing point
            draw(c, 1 - k * .008, 0, vy * k * .017, 7 if k > 5 else 6)
        draw(front, 1, 0, 0, 1)
        for y in range(H):
            for x in range(W):
                if front.p[y][x]:
                    edge = any(not (0 <= x + i < W and 0 <= y + j < H) or not front.p[y + j][x + i]
                               for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                    band = min(3, max(0, int((y - top) / (gy * 3.1))))
                    c.p[y][x] = 1 if edge else 2 + band
        rows.append((CLAW_BASE + len(data)) >> 5)
        for x0 in range(0, W, 32):          # 32-wide columns: 32x32, over 32x16 if tall
            data += c.cells(x0, 0, 32, 32)
        rows.append((CLAW_BASE + len(data)) >> 5 if H > 32 else 0)
        for x0 in range(0, W if H > 32 else 0, 32):
            data += c.cells(x0, 32, 32, 16)
        assert (CLAW_BASE + len(data)) % 256 == 0
    assert CLAW_BASE + len(data) <= 0x7F00, len(data)
    tables['logo_pat'] = ('unsigned int', rows)
    tables['LOGO_WORDS'] = len(data)
    save('logo.bin', words(data))


# ---------------------------------------------------------------- colors
def grb(c):
    r, g, b = (max(0, min(7, int(v + .5))) for v in c)
    return g << 6 | r << 3 | b


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


THEMES = [      # checker A, checker B, beat line, spokes
    ((.8, .4, 4.6), (.2, .1, 1.8), (2, 5, 7), (2, 3, 7)),        # verse: indigo
    ((0, 3.4, 3.2), (0, 1, 1.6), (4, 7, 5), (0, 6, 5)),          # build: teal
    ((5, .3, 3.8), (1.8, 0, 2.2), (7, 5, 1), (7, 2, 6)),         # chorus: magenta
    ((5.6, 1.3, 0), (2, 0, .6), (7, 7, 2), (7, 4, 0)),           # solo: fire
]
SHADES = (1.0, .8, .62, .46)
RAMP_BYTES = BEAT * 14


def ramp(ca, cb, line, invert, glow=0):
    out = []
    for s in range(BEAT):
        for p in range(7):
            u = (p * 4 + s + 2) % BEAT
            # soft checker edge keeps the motion smooth between 4-frame slices
            half = min(1, max(0, .5 + (14 - abs(u - 7) - 7) / 4))
            c = mix(cb, ca, 1 - half if invert else half)
            dist = min(u, BEAT - u)
            c = mix(c, line, max(0, 1 - dist / 4.5))
            c = mix(c, (7, 7, 7), glow)
            out.append(grb(c))
    return out


def build_themes():
    for n, (a, b, line, spoke) in enumerate(THEMES):
        ws = []
        for sh in SHADES:                               # 0-7: lit facets x checker phase
            for inv in (0, 1):
                k = lambda c: tuple(v * sh for v in c)
                ws += ramp(k(a), k(b), mix(k(line), line, .4), inv)
        for inv in (0, 1):                              # 8-9: the claw's lane
            ws += ramp(mix(a, (7, 7, 3), .45), mix(b, (6, 6, 2), .32), (7, 7, 7), inv)
        for g in (.6, .35, .15, 0):                     # 10-13: hit flash, fading
            ws += ramp(mix(a, line, .6), mix(b, line, .5), (7, 7, 7), 0, g)
        for inv in (0, 1):                              # 14-15: superzapper
            ws += ramp((1, 6, 7), (2, 1, 6), (7, 7, 7), inv)
        ws += ramp((6, 0, 0), (3, 0, 0), (7, 2, 1), 0)  # 16: miss
        ws += ramp((2, 7, 2), (6, 7, 3), (7, 7, 7), 0)  # 17: sustain held
        assert len(ws) * 2 == 18 * RAMP_BYTES
        for s in range(BEAT):                           # spokes pulse on the beat
            ws.append(grb(mix(spoke, (7, 7, 7), max(0, 1 - s / 10) * .8)))
            # (offset 18 * RAMP_BYTES)
        save('theme%d.bin' % n, words(ws))


def build_palettes():
    P = lambda *c: ([0] + [grb(x) for x in c] + [0] * 16)[:16]

    def gem(c):
        w = (7, 7, 7)
        return P(w, mix(c, w, .45), c, mix(c, (0, 0, 0), .35), mix(c, (0, 0, 0), .6), mix(c, w, .72))
    s = gem((0, 6, 1)) + gem((7, 0, 0)) + gem((7, 6, 0)) + gem((0, 2, 7)) + gem((7, 3, 0))
    s += P((7, 7, 7), (5, 7, 7), (3, 6, 7), (2, 4, 6), (1, 2, 4), (6, 7, 7))        # 5 zapped
    s += P((7, 7, 4), (7, 6, 0), (6, 4, 0), (7, 7, 7), (3, 1, 0), (7, 7, 2))        # 6 claw
    s += P((7, 7, 7), (7, 7, 2), (7, 4, 0), (6, 1, 0), (3, 0, 0), (7, 7, 7))        # 7 burst
    for c in ((2, 3, 6), (0, 6, 3), (7, 5, 0), (7, 0, 5)):                          # 8-11 hub x1-x4
        s += P((7, 7, 7), mix(c, (7, 7, 7), .4), c, mix(c, (0, 0, 0), .3), mix(c, (0, 0, 0), .5),
               mix(c, (0, 0, 0), .7))
    s += P((7, 7, 7), (7, 7, 3), (7, 5, 0), (7, 2, 0), (5, 0, 2), (3, 0, 4), (1, 0, 2))     # 12 logo
    s += gem((2, 2, 2))                                                             # 13 missed gem
    save('sprites.pal', words(s))


def build_hud():
    """Nine meter tiles, 0 to 8 pixels full: color 2 is filled, color 3 is the track."""
    ws = []
    for n in range(9):
        fill = 0xFF00 >> n & 0xFF
        ws += [(fill << 8 | (~fill & 0xFF) * 0x101) if 1 <= j <= 6 else 0 for j in range(8)] + [0] * 8
    save('hud.chr', words(ws))


# ---------------------------------------------------------------- output
n1 = render_web(GAME, 'web_game', 46)
n2 = render_web(TITLE, 'web_title', 40)
build_notes(); build_tails(); build_burst(); build_hub(); build_claw(); build_logo()
assert SPR_BASE + len(spr) <= CLAW_BASE, hex(SPR_BASE + len(spr))
save('sprites.bin', words(spr))
build_themes(); build_palettes(); build_hud()
with open(os.path.join(OUT, 'tables.h'), 'w') as f:
    f.write('/* Generated by tools/build_assets.py */\n')
    for k, v in dict(BEAT=BEAT, APPROACH=APPROACH, OVERSHOOT=OVERSHOOT, LANES=LANES,
                     POS_STRIDE=APPROACH + OVERSHOOT + 1, CHR_BASE=CHR_BASE, SPR_BASE=SPR_BASE,
                     CLAW_BASE=CLAW_BASE, WEB_GAME_WORDS=n1, WEB_TITLE_WORDS=n2,
                     SPR_WORDS=len(spr), LOGO_WORDS=tables.pop('LOGO_WORDS'), RAMP_BYTES=RAMP_BYTES).items():
        f.write('#define %s %d\n' % (k, v))
    for k, (t, v) in tables.items():
        f.write('const %s %s[%d] = {\n' % (t, k, len(v)))
        for i in range(0, len(v), 16):
            f.write('\t' + ', '.join(map(str, v[i:i + 16])) + (',\n' if i + 16 < len(v) else '\n'))
        f.write('};\n')
print('sprites end', hex(SPR_BASE + len(spr)))

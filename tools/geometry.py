"""The shape of the tube, and the path notes take through it."""
import math

LANES = 12
OVERSHOOT = 15         # frames a missed note keeps flying past the rim
ZFAR = 3.4             # depth of the far end (the rim is 1)
GEM_MID = 5            # gems are centered this far above the tube wall
SCALES = [.29 + k * (1.08 - .29) / 15 for k in range(16)]     # the 16 gem sizes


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


def z_of(t):
    """Depth of a note, t = time left as a fraction of the whole trip."""
    return 1 + t * (ZFAR - 1)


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


def flight(approach):
    """Lookup tables for notes taking "approach" frames to arrive: x then y offsets from
    the center for 3 lanes (the rest are mirrored), then which gem size to draw."""
    xs, ys, size = [], [], []
    times = range(-OVERSHOOT, approach + 1)
    for lane in range(3):
        for d in times:
            x, y = project(lane_frame(lane), 0, GEM_MID, z_of(d / approach))
            xs.append(round(x))
            ys.append(round(y))
    for d in times:
        s = 1 / z_of(d / approach)
        size.append(min(range(16), key=lambda k: abs(SCALES[k] - s)))
    return bytes(xs + ys + size)

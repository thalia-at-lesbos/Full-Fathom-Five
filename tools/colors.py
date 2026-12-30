"""The tube's color themes."""

STEPS = 128             # table entries per beat; the tempo only sets how fast we walk them
NUM_RAMPS = 18


def grb(c):
    r, g, b = (max(0, min(7, int(v + .5))) for v in c)
    return g << 6 | r << 3 | b


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def ramp(ca, cb, line, invert=0, glow=0):
    """One beat's worth of tube wall: a checker of ca and cb behind a bright beat line."""
    out = []
    for i in range(STEPS):
        u = i * 28 / STEPS
        half = min(1, max(0, .5 + (14 - abs(u - 7) - 7) / 4))       # soft checker edge
        c = mix(cb, ca, 1 - half if invert else half)
        c = mix(c, line, max(0, 1 - min(u, 28 - u) / 4.5))
        out.append(grb(mix(c, (7, 7, 7), glow)))
    return out


def theme(colors):
    """All the ramps for one theme: (checker A, checker B, beat line, spokes)."""
    a, b, line, spoke = colors
    white = (7, 7, 7)
    ws = []
    for sh in (1.0, .8, .62, .46):                      # 0-7: lit facets x checker phase
        for inv in (0, 1):
            k = lambda c: tuple(v * sh for v in c)
            ws += ramp(k(a), k(b), mix(k(line), line, .4), inv)
    for inv in (0, 1):                                  # 8-9: the claw's lane
        ws += ramp(mix(a, (7, 7, 3), .45), mix(b, (6, 6, 2), .32), white, inv)
    for g in (.6, .35, .15, 0):                         # 10-13: hit flash, fading
        ws += ramp(mix(a, line, .6), mix(b, line, .5), white, 0, g)
    for inv in (0, 1):                                  # 14-15: superzapper
        ws += ramp((1, 6, 7), (2, 1, 6), white, inv)
    ws += ramp((6, 0, 0), (3, 0, 0), (7, 2, 1))         # 16: miss
    ws += ramp((2, 7, 2), (6, 7, 3), white)             # 17: sustain held
    assert len(ws) == NUM_RAMPS * STEPS
    for i in range(STEPS):                              # spokes pulse on the beat
        ws.append(grb(mix(spoke, white, max(0, 1 - i / 46) * .8)))
    return ws

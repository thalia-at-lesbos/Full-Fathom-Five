"""Timing and tube-color code shared by build_assets.py and build_songs.py."""

# Frames per sixteenth note, one entry per supported tempo: 128 BPM and 112 BPM.
# To add a tempo, append it here (8 is the slowest whose colors fit in one bank).
TEMPI = (7, 8)
beat = lambda row: row * 4          # frames per beat
approach = lambda row: row * 16     # frames a note takes from the far end to the rim
SLICES = 7                          # depth slices per beat in the tube's tiles
NUM_RAMPS = 18


def grb(c):
    r, g, b = (max(0, min(7, int(v + .5))) for v in c)
    return g << 6 | r << 3 | b


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def ramp(beat_frames, ca, cb, line, invert, glow=0):
    """Colors of the 7 depth slices at every frame of a beat."""
    out = []
    for s in range(beat_frames):
        for p in range(SLICES):
            u = (p * 4 + 2 + s * 28 / beat_frames) % 28       # position in a beat, out of 28
            # soft checker edge keeps the motion smooth between slices
            half = min(1, max(0, .5 + (14 - abs(u - 7) - 7) / 4))
            c = mix(cb, ca, 1 - half if invert else half)
            dist = min(u, 28 - u)
            c = mix(c, line, max(0, 1 - dist / 4.5))
            c = mix(c, (7, 7, 7), glow)
            out.append(grb(c))
    return out


def theme(row, colors):
    """All the ramps for one theme: (checker A, checker B, beat line, spokes)."""
    a, b, line, spoke = colors
    n = beat(row)
    ws = []
    for sh in (1.0, .8, .62, .46):                      # 0-7: lit facets x checker phase
        for inv in (0, 1):
            k = lambda c: tuple(v * sh for v in c)
            ws += ramp(n, k(a), k(b), mix(k(line), line, .4), inv)
    for inv in (0, 1):                                  # 8-9: the claw's lane
        ws += ramp(n, mix(a, (7, 7, 3), .45), mix(b, (6, 6, 2), .32), (7, 7, 7), inv)
    for g in (.6, .35, .15, 0):                         # 10-13: hit flash, fading
        ws += ramp(n, mix(a, line, .6), mix(b, line, .5), (7, 7, 7), 0, g)
    for inv in (0, 1):                                  # 14-15: superzapper
        ws += ramp(n, (1, 6, 7), (2, 1, 6), (7, 7, 7), inv)
    ws += ramp(n, (6, 0, 0), (3, 0, 0), (7, 2, 1), 0)   # 16: miss
    ws += ramp(n, (2, 7, 2), (6, 7, 3), (7, 7, 7), 0)   # 17: sustain held
    assert len(ws) == NUM_RAMPS * n * SLICES
    for s in range(n):                                  # spokes pulse on the beat
        ws.append(grb(mix(spoke, (7, 7, 7), max(0, 1 - s / 10) * .8)))
    assert len(ws) * 2 <= 8192, 'themes must fit in one 8 KB bank'
    return ws

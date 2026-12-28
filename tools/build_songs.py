#!/usr/bin/env python3
"""Compiles the song into patterns, instruments and a note chart.

Usage: build_songs.py OUTDIR

songs.bin:  256-byte header, then patterns (32 bytes: 16 x note, instrument), then tables.
  header per song (8 bytes): bars, loop, order offset, theme offset, chart offset
Chart entries: time in frames (u16), lane, sustain length in rows. Ends with 0xFFFF.
"""
import math, os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'songs'))
import arena

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
ROW = 7
LANES = 12
NAMES = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
OFF = 1


def midi(n):
    v = NAMES[n[0]] + (n[1] == '#')
    return v + 12 * (int(n[-1]) + 1)


# ---- waveforms -------------------------------------------------------------
def wave(fn, clip=1.0):
    v = [fn(i / 32) for i in range(32)]
    v = [math.tanh(x * clip) for x in v]
    lo, hi = min(v), max(v)
    return [round((x - lo) / (hi - lo) * 31) for x in v]


saw = lambda t: 1 - 2 * (t % 1)
sin = lambda t: math.sin(math.tau * t)
WAVES = [
    # A distorted power chord in one channel: root, fifth and octave clipped together.
    # It holds 2 cycles of the root, so it is played an octave down.
    wave(lambda t: saw(2 * t) + .8 * saw(3 * t + .1) + .5 * saw(4 * t + .3), 1.6),
    wave(lambda t: saw(t) + .5 * saw(2 * t + .2) + .4 * sin(3 * t), 1.8),       # 1 lead
    wave(lambda t: sin(t) + .45 * saw(t) + .25 * sin(2 * t), 1.1),              # 2 bass
    wave(sin),                                                                  # 3 drum body
    wave(lambda t: sin(t) + .5 * sin(2 * t) + .3 * sin(4 * t)),                 # 4 clean/organ
]


def env(points):
    """Piecewise-linear 32-step volume envelope; the last value holds."""
    out = []
    for i in range(32):
        for (x0, y0), (x1, y1) in zip(points, points[1:] + [(99, points[-1][1])]):
            if x0 <= i <= x1:
                out.append(round(y0 + (y1 - y0) * (i - x0) / (x1 - x0)))
                break
    return out


ENVS = [
    env([(0, 31), (4, 29), (31, 25)]),              # 0 sustained guitar
    env([(0, 27), (3, 23), (6, 14), (9, 0)]),       # 1 palm mute
    env([(0, 30), (8, 27), (31, 24)]),              # 2 bass
    env([(0, 24), (6, 19), (20, 10), (31, 0)]),     # 3 clean pluck
    env([(0, 18), (4, 21), (31, 20)]),              # 4 organ
    env([(0, 31), (5, 29), (10, 16), (14, 0)]),     # 5 kick
    env([(0, 31), (3, 28), (9, 17), (14, 0)]),      # 6 snare
    env([(0, 20), (2, 12), (4, 0)]),                # 7 closed hat
    env([(0, 21), (6, 15), (12, 0)]),               # 8 open hat
    env([(0, 28), (10, 20), (31, 0)]),              # 9 crash
    env([(0, 27), (6, 24), (31, 21)]),              # 10 harmony lead
    env([(0, 22), (2, 15), (7, 0)]),                # 11 ride
]
# name: wave, envelope, frames per envelope step, period slide per frame, vibrato,
#       noise frequency (255 = tone only), frame the noise starts, stereo balance
INS = [
    ('none',    0, 0, 1, 0, 0, 255, 0, 0xFF),
    ('chord',   0, 0, 2, 0, 0, 255, 0, 0xFE),
    ('mute',    0, 1, 1, 0, 0, 255, 0, 0xBF),
    ('lead',    1, 0, 2, 0, 1, 255, 0, 0xFF),
    ('lead2',   1, 10, 2, 0, 1, 255, 0, 0x9E),
    ('bass',    2, 2, 2, 0, 0, 255, 0, 0xFF),
    ('clean',   4, 3, 1, 0, 0, 255, 0, 0xAF),
    ('organ',   4, 4, 2, 0, 1, 255, 0, 0xEE),
    ('kick',    3, 5, 1, 90, 0, 255, 0, 0xFF),
    ('snare',   3, 6, 1, 60, 0, 22, 2, 0xFF),
    ('tom',     3, 6, 1, 28, 0, 255, 0, 0xFF),
    ('hat',     3, 7, 1, 0, 0, 31, 0, 0xCE),
    ('open',    3, 8, 1, 0, 0, 31, 0, 0xCE),
    ('crash',   3, 9, 2, 0, 0, 28, 0, 0xEC),
    ('ride',    3, 11, 1, 0, 0, 30, 0, 0xEB),
    ('clank',   3, 7, 1, 0, 0, 12, 0, 0xFF),        # sound effect: missed strum
    ('zap',     1, 8, 2, 24, 0, 255, 0, 0xFF),      # sound effect: superzapper
]
IDX = {i[0]: n for n, i in enumerate(INS)}
DRUM = {'K': (57, 'kick'), 'S': (62, 'snare'), 'T': (60, 'tom'), 't': (54, 'tom')}
CYM = {'h': (60, 'hat'), 'o': (60, 'open'), 'C': (60, 'crash'), 'r': (60, 'ride')}
G_MAJOR = [0, 2, 4, 6, 7, 9, 11]


def parse(bar):
    """-> [(row, midi or None, length)]"""
    out, row = [], 0
    for tok in (bar or '-:16').split():
        n, l = tok.split(':')
        out.append((row, None if n == '-' else midi(n), int(l)))
        row += int(l)
    assert row == 16, bar
    return out


def third_below(m):
    k = 0
    while k < 2:
        m -= 1
        k += m % 12 in G_MAJOR
    return m


def tonal(bar, ins):
    pat = [(0, 0)] * 16
    for row, m, l in parse(bar):
        # the chord wave holds two cycles, so it is played an octave down
        shift = -12 if ins in ('chord', 'mute') else 0
        pat[row] = (OFF, 0) if m is None else (m + shift, IDX[ins])
    return pat


def hits(bar, table):
    assert len(bar) == 16, bar
    return [(0, 0) if c == '.' else (table[c][0], IDX[table[c][1]]) for c in bar]


patterns = {}


def pattern(p):
    return patterns.setdefault(tuple(p), len(patterns))


def compile_song(song):
    order, themes, events, bar_no = [], [], [], 0
    for s in song['sections']:
        n = len(s.gtr)
        at = lambda part, i: part[i] if part and i < len(part) else None
        lead_rows = [(0, 0)] * (n * 16)
        for i in range(n):
            for r, m, l in parse(s.gtr[i]):
                lead_rows[i * 16 + r] = (m or 0, l)
        for i in range(n):
            gtr = tonal(s.gtr[i], s.gtr_ins)
            if s.lead == 'harmony':
                lead = [(third_below(m), IDX[s.lead_ins]) if m > OFF else (m, 0) for m, _ in gtr]
            elif s.lead == 'echo':          # the solo repeated 3 rows later, softer
                src = [lead_rows[i * 16 + r - 3] if i * 16 + r >= 3 else (0, 0) for r in range(16)]
                lead = [(m, IDX['clean']) if m else (0, 0) for m, _ in src]
            else:
                lead = tonal(at(s.lead, i), s.lead_ins)
            chans = [gtr, lead, tonal(at(s.rhythm, i), s.rhythm_ins), tonal(at(s.bass, i), 'bass'),
                     hits(s.kick[i], DRUM), hits(s.hats[i], CYM)]
            order += [pattern(c) for c in chans]
            themes.append(s.theme)
            for r, m, l in parse(s.gtr[i]):
                if m:
                    events.append((bar_no * 16 + r, m, l, s))
            bar_no += 1
    return order, themes, chart(events) if song['chart'] else []


def chart(events):
    """Turn the guitar part into lanes: the melody's contour steers around the tube.

    Never closer than an eighth note, and never farther than the claw can travel."""
    out, lane, last_row, last_m, sec = [], 3, -99, None, None
    for row, m, l, s in events:
        gap = row - last_row
        if gap < 2:
            continue
        reach = 1 if gap <= 2 else 2 if gap <= 5 else 3
        if s is not sec and s.lanes and not s.lanes[0] <= lane <= s.lanes[1]:
            # walk home from wherever the solo ended, by the short way round
            step = min(reach, 3)
            lane = (lane + (step if lane > 8 else -step)) % LANES
        elif last_m is not None and m != last_m:
            step = min(reach, 1 + (abs(m - last_m) > 3) + (abs(m - last_m) > 6))
            d = -step if m > last_m else step       # higher pitch = counterclockwise
            if s.lanes:
                lo, hi = s.lanes
                if not lo <= lane + d <= hi:        # bounce off the ends of the playfield
                    d = -d
                lane += d
            else:                                   # solo: keep circling the whole tube
                lane = (lane + (-step if row // 64 % 2 else step)) % LANES
        out.append((row * ROW, lane, l if l >= 6 else 0))
        last_row, last_m, sec = row, m, s
    return out


compiled = [compile_song(s) for s in arena.SONGS]
assert len(patterns) < 256
blob = bytearray(256)
for p in patterns:
    for n, i in p:
        blob += bytes((n, i))
for k, (song, (order, themes, ch)) in enumerate(zip(arena.SONGS, compiled)):
    o = len(blob); blob += bytes(order)
    t = len(blob); blob += bytes(themes)
    c = len(blob)
    for time, lane, l in ch:
        blob += struct.pack('<HBB', time, lane, l)
    blob += b'\xff\xff\0\0'
    blob[k * 8:k * 8 + 8] = struct.pack('<BBHHH', len(themes), song['loop'], o, t, c)
    print(song['name'], len(themes), 'bars,', len(ch), 'notes,', sum(1 for x in ch if x[2]), 'sustains')
assert len(blob) <= 8192, len(blob)
open(os.path.join(OUT, 'songs.bin'), 'wb').write(blob)
print('patterns', len(patterns), 'bytes', len(blob))

per = [0] * 24 + [min(4095, round(3579545 / 32 / (440 * 2 ** ((m - 69) / 12)))) for m in range(24, 100)]
with open(os.path.join(OUT, 'music.h'), 'w') as f:
    f.write('/* Generated by tools/build_songs.py */\n#define ROW_FRAMES %d\n' % ROW)
    for i in INS:
        f.write('#define INS_%s %d\n' % (i[0].upper(), IDX[i[0]]))

    def arr(t, n, v):
        f.write('const %s %s[%d] = {\n' % (t, n, len(v)))
        for i in range(0, len(v), 16):
            f.write('\t' + ', '.join(map(str, v[i:i + 16])) + (',\n' if i + 16 < len(v) else '\n'))
        f.write('};\n')
    arr('unsigned int', 'mus_period', per)
    arr('unsigned char', 'mus_wave', sum(WAVES, []))
    arr('unsigned char', 'mus_env', sum(ENVS, []))
    for n, name in enumerate(['wave', 'env', 'speed', 'slide', 'vib', 'noise', 'nstart', 'pan'], 1):
        arr('unsigned char', 'ins_' + name, [i[n] for i in INS])

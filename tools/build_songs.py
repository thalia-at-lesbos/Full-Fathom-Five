#!/usr/bin/env python3
"""Compiles the songs into patterns, instruments, color themes and note charts.

Usage: build_songs.py OUTDIR

songN.bin (0 is the title music): an 80-byte header, then patterns (32 bytes: 16 x note,
instrument), then the order, theme and chart tables. The header is
  0 bars, 1 loops, 2 order, 4 themes, 6 chart (offsets), 8 frames in even and 9 in odd rows,
  10 level, 11 preview start bar, 12 preview end bar, 13 theme set, 14 flight table offset,
  16 length, 24 name, 48 style
Chart entries: time in frames (u16), lane, sustain length in rows. Ends with 0xFFFF.
"""
import math, os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'songs'))
import colors, geometry
from setlist import SONGS, TITLE

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
HEADER = 80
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
    wave(lambda t: 1 if t < .25 else -.33, .8),                                 # 5 synth: thin pulse
    # an airy fifth in one channel, played an octave down like the power chord
    wave(lambda t: sin(2 * t) + .7 * sin(3 * t) + .35 * sin(4 * t)),            # 6 pad
    wave(lambda t: 1 if t < .5 else -1),                                        # 7 pluck: square
    wave(lambda t: saw(t) + .6 * sin(t), .9),                                   # 8 synth bass
    wave(lambda t: sin(t) + .3 * sin(2 * t) + .14 * sin(7 * t)),                # 9 electric piano
    wave(lambda t: saw(t) + .7 * saw(2 * t) + .3 * saw(3 * t), 1.2),            # 10 brass
    wave(lambda t: 1 if t < .14 else -.2, .8),                                  # 11 clavinet
    wave(lambda t: saw(t) + .3 * sin(2 * t), .6),                               # 12 strings
    wave(lambda t: sin(t) + .28 * sin(4 * t)),                                  # 13 kalimba
    wave(lambda t: saw(t) + .8 * (1 if t < .3 else -.4), 1.3),                  # 14 slap bass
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
    env([(0, 31), (6, 27), (31, 22)]),              # 12 synth lead
    env([(0, 4), (6, 12), (14, 24), (31, 24)]),     # 13 pumping pad
    env([(0, 21), (3, 15), (12, 0)]),               # 14 pluck
    env([(0, 31), (6, 27), (14, 20), (31, 12)]),    # 15 synth bass
    env([(0, 28), (1, 12), (2, 29), (6, 17), (13, 0)]),     # 16 clap
    env([(0, 29), (8, 22), (24, 8), (31, 0)]),      # 17 electric piano
    env([(0, 26), (3, 20), (7, 0)]),                # 18 stab
    env([(0, 16), (3, 31), (10, 27), (31, 22)]),    # 19 brass
    env([(0, 10), (6, 24), (14, 28), (31, 26)]),    # 20 strings
    env([(0, 31), (3, 24), (10, 12), (16, 0)]),     # 21 clavinet
    env([(0, 31), (4, 22), (16, 6), (22, 0)]),      # 22 kalimba
    env([(0, 30), (4, 18), (12, 12), (31, 0)]),     # 23 dub chord
    env([(0, 19), (4, 11), (12, 6), (24, 0)]),      # 24 dub echo
    env([(0, 16), (3, 8), (6, 0)]),                 # 25 ghost snare
    env([(0, 11), (2, 13), (4, 0)]),                # 26 shaker
    env([(0, 27), (31, 25)]),                       # 27 sub bass
    env([(0, 27), (3, 0)]),                         # 28 rim shot
    env([(0, 29), (5, 16), (12, 0)]),               # 29 conga
    env([(0, 23), (4, 13), (10, 0)]),               # 30 cowbell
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
    ('synth',   5, 12, 2, 0, 1, 255, 0, 0xFF),
    ('synth2',  5, 10, 2, 0, 1, 255, 0, 0x9E),
    ('pump',    6, 13, 1, 0, 0, 255, 0, 0xFE),
    ('pluck',   7, 14, 1, 0, 0, 255, 0, 0x9D),
    ('sbass',   8, 15, 1, 0, 0, 255, 0, 0xFF),
    ('clap',    3, 16, 1, 0, 0, 25, 0, 0xFF),
    ('epiano',  9, 17, 1, 0, 0, 255, 0, 0xFE),
    ('stab',    6, 18, 1, 0, 0, 255, 0, 0xEF),
    ('brass',  10, 19, 1, 0, 1, 255, 0, 0xFF),
    ('strings', 12, 20, 1, 0, 1, 255, 0, 0xEF),
    ('clav',   11, 21, 1, 0, 0, 255, 0, 0xFF),
    ('kalimba', 13, 22, 1, 0, 0, 255, 0, 0xFE),
    ('jangle',  5, 17, 1, 0, 0, 255, 0, 0xFE),
    ('dub',     6, 23, 1, 0, 0, 255, 0, 0xFF),
    ('dubecho', 6, 24, 1, 0, 0, 255, 0, 0x7D),
    ('sub',     3, 27, 2, 0, 0, 255, 0, 0xFF),
    ('slap',   14, 15, 1, 0, 0, 255, 0, 0xFF),
    ('ghost',   3, 25, 1, 0, 0, 20, 0, 0xFF),
    ('shaker',  3, 26, 1, 0, 0, 30, 0, 0xCE),
    ('rim',     7, 28, 1, 0, 0, 255, 0, 0xEF),
    ('conga',   3, 29, 1, 5, 0, 255, 0, 0xFD),
    ('bell',    7, 30, 1, 0, 0, 255, 0, 0xDF),
]
OCTAVE_DOWN = ('chord', 'mute', 'pump', 'stab', 'dub', 'dubecho')         # waves that hold two cycles of the root
IDX = {i[0]: n for n, i in enumerate(INS)}
DRUM = {'K': (57, 'kick'), 'S': (62, 'snare'), 'T': (60, 'tom'), 't': (54, 'tom'), 's': (60, 'ghost'),
        'R': (88, 'rim'), 'H': (67, 'conga'), 'L': (60, 'conga'), 'B': (80, 'bell')}
CYM = {'h': (60, 'hat'), 'o': (60, 'open'), 'C': (60, 'crash'), 'r': (60, 'ride'), 'P': (60, 'clap'), 'x': (60, 'shaker')}


def parse(bar):
    """-> [(row, midi or None, length)]"""
    out, row = [], 0
    for tok in (bar or '-:16').split():
        n, l = tok.split(':')
        out.append((row, None if n == '-' else midi(n), int(l)))
        row += int(l)
    assert row == 16, bar
    return out


def third_below(m, scale):
    k = 0
    while k < 2:
        m -= 1
        k += m % 12 in scale
    return m


def tonal(bar, ins):
    pat = [(0, 0)] * 16
    for row, m, l in parse(bar):
        shift = -12 if ins in OCTAVE_DOWN else 0
        pat[row] = (OFF, 0) if m is None else (m + shift, IDX[ins])
    return pat


def hits(bar, table):
    assert len(bar) == 16, bar
    return [(0, 0) if c == '.' else (table[c][0], IDX[table[c][1]]) for c in bar]


def pattern(p, patterns):
    return patterns.setdefault(tuple(p), len(patterns))


def compile_song(song):
    patterns = {}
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
                lead = [(third_below(m, song['scale']), IDX[s.lead_ins]) if m > OFF else (m, 0) for m, _ in gtr]
            elif s.lead == 'echo':          # the solo repeated 3 rows later, softer
                src = [lead_rows[i * 16 + r - 3] if i * 16 + r >= 3 else (0, 0) for r in range(16)]
                down = 12 if s.lead_ins in OCTAVE_DOWN else 0
                lead = [(m - down, IDX[s.lead_ins]) if m else (0, 0) for m, _ in src]
            else:
                lead = tonal(at(s.lead, i), s.lead_ins)
            chans = [gtr, lead, tonal(at(s.rhythm, i), s.rhythm_ins), tonal(at(s.bass, i), s.bass_ins or ('sbass' if s.gtr_ins == 'synth' else 'bass')),
                     hits(s.kick[i], DRUM), hits(s.hats[i], CYM)]
            order += [pattern(c, patterns) for c in chans]
            themes.append(s.theme)
            for r, m, l in parse(s.gtr[i]):
                if m:
                    events.append((bar_no * 16 + r, m, l, s))
            bar_no += 1
    return patterns, order, themes, chart(events, song)


def chart(events, song):
    """Turn the player's part into lanes: the melody's contour steers around the tube.

    Never farther than the claw can travel in time, and never closer than song['gap'] rows
    (an eighth note unless the song says otherwise)."""
    even, odd = song['row']
    out, lane, last_row, last_m = [], 3, -99, None
    for row, m, l, s in events:
        gap = row - last_row
        if gap < song.get('gap', 2):
            continue
        reach = 0 if gap < 2 else 1 if gap == 2 else 2 if gap <= 5 else 3
        if s.lanes and not s.lanes[0] <= lane <= s.lanes[1]:
            # walk home from wherever the solo ended, by the short way round
            lane = (lane + (reach if lane > 8 else -reach)) % LANES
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
        time = row // 2 * (even + odd) + row % 2 * even
        out.append((time, lane, l if l >= 6 else 0))
        last_row, last_m = row, m
    assert all(0 <= lane < LANES for _, lane, _ in out)
    return out


def pack(song, number, theme_set):
    assert 10 <= sum(song['row']) <= 19, 'the flight table in src/game.c would overflow'
    patterns, order, themes, ch = compile_song(song)
    assert len(patterns) < 256
    blob = bytearray(HEADER)
    for p in patterns:
        for n, i in p:
            blob += bytes((n, i))
    if number == 0:
        ch = []
    o = len(blob); blob += bytes(order)
    t = len(blob); blob += bytes(themes)
    c = len(blob)
    for time, lane, l in ch:
        blob += struct.pack('<HBB', time, lane, l)
    blob += b'\xff\xff\0\0'
    path = len(blob); blob += geometry.flight(sum(song['row']) * 8)
    first = 0
    for s in song['sections']:
        if s.name == song['preview']:
            break
        first += len(s.gtr)
    secs = round(len(themes) * 8 * sum(song['row']) / 59.82)
    name, style = song['name'].center(16).rstrip(), song['style'].center(16).rstrip()
    assert len(name) <= 16 and len(style) <= 16, 'names and styles: 16 characters at most'
    blob[:HEADER] = struct.pack('<BBHHHBBBBBBH8s24s24s8x', len(themes), number == 0, o, t, c,
                                song['row'][0], song['row'][1], song['level'],
                                first, first + len(s.gtr), theme_set, path,
                                b'%d:%02d' % divmod(secs, 60), name.encode(), style.encode())
    assert len(blob) <= 8192, '%s is too big: %d bytes' % (song['name'], len(blob))
    open(os.path.join(OUT, 'song%d.bin' % number), 'wb').write(blob)
    print('%s: %d bars, %d notes, %d sustains, %d bytes' % (
        song['name'], len(themes), len(ch), sum(1 for x in ch if x[2]), len(blob)))


assert 1 <= len(SONGS) <= LANES
theme_sets = []                 # songs with the same colors share a set
for number, song in enumerate([TITLE] + SONGS):
    key = song['themes']
    if key not in theme_sets:
        theme_sets.append(key)
        for t, c in enumerate(key):
            ws = colors.theme(c)
            with open(os.path.join(OUT, 'theme%d_%d.bin' % (len(theme_sets) - 1, t)), 'wb') as f:
                f.write(struct.pack('<%dH' % len(ws), *ws))
    pack(song, number, theme_sets.index(key))

# Everything the game needs to find the songs, so adding one means editing only setlist.py
with open(os.path.join(OUT, 'songs.h'), 'w') as f:
    n, m = len(SONGS) + 1, len(theme_sets) * 4
    f.write('/* Generated by tools/build_songs.py */\n#define NUM_SONGS %d\n' % len(SONGS))
    for i in range(n):
        f.write('#incbin(song%d, "gen/song%d.bin");\n' % (i, i))
    for i in range(m):
        f.write('#incbin(theme%d_%d, "gen/theme%d_%d.bin");\n' % ((i // 4, i % 4) * 2))
    f.write('unsigned char song_bank[%d], theme_bank[%d];\nunsigned int song_addr[%d], theme_addr[%d];\n'
            % (n, m, n, m))
    f.write('void songs_init(void)\n{\n')
    for i in range(n):
        f.write('\tsong_bank[%d] = BANK(song%d); song_addr[%d] = (unsigned int) song%d;\n' % (i, i, i, i))
    for i in range(m):
        t = 'theme%d_%d' % (i // 4, i % 4)
        f.write('\ttheme_bank[%d] = BANK(%s); theme_addr[%d] = (unsigned int) %s;\n' % (i, t, i, t))
    f.write('}\n')

per = [0] * 24 + [min(4095, round(3579545 / 32 / (440 * 2 ** ((m - 69) / 12)))) for m in range(24, 100)]
with open(os.path.join(OUT, 'music.h'), 'w') as f:
    f.write('/* Generated by tools/build_songs.py */\n')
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

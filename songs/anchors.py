"""Anchors Up: fast arena rock. 138 BPM, A major."""
from section import eighths, over, part, push

ROW = (7, 6)
SCALE = [1, 2, 4, 6, 8, 9, 11]
THEMES = [
    ((5, .4, .4), (1.6, 0, .4), (7, 6, 3), (7, 3, 2)),          # red
    ((4.6, 2.4, 0), (1.4, .4, 0), (7, 7, 5), (7, 5, 1)),        # amber
    ((.4, 1.6, 6), (3, .2, .6), (7, 7, 7), (4, 5, 7)),          # blue and red
    ((5, 4, .6), (.6, .6, 2.4), (7, 7, 7), (7, 7, 3)),          # gold
]
CH = ['A C# E', 'E G# B', 'F# A C#', 'D F# A']

RIFF = ['A3:2 A3:2 A3:4 E4:4 D4:4', 'A3:2 A3:2 A3:4 D4:4 C#4:4',
        'F#3:2 F#3:2 F#3:4 A3:4 E3:4', 'D3:4 D3:4 E3:8']
VERSE = ['A3:4 -:4 A3:2 B3:2 C#4:4', 'E3:4 -:4 E3:2 F#3:2 G#3:4',
         'F#3:4 -:4 F#3:2 G#3:2 A3:4', 'D3:4 D3:4 E3:4 E3:4']
SING = ['E5:6 C#5:2 A4:4 C#5:4', 'B4:6 C#5:2 B4:4 G#4:4', 'A4:4 C#5:4 F#5:6 E5:2', 'D5:4 E5:4 F#5:8',
        'A5:6 G#5:2 E5:4 C#5:4', 'B4:4 E5:4 G#5:4 E5:4', 'F#5:4 E5:4 C#5:4 A4:4', 'B4:4 D5:4 E5:8']
SOLO = ['A4:2 C#5:2 E5:2 A5:4 G#5:2 E5:2 C#5:2', 'E5:2 G#5:2 B5:4 A5:2 G#5:2 E5:4',
        'F#5:2 A5:2 C#6:4 B5:2 A5:2 F#5:4', 'D6:4 C#6:4 B5:4 G#5:4',
        'A5:1 E5:1 C#5:2 A5:1 E5:1 C#5:2 A5:2 B5:2 C#6:4', 'B5:1 G#5:1 E5:2 B5:1 G#5:1 E5:2 G#5:4 B5:4',
        'C#6:2 B5:2 A5:2 F#5:2 A5:4 C#6:4', 'D6:4 C#6:2 B5:2 E6:8']

ROOTS = [c.split()[0] for c in CH]
CHUG = [eighths(r + '3') for r in ROOTS]
WALL = [push(r + '3') for r in ROOTS]
BASS = [eighths(r + '2') for r in ROOTS]
RING = over('{1}4:8 {2}4:8', CH)
STOMP, ROCK = 'K.K.S...K.K.S...', ['K...S...K.K.S...', 'K...S..KK.K.S.K.']
FILL, H, R = 'S.S.TTTTt.t.S.S.', 'h.h.h.h.h.h.h.h.', 'r.r.r.r.r.r.r.r.'

SECTIONS = [
    part('intro', 0, RIFF, 'chord', None, None, None, None, None, None, STOMP, 'P...P...P...P...'),
    part('verse', 0, VERSE * 2, 'chord', None, None, CHUG, 'mute', BASS, 'bass', ROCK, H, fill=FILL),
    part('build', 1, RIFF, 'chord', RING, 'organ', CHUG, 'mute', BASS, 'bass', STOMP, H, fill=FILL),
    part('chorus', 2, SING, 'lead', 'harmony', 'lead2', WALL, 'chord', BASS, 'bass', ROCK, R, fill=FILL),
    part('riff2', 0, RIFF, 'chord', None, None, CHUG, 'mute', BASS, 'bass', ROCK, H),
    part('solo', 3, SOLO, 'lead', 'echo', 'clean', WALL, 'chord', BASS, 'bass', ROCK, R,
         lanes=None, fill=FILL),
    part('chorus2', 2, SING, 'lead', 'harmony', 'lead2', WALL, 'chord', BASS, 'bass', ROCK, R, fill=FILL),
    part('outro', 0, RIFF[:3] + ['A3:16'], 'chord', None, None, CHUG[:3] + ['A3:16'], 'chord',
         BASS[:3] + ['A2:16'], 'bass', ROCK, H, fill='K...............'),
]

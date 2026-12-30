"""Marea Alta: reggaeton. 94 BPM, A minor, over a dembow beat."""
from section import over, part

ROW = (10, 9)
SCALE = [0, 2, 4, 5, 7, 9, 11]
THEMES = [
    ((3.6, 0, 4.4), (.2, .8, 1.6), (2, 7, 5), (6, 1, 7)),       # ultraviolet
    ((0, 3.2, 4.4), (.6, 0, 1.6), (7, 3, 6), (0, 6, 7)),        # aqua
    ((6.2, .4, 3), (.2, 1.6, 2.6), (7, 7, 2), (7, 2, 5)),       # hot pink
    ((1, 4.6, 2.4), (1.6, 0, 2), (7, 7, 4), (2, 7, 4)),         # lime
]
CH = ['A C E', 'F A C', 'C E G', 'G B D']

VERSE = ['E5:3 E5:3 D5:2 C5:3 A4:3 C5:2', 'F5:3 F5:3 E5:2 C5:3 A4:3 C5:2',
         'E5:3 G5:3 E5:2 C5:3 D5:3 E5:2', 'D5:3 B4:3 G4:2 B4:8']
HOOK = ['A5:3 A5:3 G5:2 E5:4 C5:4', 'A5:3 F5:3 C5:2 F5:8',
        'G5:3 G5:3 E5:2 C5:4 E5:4', 'D5:3 E5:3 D5:2 B4:4 G4:4',
        'A5:3 A5:3 G5:2 E5:4 A5:4', 'C6:3 A5:3 F5:2 A5:8',
        'G5:3 E5:3 G5:2 C6:4 G5:4', 'B5:3 A5:3 G5:2 D5:8']
BREAK = ['A4:2 C5:2 E5:2 A5:2 E5:2 C5:2 A4:4', 'F4:2 A4:2 C5:2 F5:2 C5:2 A4:2 F4:4',
         'G4:2 C5:2 E5:2 G5:2 E5:2 C5:2 G4:4', 'B4:2 D5:2 G5:4 B5:8']

PADS = over('{0}3:3 {0}3:3 {0}3:2 {0}3:3 {0}3:3 {0}3:2', CH)
BASS = over('{0}2:3 {0}2:3 {2}2:2 {0}2:6 -:2', CH)
SPARK = over('-:2 {2}5:2 -:2 {1}5:2 -:2 {2}5:2 -:2 {0}5:2', CH)
DEMBOW, SKANK = 'K..SK.S.K..SK.S.', ['K..SK.S.K..SK.S.', 'K..SK.S.K..SK.SS']
H, X = 'h.h.h.h.h.h.h.h.', 'x.xxx.xxx.xxx.xo'

SECTIONS = [
    part('intro', 0, VERSE, 'kalimba', None, None, PADS, 'stab', None, None, '...R..R....R..R.', X),
    part('verse', 0, VERSE * 2, 'kalimba', None, None, PADS, 'stab', BASS, 'sub', DEMBOW, H),
    part('chorus', 2, HOOK, 'synth', SPARK, 'pluck', PADS, 'stab', BASS, 'sub', SKANK, X,
         fill='K..SK.S.S.S.SSSS'),
    part('break', 1, BREAK, 'epiano', 'echo', 'pluck', None, None, over('{0}2:16', CH), 'sub',
         'K...K...K...K...', X, lanes=None),
    part('chorus2', 3, HOOK, 'synth', 'harmony', 'synth2', PADS, 'stab', BASS, 'sub', SKANK, X),
    part('outro', 0, VERSE[:3] + ['A4:16'], 'kalimba', None, None, PADS[:3] + ['A3:16'], 'stab',
         BASS[:3] + ['A2:16'], 'sub', DEMBOW, H, fill='K...............'),
]

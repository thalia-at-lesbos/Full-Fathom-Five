"""Low Tide: deep house. 120 BPM with a light swing, D minor."""
from section import over, part

ROW = (8, 7)
SCALE = [0, 2, 4, 5, 7, 9, 10]
THEMES = [
    ((0, 1.6, 3), (.2, .4, 1.2), (6, 4, 2), (1, 4, 5)),         # deep teal, amber ring
    ((1.6, .6, 3.4), (.3, .1, 1.2), (3, 6, 6), (4, 3, 7)),      # dusk
    ((4.4, 1.6, 1.2), (.6, .5, 2.2), (7, 6, 3), (7, 4, 2)),     # sunset
    ((.2, 3, 2.4), (.2, .6, 1.2), (6, 7, 5), (2, 6, 5)),        # shallows
]
CH = ['D F A', 'A# D F', 'G A# D', 'A C E']

INTRO = ['D5:4 -:4 A4:4 -:4', 'D5:4 -:4 A#4:4 -:4', 'D5:4 -:4 G4:4 -:4', 'E5:4 -:4 A4:8']
KEYS = ['D5:3 F5:3 A5:4 -:2 F5:4', 'D5:3 F5:3 A#5:4 -:2 A5:4',
        'G4:3 A#4:3 D5:4 -:2 F5:4', 'E5:3 C5:3 A4:6 -:4']
HOOK = ['A5:4 F5:2 D5:4 C5:2 D5:4', 'A#4:4 D5:2 F5:6 D5:4',
        'G5:4 F5:2 D5:4 A#4:2 D5:4', 'C5:6 E5:2 A5:8',
        'A5:4 F5:2 D5:4 C5:2 D5:4', 'F5:4 A#5:2 A5:4 F5:2 D5:4',
        'G5:4 A5:2 A#5:4 A5:2 G5:4', 'E5:6 C5:2 A4:8']
DRIFT = ['F5:8 D5:8', 'F5:8 A#4:8', 'D5:6 F5:2 G5:8', 'E5:16']

STABS = over('-:2 {0}3:2 -:4 -:2 {0}3:2 -:2 {0}3:2', CH)
RIPPLE = over('-:4 {2}4:2 {1}5:2 -:4 {1}5:2 {2}4:2', CH)
BASS = over('{0}2:3 -:1 {0}2:2 {0}3:2 -:2 {0}2:2 {2}2:2 {0}2:2', CH)
LONG = over('{0}2:12 {0}2:4', CH)
FOUR, OFFS, GROOVE = 'K...K...K...K...', 'x.o.x.o.x.o.x.o.', 'x.o.P.ox..o.P.o.'

SECTIONS = [
    part('intro', 0, INTRO, 'epiano', None, None, STABS, 'stab', None, None, FOUR, 'x.x.x.x.x.x.x.x.'),
    part('verse', 0, KEYS * 2, 'epiano', None, None, STABS, 'stab', BASS, 'sub', FOUR, OFFS),
    part('chorus', 2, HOOK, 'epiano', RIPPLE, 'pluck', STABS, 'stab', BASS, 'sub', FOUR, GROOVE,
         fill='K...K...K.H.L.H.'),
    part('break', 1, DRIFT, 'strings', RIPPLE, 'pluck', None, None, LONG, 'sub',
         hats='x...x...x...x.x.', lanes=None),
    part('verse2', 3, KEYS, 'epiano', RIPPLE, 'pluck', STABS, 'stab', BASS, 'sub',
         'K..HK...K.L.K.H.', GROOVE),
    part('chorus2', 2, HOOK, 'epiano', 'harmony', 'pluck', STABS, 'stab', BASS, 'sub',
         'K..HK...K.L.K.H.', GROOVE),
    part('outro', 0, INTRO[:3] + ['D5:16'], 'epiano', None, None, STABS, 'stab', LONG, 'sub',
         FOUR, OFFS, fill='K...............'),
]

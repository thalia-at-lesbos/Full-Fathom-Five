"""Depth Sounder: dub techno. 120 BPM, G minor. Sparse chords, long echoes."""
from section import part

ROW = (8, 7)
SCALE = [0, 2, 3, 5, 7, 9, 10]
THEMES = [
    ((.4, 1, 2.2), (.1, .2, .6), (3, 5, 6), (1, 2, 4)),         # abyss
    ((.6, 1.8, 2), (.1, .3, .6), (5, 7, 6), (1, 4, 4)),         # sonar
    ((1.6, 1.8, 2.6), (.2, .2, .8), (7, 7, 7), (3, 4, 5)),      # fog
    ((2.2, .4, 1.4), (.3, 0, .5), (7, 4, 4), (4, 1, 3)),        # red light
]
A = ['G4:4 -:2 G4:4 -:6', '-:2 G4:4 -:4 A#4:2 -:4', 'G4:4 -:2 G4:4 -:2 F4:4', '-:4 D4:4 -:2 F4:6']
B = ['A#4:4 -:2 A#4:4 -:2 G4:4', '-:2 A#4:4 -:4 C5:2 A#4:4', 'D5:4 -:2 C5:4 -:2 A#4:4', '-:4 G4:4 -:2 F4:6']
C = ['G4:6 A#4:6 D5:4', 'F5:6 D5:6 C5:4', 'A#4:6 C5:6 D5:4', 'G4:8 F4:8']

SUB = ['G2:10 -:2 G2:4', 'G2:6 -:4 A#2:4 -:2', 'G2:10 -:2 F2:4', 'G2:6 -:2 D2:8']
HISS = ['-:16', '-:8 D5:2 -:6', '-:16', '-:4 G5:2 -:10']
FOUR, RIM = 'K...K...K...K...', ['K...K..RK...K...', 'K...K...K.R.K..R']
OPEN, SHUF = '..h...h...h...h.', 'x.hx..hx.xhx..ho'

SECTIONS = [
    part('intro', 0, A, 'dub', 'echo', 'dubecho', None, None, None, None, FOUR, crash=False),
    part('one', 0, A * 2, 'dub', 'echo', 'dubecho', None, None, SUB, 'sub', FOUR, OPEN, crash=False),
    part('chorus', 1, (B + A) * 1, 'dub', 'echo', 'dubecho', HISS, 'pluck', SUB, 'sub', RIM, SHUF),
    part('break', 2, C, 'organ', 'echo', 'clean', None, None, SUB, 'sub', hats='x...x...x...x...',
         lanes=None),
    part('two', 3, B * 2, 'dub', 'echo', 'dubecho', HISS, 'pluck', SUB, 'sub', RIM, SHUF),
    part('three', 1, A, 'dub', 'echo', 'dubecho', HISS, 'pluck', SUB, 'sub', RIM, SHUF, crash=False),
    part('outro', 0, A[:3] + ['G4:16'], 'dub', 'echo', 'dubecho', None, None, SUB[:3] + ['G2:16'], 'sub',
         FOUR, OPEN, fill='K...............', crash=False),
]

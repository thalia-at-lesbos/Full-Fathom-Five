"""Harbor Sun: afrobeat. 112 BPM, D dorian, built from interlocking 3-3-2 patterns."""
from section import part

ROW = (8, 8)
SCALE = [0, 2, 4, 5, 7, 9, 11]
THEMES = [
    ((5, 2.8, 0), (.4, 1.4, .4), (7, 7, 4), (6, 5, 1)),         # sun and palm
    ((.4, 3.4, 1), (1.6, .8, 0), (7, 6, 1), (2, 6, 2)),         # green
    ((6, 1.6, .2), (3, 2.4, 0), (7, 7, 5), (7, 5, 1)),          # noon
    ((.4, 2.4, 4.6), (2.8, 1, .2), (7, 7, 3), (2, 5, 7)),       # harbor
]
KALIMBA = ['D5:3 F5:3 A5:2 G5:3 F5:3 D5:2', 'C5:3 D5:3 F5:2 D5:8',
           'D5:3 F5:3 A5:2 C6:3 A5:3 G5:2', 'F5:3 G5:3 F5:2 D5:8']
CALL = ['G5:3 G5:3 A5:2 B5:3 A5:3 G5:2', 'F5:3 D5:3 F5:2 G5:8',
        'D5:3 F5:3 A5:2 G5:3 F5:3 D5:2', 'E5:3 C5:3 A4:2 D5:8']
HORNS = ['A5:2 A5:2 G5:2 A5:4 -:2 F5:4', 'G5:2 G5:2 F5:2 G5:4 -:2 D5:4',
         'A5:2 A5:2 C6:2 A5:4 G5:2 F5:4', 'G5:4 F5:4 D5:8']
SOLO = ['D5:2 F5:2 G5:2 A5:2 C6:4 A5:4', 'G5:2 A5:2 F5:2 G5:2 D5:8',
        'A5:2 C6:2 D6:2 C6:2 A5:2 G5:2 F5:2 G5:2', 'A5:3 G5:3 F5:2 D5:8']

BASS = ['D2:3 F2:3 G2:2 A2:2 -:2 C3:2 D3:2', 'D2:3 F2:3 G2:2 A2:4 -:4']
BASS_G = ['G2:3 B2:3 D3:2 E3:2 -:2 D3:2 B2:2', 'G2:3 B2:3 D3:2 G2:4 -:4'] + BASS
TENOR = ['-:2 D3:1 D3:1 -:2 D3:2 -:2 D3:1 D3:1 -:2 D3:2']
TENOR_G = ['-:2 G3:1 G3:1 -:2 G3:2 -:2 G3:1 G3:1 -:2 G3:2'] * 2 + TENOR * 2
WEAVE = ['A4:2 -:1 A4:2 -:1 C5:2 A4:2 -:1 G4:2 -:1 A4:2']
TONY = ['K.sRs.K.sRK.S.s.', 'K.sRs.K.sHK.S.HL']
SHAKE, BELLS = 'x.xxx.xxx.xxx.xx', 'x.xxo.xxx.xxo.xx'

SECTIONS = [
    part('intro', 0, KALIMBA, 'kalimba', None, None, None, None, None, None, 'R..R..R...R.R...', SHAKE),
    part('verse', 0, KALIMBA * 2, 'kalimba', None, None, TENOR, 'stab', BASS, 'bass', TONY, SHAKE),
    part('bridge', 1, CALL, 'kalimba', None, None, TENOR_G, 'stab', BASS_G, 'bass', TONY, SHAKE),
    part('chorus', 2, HORNS * 2, 'brass', WEAVE, 'clean', TENOR, 'stab', BASS, 'bass', TONY, BELLS,
         fill='S.s.H.H.L.L.HHLL'),
    part('solo', 3, SOLO, 'epiano', 'echo', 'pluck', TENOR, 'stab', BASS, 'bass',
         'K.HLK.H.L.HLK.HL', SHAKE, lanes=None),
    part('chorus2', 2, HORNS * 2, 'brass', 'harmony', 'brass', TENOR, 'stab', BASS, 'bass', TONY, BELLS),
    part('outro', 0, KALIMBA[:3] + ['D5:16'], 'kalimba', WEAVE, 'clean', TENOR, 'stab',
         BASS + BASS[:1] + ['D2:16'], 'bass', TONY, SHAKE, fill='K...............'),
]

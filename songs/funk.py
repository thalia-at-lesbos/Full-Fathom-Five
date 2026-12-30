"""Sea Legs: funk. 106 BPM with a heavy swing, E mixolydian."""
from section import part

ROW = (10, 7)
SCALE = [1, 2, 4, 6, 8, 9, 11]
THEMES = [
    ((4.6, 2, 0), (1, .2, .8), (7, 7, 3), (7, 4, 1)),           # orange
    ((3, .2, 3.6), (.8, .4, 0), (7, 5, 1), (6, 2, 6)),          # plum
    ((5.6, 3.6, 0), (2.6, .2, .2), (7, 7, 6), (7, 6, 1)),       # brass
    ((1.6, 3.6, .4), (1.2, .6, 0), (7, 7, 2), (4, 6, 1)),       # avocado
]
CLAV = ['E4:3 G4:1 E4:2 D4:2 E4:4 B3:2 D4:2', 'E4:3 G4:1 A4:2 G4:2 E4:4 -:4',
        'E4:3 G4:1 E4:2 D4:2 E4:4 B3:2 D4:2', 'A4:2 A#4:2 B4:2 D5:2 E5:4 -:4']
FOURTH = ['A4:3 C5:1 A4:2 G4:2 A4:4 E4:2 G4:2', 'A4:3 C5:1 D5:2 C5:2 A4:4 -:4',
          'E4:3 G4:1 E4:2 D4:2 E4:4 B3:2 D4:2', 'B4:2 B4:2 A4:2 A4:2 G4:2 G4:2 E4:4']
HORNS = ['E5:2 -:2 E5:2 G5:2 A5:4 G5:2 E5:2', 'D5:2 -:2 D5:2 E5:2 G5:6 -:2',
         'E5:2 -:2 G5:2 A5:2 B5:4 A5:2 G5:2', 'A5:2 G5:2 E5:2 D5:2 E5:8']
SOLO = ['E5:2 G5:2 A5:2 A#5:2 B5:4 A5:2 G5:2', 'E5:2 D5:2 B4:2 D5:2 E5:8',
        'B5:2 D6:2 B5:2 A5:2 G5:2 A5:2 B5:4', 'A5:2 G5:2 E5:2 G5:2 E5:8']

BASS_E = ['E2:3 E2:1 -:2 E3:2 -:2 B2:2 D3:2 -:2', 'E2:3 E2:1 -:2 G2:2 A2:2 -:2 D3:2 E3:2']
BASS_A = ['A2:3 A2:1 -:2 A3:2 -:2 E3:2 G3:2 -:2'] * 2 + BASS_E
CHANK = ['-:2 E3:1 E3:1 -:4 -:2 E3:1 E3:1 E3:2 -:2']
CHANK_A = ['-:2 A3:1 A3:1 -:4 -:2 A3:1 A3:1 A3:2 -:2'] * 2 + CHANK * 2
POCKET = ['K..sS..K.sK.S..s', 'K..sS..K.sK.S.ss']
FILL = 'K..sS.ssSSs.TTtt'
H, O, C = 'hhhhhhhhhhhhhhhh', 'hhhhhhhohhhhhhoh', 'h.hhP.hhh.hhP.ho'

SECTIONS = [
    part('intro', 0, CLAV, 'clav', None, None, None, None, None, None, POCKET, H),
    part('verse', 0, CLAV * 2, 'clav', None, None, CHANK, 'stab', BASS_E, 'slap', POCKET, O, fill=FILL),
    part('chorus', 2, HORNS * 2, 'brass', 'harmony', 'brass', CHANK, 'stab', BASS_E, 'slap', POCKET, C,
         fill=FILL),
    part('bridge', 1, FOURTH, 'clav', None, None, CHANK_A, 'stab', BASS_A, 'slap', POCKET, O),
    part('solo', 3, SOLO, 'epiano', 'echo', 'clean', CHANK, 'stab', BASS_E, 'slap',
         'K.HLK.H.L.HLK.HL', H, lanes=None),
    part('chorus2', 2, HORNS, 'brass', 'harmony', 'brass', CHANK, 'stab', BASS_E, 'slap', POCKET, C),
    part('outro', 0, CLAV[:3] + ['E5:2 D5:2 B4:2 G4:2 E4:8'], 'clav', None, None, CHANK, 'stab',
         BASS_E * 2, 'slap', POCKET, O, fill='S.S.S.S.K.......'),
]

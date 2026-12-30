"""Mirror Bay: nu-disco. 120 BPM, E dorian."""
from section import over, part

ROW = (8, 7)
SCALE = [1, 2, 4, 6, 7, 9, 11]
THEMES = [
    ((3.4, .4, 4.6), (.4, .1, 1.6), (7, 6, 3), (5, 3, 7)),      # purple and gold
    ((.2, 2.4, 5), (.2, .3, 1.8), (7, 7, 4), (3, 6, 7)),        # blue room
    ((6, 3, .4), (2.6, .2, 2.6), (7, 7, 6), (7, 6, 2)),         # mirror ball
    ((5.4, .8, 2.6), (.5, .4, 2), (4, 7, 7), (7, 4, 5)),        # rose
]
CH = ['E G B', 'A C# E', 'D F# A', 'B D F#']

RHYTHM = ['E4:2 E4:2 G4:2 B4:2 -:2 B4:2 A4:2 G4:2', 'A4:2 A4:2 C#5:2 E5:2 -:2 E5:2 C#5:2 A4:2',
          'D5:2 D5:2 C#5:2 A4:2 -:2 F#4:2 A4:2 D5:2', 'B4:4 F#4:4 B4:2 D5:2 F#5:4']
RISE = ['E5:4 E5:4 G5:4 G5:4', 'C#5:4 E5:4 A5:4 E5:4', 'D5:4 F#5:4 A5:4 F#5:4', 'B4:2 D5:2 F#5:4 B5:8']
TUNE = ['B5:6 A5:2 G5:4 E5:4', 'C#5:4 E5:4 A5:6 G5:2', 'F#5:6 E5:2 D5:4 A4:4', 'B4:4 D5:4 F#5:8',
        'E5:2 G5:2 B5:4 A5:4 G5:4', 'A5:4 G5:2 E5:2 C#5:8', 'D5:2 F#5:2 A5:4 F#5:4 D5:4', 'E5:4 F#5:4 B5:8']
BREAK = ['E5:2 G5:2 A5:2 B5:4 A5:2 G5:4', 'E5:2 G5:2 A5:2 C#6:4 B5:2 A5:4',
         'D6:4 A5:2 F#5:4 A5:2 D6:4', 'C#6:2 B5:2 A5:2 F#5:2 B5:8']

SCRATCH = over('-:2 {0}3:1 {0}3:1 -:2 {0}3:2 -:2 {0}3:1 {0}3:1 {0}3:2 -:2', CH)
OCT = over('{0}2:2 {0}3:2 {0}2:2 {0}3:2 {0}2:2 {0}3:2 {2}2:2 {0}3:2', CH)
SWELL = over('{1}5:8 {2}4:8', CH)
FOUR, HATS, CLAPS = 'K...K...K...K...', 'h.o.h.o.h.o.h.o.', 'h.o.P.o.h.o.P.oh'

SECTIONS = [
    part('intro', 0, RHYTHM, 'clav', None, None, None, None, None, None, FOUR, HATS),
    part('verse', 0, RHYTHM * 2, 'clav', None, None, SCRATCH, 'stab', OCT, 'slap', FOUR, CLAPS),
    part('build', 1, RISE, 'strings', None, None, SCRATCH, 'stab', OCT, 'slap', FOUR, HATS,
         fill='S.S.S.S.SSSSSSSS'),
    part('chorus', 2, TUNE, 'strings', 'harmony', 'strings', SCRATCH, 'stab', OCT, 'slap', FOUR, CLAPS),
    part('break', 3, BREAK, 'epiano', 'echo', 'pluck', SCRATCH, 'stab', OCT, 'slap',
         'K.H.K.L.K.HHK.L.', HATS, lanes=None),
    part('chorus2', 2, TUNE, 'strings', 'harmony', 'brass', SCRATCH, 'stab', OCT, 'slap', FOUR, CLAPS),
    part('outro', 0, RHYTHM[:3] + ['E4:16'], 'clav', SWELL, 'strings', SCRATCH, 'stab',
         OCT[:3] + ['E2:16'], 'slap', FOUR, CLAPS, fill='K...............'),
]

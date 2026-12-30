"""Splash!: K-pop. 128 BPM, B minor / D major, with a half-time dance break."""
from section import over, part

ROW = (7, 7)
SCALE = [1, 2, 4, 6, 7, 9, 11]
THEMES = [
    ((5.6, 2.2, 4.6), (1.4, .4, 2.4), (7, 7, 7), (7, 4, 6)),    # bubblegum
    ((2.4, 2.4, 6.4), (.6, .4, 2.4), (7, 5, 7), (4, 5, 7)),     # periwinkle
    ((.6, 5.4, 5.6), (4.6, .8, 3.6), (7, 7, 3), (3, 7, 7)),     # splash
    ((6.4, .4, 1.6), (.6, 0, .8), (7, 7, 7), (7, 2, 3)),        # dance break
]
CH = ['G B D', 'A C# E', 'F# A C#', 'B D F#']

VERSE = ['B4:2 D5:2 B4:2 -:2 F#5:4 E5:4', 'C#5:2 E5:2 C#5:2 -:2 A5:4 E5:4',
         'C#5:2 F#5:2 C#5:2 -:2 A5:2 F#5:2 C#5:4', 'D5:2 F#5:2 B5:4 F#5:8']
PRE = ['G4:4 B4:4 D5:4 G5:4', 'A4:4 C#5:4 E5:4 A5:4',
       'F#5:2 F#5:2 A5:2 A5:2 F#5:2 F#5:2 C#5:4', 'B5:4 B5:4 B5:8']
CHORUS = ['D5:2 D5:2 G5:4 F#5:2 E5:2 D5:4', 'E5:2 E5:2 A5:4 G5:2 F#5:2 E5:4',
          'F#5:4 C#5:2 F#5:2 A5:4 F#5:4', 'B5:6 A5:2 F#5:4 D5:4',
          'D5:2 D5:2 G5:4 B5:2 A5:2 G5:4', 'A5:2 G5:2 E5:4 C#5:4 E5:4',
          'F#5:2 E5:2 C#5:4 A4:4 C#5:4', 'D5:4 F#5:4 B5:8']
DANCE = ['B4:2 B4:2 -:2 B4:2 D5:4 C#5:4', 'B4:2 B4:2 -:2 B4:2 F#5:4 E5:4',
         'B4:2 D5:2 F#5:2 B5:2 A5:2 F#5:2 E5:2 D5:2', 'G5:4 F#5:4 E5:4 C#5:4']

SPARK = over('{0}5:1 -:1 {2}5:1 -:1 {1}5:1 -:1 {2}5:1 -:1 {0}5:1 -:1 {2}5:1 -:1 {1}5:1 -:1 {2}5:1 -:1', CH)
PUMP = over('{0}3:4 {0}3:4 {0}3:4 {0}3:4', CH)
BOUNCE = over('{0}2:3 {0}2:3 {0}3:2 {0}2:3 {0}2:3 {2}2:2', CH)
LOW = ['B2:6 B2:4 F#2:6']
FOUR, POP = 'K...K...K...K...', 'h.o.P.o.h.o.P.oh'
TRAP, HATS = 'K.....K...K.....', ['h.h.hhhhP.h.h.hh', 'h.hhh.h.P.hhhhhh']

SECTIONS = [
    part('intro', 1, VERSE, 'synth', None, None, PUMP, 'pump', None, None, FOUR, 'h.h.h.h.h.h.h.h.'),
    part('verse', 0, VERSE * 2, 'synth', None, None, PUMP, 'pump', BOUNCE, 'sbass',
         'K..K..K.K..K..K.', 'h.h.P.h.h.h.P.h.'),
    part('build', 1, PRE, 'strings', SPARK, 'pluck', PUMP, 'pump', over('{0}2:16', CH), 'sbass',
         FOUR, 'h.h.P.h.h.h.P.h.', fill='S.S.S.S.SSSSSSSS'),
    part('chorus', 2, CHORUS, 'synth', 'harmony', 'synth2', PUMP, 'pump', BOUNCE, 'sbass', FOUR, POP),
    part('dance', 3, DANCE * 2, 'brass', None, None, ['B3:2 -:14'], 'chord', LOW, 'sub', TRAP, HATS,
         lanes=None, fill='K...K...S.S.SSSS'),
    part('chorus2', 2, CHORUS, 'synth', SPARK, 'pluck', PUMP, 'pump', BOUNCE, 'sbass', FOUR, POP),
    part('outro', 0, CHORUS[:3] + ['B5:16'], 'synth', 'harmony', 'synth2', PUMP[:3] + ['B3:16'], 'pump',
         BOUNCE[:3] + ['B2:16'], 'sbass', FOUR, POP, fill='K...............'),
]

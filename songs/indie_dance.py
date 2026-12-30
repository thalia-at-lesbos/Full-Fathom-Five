"""Salt and Static: indie dance. 120 BPM, A minor / G major."""
from section import eighths, over, part

ROW = (8, 7)
SCALE = [0, 2, 4, 6, 7, 9, 11]
THEMES = [
    ((.6, 3.4, 4.2), (.3, .4, 1), (7, 3, 2), (2, 6, 6)),        # sea green, coral ring
    ((5, 2.2, 1.6), (1, .3, 1), (3, 7, 7), (7, 4, 3)),          # coral
    ((5.4, 4.4, .4), (.2, 1.4, 2.6), (7, 2, 4), (7, 6, 2)),     # yellow and navy
    ((3, 3, 3.4), (.4, .4, .8), (7, 7, 3), (5, 5, 6)),          # static
]
CH = ['A C E', 'C E G', 'G B D', 'D F# A']

VERSE = ['E5:2 E5:2 D5:2 E5:4 -:2 C5:4', 'E5:2 E5:2 G5:2 E5:4 -:2 C5:4',
         'D5:2 D5:2 B4:2 D5:4 -:2 G4:4', 'F#4:2 A4:2 D5:4 F#5:4 D5:4']
SHOUT = ['A5:4 G5:2 E5:6 G5:4', 'G5:4 E5:2 C5:6 E5:4', 'D5:4 B4:2 G4:4 B4:2 D5:4', 'F#5:4 A5:4 F#5:8',
         'C6:4 A5:2 E5:4 G5:2 A5:4', 'G5:4 E5:4 C5:4 G5:4', 'B5:6 A5:2 G5:4 D5:4', 'A5:4 F#5:4 D5:8']
BREAK = ['A4:3 C5:3 E5:2 A5:3 E5:3 C5:2', 'G4:3 C5:3 E5:2 G5:3 E5:3 C5:2',
         'G4:3 B4:3 D5:2 G5:3 D5:3 B4:2', 'A4:3 D5:3 F#5:2 A5:8']

DRIVE = [eighths(c.split()[0] + '2') for c in CH]
OFFBEAT = over('-:2 {0}3:2 -:2 {0}3:2 -:2 {0}3:2 -:2 {0}3:2', CH)
WASH = over('{2}4:8 {1}5:8', CH)
BEAT = ['K...S..KK...S...', 'K...S..KK.K.S..B']
FOUR, H, O = 'K.B.K..BK.B.K.B.', 'h.h.h.h.h.h.h.h.', 'h.o.h.o.h.o.h.o.'

SECTIONS = [
    part('intro', 0, VERSE, 'jangle', None, None, None, None, DRIVE, 'sbass', 'K...S...K...S...', H),
    part('verse', 0, VERSE * 2, 'jangle', None, None, OFFBEAT, 'mute', DRIVE, 'sbass', BEAT, H,
         fill='K...S..KS.S.TTtt'),
    part('chorus', 2, SHOUT, 'synth', WASH, 'strings', OFFBEAT, 'stab', DRIVE, 'sbass', BEAT, O,
         fill='K...S..KS.S.SSSS'),
    part('break', 3, BREAK, 'jangle', 'echo', 'pluck', None, None, over('{0}2:16', CH), 'sbass',
         FOUR, 'x.x.P.x.x.x.P.x.', lanes=None),
    part('verse2', 1, VERSE, 'jangle', WASH, 'organ', OFFBEAT, 'mute', DRIVE, 'sbass', BEAT, H),
    part('chorus2', 2, SHOUT, 'synth', 'harmony', 'synth2', OFFBEAT, 'chord', DRIVE, 'sbass', BEAT, O),
    part('outro', 0, VERSE[:3] + ['A4:16'], 'jangle', None, None, OFFBEAT[:3] + ['A3:16'], 'chord',
         DRIVE[:3] + ['A2:16'], 'sbass', BEAT, H, fill='K...............'),
]

"""Second song: "Neon Undertow", original electropop. 112 BPM, 40 bars, 86 seconds."""
from section import Section, arp

ROW = (8, 8)
SCALE = [0, 2, 4, 5, 7, 9, 11]          # C major / A minor, for the harmony part
THEMES = [      # checker A, checker B, beat line, spokes
    ((0, 2.2, 4.8), (.4, .2, 1.8), (7, 2, 6), (1, 6, 7)),       # verse: deep blue
    ((3, .6, 5), (.4, 0, 1.8), (2, 7, 7), (7, 2, 7)),           # build: violet
    ((6, .4, 4), (0, 2, 3.2), (3, 7, 7), (7, 4, 7)),            # chorus: pink and cyan
    ((.6, 4.6, 1.6), (.4, .8, 2), (7, 7, 3), (4, 7, 3)),        # break: neon green
]

# ---- the player's synth
INTRO = ['A4:4 C5:4 E5:4 C5:4', 'B4:4 D5:4 G5:4 D5:4', 'A4:4 E5:4 C5:4 E5:4', 'G4:4 B4:4 E5:8']
VERSE = ['A4:4 -:2 A4:2 C5:4 -:4', 'B4:4 -:2 B4:2 D5:4 -:4',
         'C5:4 -:2 C5:2 E5:4 D5:4', 'B4:4 -:2 G4:2 B4:4 -:4',
         'A4:2 C5:2 F5:4 E5:4 C5:4', 'B4:2 D5:2 G5:4 F5:4 D5:4',
         'E5:6 D5:2 C5:4 A4:4', 'B4:8 -:8']
BUILD = ['F4:4 F4:4 A4:4 A4:4', 'G4:4 G4:4 B4:4 B4:4',
         'A4:2 A4:2 C5:2 C5:2 E5:2 E5:2 C5:2 C5:2', 'B4:2 D5:2 B4:2 D5:2 G5:8']
HOOK = ['A4:3 C5:3 E5:2 D5:4 C5:4', 'B4:3 D5:3 G5:2 E5:4 D5:4',
        'E5:3 C5:3 A4:2 C5:4 E5:4', 'D5:3 B4:3 G4:2 B4:8',
        'A4:3 C5:3 E5:2 D5:4 C5:4', 'B4:3 D5:3 G5:2 A5:4 G5:4',
        'E5:3 G5:3 E5:2 D5:4 C5:4', 'D5:2 E5:2 G5:4 E5:8']
BREAK = ['F4:2 A4:2 C5:2 E5:2 F5:2 E5:2 C5:2 A4:2', 'G4:2 B4:2 D5:2 F5:2 G5:4 D5:4',
         'A4:2 C5:2 E5:2 G5:2 A5:2 G5:2 E5:2 C5:2', 'B4:2 D5:2 G5:4 B5:8']

# ---- backing. Chords: F, G, Am, Em, with C to close the chorus
FGAE = [('F', 'A', 'C'), ('G', 'B', 'D'), ('A', 'C', 'E'), ('E', 'G', 'B')]
FGCC = [('F', 'A', 'C'), ('G', 'B', 'D'), ('C', 'E', 'G'), ('C', 'E', 'G')]


def sixteenths(chord):
    """A rippling arpeggio: every sixteenth, up and down the chord."""
    a, b, c = (n + ('5' if n in 'CDE' else '4') for n in chord)
    return ' '.join('%s:1' % n for n in (a, b, c, b) * 4)


def pumping(chord):         # a pad that swells back after every kick
    return ' '.join([chord[0] + '3:4'] * 4)


def octaves(chord):         # disco bass: low, high, low, high
    return ' '.join('%s2:2 %s3:2' % (chord[0], chord[0]) for _ in range(4))


def held(chord):
    return chord[0] + '2:16'


each = lambda fn, chords: [fn(c) for c in chords]
FOUR = 'K...K...K...K...'
KICK_FILL = 'K...K...K.K.KKKK'
HATS, CLAPS, OPEN = 'h.h.h.h.h.h.h.h.', 'h.h.P.h.h.h.P.h.', 'h.o.P.o.h.o.P.oh'
CR = lambda s: 'C' + s[1:]
NONE = '................'
CLAP_ROLL = 'P...P...P.P.PPPP'

SECTIONS = [
    Section('intro', 0, INTRO, 'synth', [None, None] + each(sixteenths, FGAE)[2:], 'pluck',
            each(pumping, FGAE), 'pump', each(held, FGAE), [NONE, NONE, FOUR, KICK_FILL],
            [NONE, NONE, HATS, HATS], (0, 5)),
    Section('verse', 0, VERSE, 'synth', [None] * 4 + each(sixteenths, FGAE), 'pluck',
            each(pumping, FGAE * 2), 'pump', each(octaves, FGAE * 2), [FOUR] * 7 + [KICK_FILL],
            [CR(CLAPS)] + [CLAPS] * 7, (0, 5)),
    Section('build', 1, BUILD, 'synth', each(sixteenths, FGAE), 'pluck', each(pumping, FGAE), 'pump',
            each(held, FGAE), [FOUR, FOUR, 'K.K.K.K.K.K.K.K.', 'K.K.K.K.KKKKKKKK'],
            [CR(HATS), HATS, CLAPS, CLAP_ROLL], (0, 5)),
    Section('chorus', 2, HOOK, 'synth', 'harmony', 'synth2', each(pumping, FGAE + FGCC), 'pump',
            each(octaves, FGAE + FGCC), [FOUR] * 7 + [KICK_FILL], [CR(OPEN)] + [OPEN] * 7, (0, 5)),
    Section('break', 3, BREAK, 'synth', 'echo', 'pluck', each(pumping, FGAE), 'pump',
            each(held, FGAE), [NONE, NONE, FOUR, KICK_FILL], [CR(HATS), HATS, HATS, CLAP_ROLL], None),
    Section('chorus2', 2, HOOK, 'synth', each(sixteenths, FGAE + FGCC), 'pluck',
            each(pumping, FGAE + FGCC), 'pump', each(octaves, FGAE + FGCC), [FOUR] * 7 + [KICK_FILL],
            [CR(OPEN)] + [OPEN] * 7, (0, 5)),
    Section('outro', 0, HOOK[:3] + ['A4:16'], 'synth',
            each(sixteenths, FGAE[:3]) + [None], 'pluck', each(pumping, FGAE[:3]) + ['A3:16'], 'pump',
            each(octaves, FGAE[:3]) + ['A2:16'], [FOUR, FOUR, KICK_FILL, 'K...............'],
            [CR(CLAPS), CLAPS, CLAPS, 'C...............'], (0, 5)),
]

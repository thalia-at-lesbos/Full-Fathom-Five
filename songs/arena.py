"""Demo song: "Voltage Heart", an original arena rock anthem. 128 BPM, 48 bars, 90 seconds.

Each bar is 16 sixteenth-notes written as NOTE:LENGTH ('-' is a rest).
See tools/build_songs.py for the instruments.
"""
from collections import namedtuple
Section = namedtuple('Section', 'name theme gtr gtr_ins lead lead_ins rhythm rhythm_ins '
                                'bass kick hats lanes')

# ---- guitar: the part the player performs (it goes silent when notes are missed)
RIFF = ['E3:3 E3:3 G3:2 A3:4 G3:2 E3:2',
        'E3:3 E3:3 B3:2 A3:4 G3:2 D3:2',
        'E3:3 E3:3 G3:2 A3:4 G3:2 E3:2',
        'C3:4 D3:4 G3:4 F#3:4']
VERSE = ['E3:4 -:4 G3:2 A3:2 -:4',
         'E3:4 -:4 D4:2 B3:2 A3:2 G3:2',
         'E3:4 -:4 G3:2 A3:2 -:4',
         'C4:4 B3:4 A3:4 G3:4']
BUILD = ['C3:8 C3:4 D3:4', 'D3:8 D3:4 E3:4', 'E3:4 G3:4 A3:4 B3:4', 'D4:4 D4:4 D4:2 D4:2 D4:4']
CHORUS = ['B4:6 A4:2 G4:4 D5:4',
          'A4:8 F#4:4 A4:4',
          'G4:6 A4:2 B4:4 E5:4',
          'E5:4 D5:4 C5:4 B4:4',
          'D5:6 C5:2 B4:4 G4:4',
          'A4:4 B4:4 C5:4 A4:4',
          'E5:6 D5:2 C5:4 E5:4',
          'D5:12 -:4']
SOLO = ['E5:2 G5:2 A5:2 B5:4 A5:2 G5:2 E5:2',
        'C5:2 E5:2 G5:2 C6:4 B5:2 G5:2 E5:2',
        'D5:1 E5:1 G5:2 B5:2 D6:4 B5:2 A5:2 G5:2',
        'F#5:2 A5:2 D6:2 C6:2 A5:4 F#5:4',
        'E5:1 G5:1 B5:1 E6:1 B5:1 G5:1 E5:1 G5:1 B5:1 E6:1 B5:1 G5:1 E5:2 G5:2',
        'C5:1 E5:1 G5:1 C6:1 G5:1 E5:1 C5:1 E5:1 G5:1 C6:1 G5:1 E5:1 C6:2 B5:2',
        'B5:2 D6:2 G6:4 F#6:2 D6:2 B5:4',
        'A5:4 C6:4 D6:8']

# ---- backing
def eighths(n): return ' '.join([n + ':2'] * 8)
def push(n):    return '%s:3 %s:3 %s:2 %s:4 %s:4' % ((n,) * 5)
def arp(a, b, c): return ' '.join('%s:2' % n for n in (a, b, c, b, a, b, c, b))

E_BASS = [eighths('E2')] * 3 + ['C2:2 C2:2 D2:2 D2:2 G2:2 G2:2 F#2:2 F#2:2']
V_BASS = [eighths('E2')] * 3 + ['C2:2 C2:2 B2:2 B2:2 A2:2 A2:2 G2:2 G2:2']
E_CHUG = [eighths('E3')] * 3 + ['C3:4 D3:4 G3:4 F#3:4']
V_CHUG = [eighths('E3')] * 3 + ['C3:4 B3:4 A3:4 G3:4']
V_ARP = [arp('E4', 'G4', 'B4'), arp('E4', 'G4', 'D5'), arp('E4', 'G4', 'B4'), arp('E4', 'G4', 'C5')]
B_ROOT = ['C', 'D', 'E', 'D']
C_ROOT = ['G', 'D', 'E', 'C', 'G', 'D', 'C', 'D']
S_ROOT = ['E', 'C', 'G', 'D', 'E', 'C', 'G', 'D']
bass = lambda roots: [eighths(r + '2') for r in roots]
chord = lambda roots: [push(r + '3') for r in roots]
long_chord = lambda roots: [r + '3:16' for r in roots]

BEAT1 = ['K...S...K.K.S...', 'K...S...K.K.S.K.']
BEAT2 = ['K..KS...K.K.S...', 'K..KS...K.K.S.KS']
FILL  = 'K...S...S.STtTtt'
ROLL  = 'S.S.S.S.SSSSSSSS'
R8, HAT, OPEN = 'r.r.r.r.r.r.r.r.', 'h.h.h.h.h.h.h.h.', 'h.h.h.o.h.h.h.o.'
CR = lambda s: 'C' + s[1:]

arena = [
    Section('intro', 0, RIFF, 'chord', None, None, [None, None] + E_CHUG[2:], 'mute',
            [None, None] + E_BASS[2:], ['K.......K.......', 'K.......K...K.K.', BEAT1[0], FILL],
            ['h...h...h...h...', 'h...h...h...h...', CR(OPEN), OPEN], (0, 5)),
    Section('verse', 0, VERSE * 2, 'chord', V_ARP * 2, 'clean', V_CHUG * 2, 'mute', V_BASS * 2,
            BEAT1 * 3 + [BEAT1[0], FILL], [CR(HAT)] + [HAT] * 6 + [OPEN], (0, 5)),
    Section('build', 1, BUILD, 'chord', long_chord(['E', 'F#', 'G', 'A']), 'organ', None, None,
            bass(B_ROOT), ['K...K...K...K...'] * 2 + ['K.K.K.K.K.K.K.K.', ROLL],
            [CR(HAT), HAT, HAT, HAT], (0, 5)),
    Section('chorus', 2, CHORUS, 'lead', 'harmony', 'lead2', chord(C_ROOT), 'chord', bass(C_ROOT),
            BEAT2 * 3 + [BEAT2[0], FILL], ([CR(R8)] + [R8] * 3) * 2, (0, 5)),
    Section('verse2', 0, VERSE, 'chord', V_ARP, 'clean', V_CHUG, 'mute', V_BASS,
            BEAT1 + [BEAT1[0], ROLL], [CR(HAT), HAT, HAT, OPEN], (0, 5)),
    Section('solo', 3, SOLO, 'lead', 'echo', 'lead2', chord(S_ROOT), 'chord', bass(S_ROOT),
            BEAT2 * 3 + [BEAT2[0], ROLL], ([CR(R8)] + [R8] * 3) * 2, None),
    Section('chorus2', 2, CHORUS, 'lead', 'harmony', 'lead2', chord(C_ROOT), 'chord', bass(C_ROOT),
            BEAT2 * 3 + [BEAT2[0], FILL], ([CR(R8)] + [CR(R8)] + [R8] * 2) * 2, (0, 5)),
    Section('outro', 0, RIFF[:3] + ['E3:16'], 'chord', [None] * 3 + ['E4:16'], 'organ',
            E_CHUG[:3] + ['E3:16'], 'chord', E_BASS[:3] + ['E2:16'],
            [BEAT2[0], BEAT2[1], FILL, 'K...............'],
            [CR(OPEN), OPEN, OPEN, 'C...............'], (0, 5)),
]

SONGS = [dict(name='title', loop=1, sections=[arena[0], arena[3]], chart=False),
         dict(name='voltage_heart', loop=0, sections=arena, chart=True)]

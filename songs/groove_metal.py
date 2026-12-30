"""Kraken: groove metal. 106 BPM, D minor with flat fifths. Has sixteenth-note bursts."""
from section import part

ROW = (9, 8)
SCALE = [0, 2, 4, 5, 7, 9, 10]
THEMES = [
    ((3, .2, .2), (.6, .1, .1), (7, 4, 1), (5, 1, 0)),          # ember
    ((1.4, 2.6, .6), (.3, .5, .1), (7, 7, 2), (3, 5, 1)),       # bile
    ((5.4, 1, 0), (1.2, 0, 0), (7, 7, 5), (7, 3, 0)),           # furnace
    ((2.6, 2.8, 3.2), (.4, .4, .6), (7, 1, 0), (5, 5, 6)),      # steel
]
RIFF = ['D3:2 D3:1 D3:1 F3:2 D3:2 D3:1 D3:1 G#3:2 G3:2 F3:2', 'D3:2 D3:1 D3:1 F3:2 D3:2 C3:4 D3:4',
        'D3:2 D3:1 D3:1 F3:2 D3:2 D3:1 D3:1 G#3:2 G3:2 F3:2', 'A#3:4 A3:4 G#3:2 G3:2 F3:4']
VERSE = ['D3:3 D3:3 D3:2 -:2 C3:2 D3:4', 'D3:3 D3:3 F3:2 -:2 D3:2 C3:4',
         'D3:3 D3:3 D3:2 -:2 C3:2 D3:4', 'G#3:4 G3:4 F3:2 D3:2 C3:4']
HUGE = ['D3:6 F3:2 G3:8', 'A#3:6 A3:2 G3:8', 'D3:6 F3:2 G3:4 G#3:4', 'A3:4 G3:4 F3:4 C3:4']
STOP = ['D3:4 -:4 D3:1 D3:1 D3:2 G#3:4', 'D3:4 -:4 D3:1 D3:1 D3:2 F3:4',
        'D3:4 -:4 D3:1 D3:1 D3:2 G#3:4', 'G3:2 G3:1 G3:1 G#3:2 G#3:1 G#3:1 A3:4 C4:4']
SOLO = ['D5:1 F5:1 G5:2 G#5:2 G5:2 F5:2 D5:2 C5:2 D5:2', 'F5:2 G5:2 A5:4 C6:2 A5:2 G5:2 F5:2',
        'D6:4 C6:2 A5:2 G#5:2 G5:2 F5:2 D5:2', 'C5:1 D5:1 F5:2 G5:2 A5:2 D6:8']


def low(bars):              # the bass doubles the guitar an octave down
    return [b.replace('3:', '2:') for b in bars]


CHUG = ['D3:1 D3:1 D3:2 D3:1 D3:1 D3:2 D3:1 D3:1 D3:2 D3:1 D3:1 D3:2']
GROOVE = ['K.KKS.K..KK.S.K.', 'K.KKS.K.K.K.S.KK']
HALF, FILL = 'K.K.....S.....KK', 'S.SST.TTt.ttSSSS'
H, C = 'h...h...h...h...', 'C...r...r...r...'

SECTIONS = [
    part('intro', 0, RIFF, 'chord', None, None, None, None, low(RIFF), 'bass', GROOVE, H, fill=FILL),
    part('verse', 0, VERSE * 2, 'chord', None, None, CHUG, 'mute', low(VERSE), 'bass', GROOVE, H, fill=FILL),
    part('chorus', 2, HUGE * 2, 'chord', ['A4:8 G4:8', 'F4:8 D4:8'], 'organ', HUGE, 'chord', low(HUGE),
         'bass', HALF, C, fill=FILL),
    part('stop', 1, STOP, 'chord', None, None, STOP, 'mute', low(STOP)[:3] + ['G2:8 A2:4 C3:4'], 'bass',
         ['K...S...KKK.S...'], H, fill='KKKKKKKKS.S.SSSS'),
    part('solo', 3, SOLO, 'lead', 'echo', 'clean', RIFF, 'mute', low(RIFF), 'bass', GROOVE, C, lanes=None),
    part('riff2', 0, RIFF, 'chord', None, None, RIFF, 'mute', low(RIFF), 'bass', GROOVE, H, fill=FILL),
    part('outro', 2, HUGE[:3] + ['D3:16'], 'chord', None, None, HUGE[:3] + ['D3:16'], 'chord',
         low(HUGE[:3]) + ['D2:16'], 'bass', HALF, C, fill='K...............'),
]

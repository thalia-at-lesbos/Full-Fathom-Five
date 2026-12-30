"""Building blocks shared by all songs.

Each bar is 16 sixteenth-notes written as NOTE:LENGTH ('-' is a rest).
See tools/build_songs.py for the instruments.
"""
from collections import namedtuple

# gtr is the part the player performs: it goes silent when notes are missed.
# theme picks one of the song's four color themes. lanes limits the chart to part of the
# tube (0-5 is the bottom half); None lets it circle all 12 lanes.
Section = namedtuple('Section', 'name theme gtr gtr_ins lead lead_ins rhythm rhythm_ins '
                                'bass kick hats lanes bass_ins', defaults=[None])

NONE = '................'


def part(name, theme, gtr, gtr_ins, lead=None, lead_ins=None, rhythm=None, rhythm_ins=None,
         bass=None, bass_ins='bass', drums=NONE, hats=NONE, lanes=(0, 5), fill=None, crash=True):
    """A Section where every backing part repeats to match the length of gtr.

    fill replaces the drums in the last bar; crash puts a cymbal on the first beat."""
    n = len(gtr)

    def loop(x):
        if x is None or x in ('harmony', 'echo'):
            return x
        x = [x] if isinstance(x, str) else list(x)
        return [x[i % len(x)] for i in range(n)]
    drums, hats = loop(drums), loop(hats)
    if fill:
        drums[-1] = fill
    if crash:
        hats[0] = 'C' + hats[0][1:]
    return Section(name, theme, gtr, gtr_ins, loop(lead), lead_ins, loop(rhythm), rhythm_ins,
                   loop(bass), drums, hats, lanes, bass_ins)


def over(bar, chords):
    """Write a bar once and play it over each chord: {0} {1} {2} are root, third and fifth."""
    return [bar.format(*c.split()) for c in chords]


def eighths(n): return ' '.join([n + ':2'] * 8)
def push(n):    return '%s:3 %s:3 %s:2 %s:4 %s:4' % ((n,) * 5)
def arp(a, b, c): return ' '.join('%s:2' % n for n in (a, b, c, b, a, b, c, b))

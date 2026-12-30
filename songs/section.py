"""Building blocks shared by all songs.

Each bar is 16 sixteenth-notes written as NOTE:LENGTH ('-' is a rest).
See tools/build_songs.py for the instruments.
"""
from collections import namedtuple

# gtr is the part the player performs: it goes silent when notes are missed.
# theme picks one of the song's four color themes. lanes limits the chart to part of the
# tube (0-5 is the bottom half); None lets it circle all 12 lanes.
Section = namedtuple('Section', 'name theme gtr gtr_ins lead lead_ins rhythm rhythm_ins '
                                'bass kick hats lanes')


def eighths(n): return ' '.join([n + ':2'] * 8)
def push(n):    return '%s:3 %s:3 %s:2 %s:4 %s:4' % ((n,) * 5)
def arp(a, b, c): return ' '.join('%s:2' % n for n in (a, b, c, b, a, b, c, b))

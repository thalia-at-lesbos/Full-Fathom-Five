"""The songs in the game, in song select order (12 at most).

name and style: up to 20 characters. row: frames per sixteenth note (7 = 128 BPM,
8 = 112 BPM; see tools/tempo.py). level: 1-5 stars. preview: section played on song select.
"""
import arena, neon

TITLE = dict(name='title', style='', row=arena.ROW, level=0, sections=arena.TITLE_SECTIONS,
             themes=arena.THEMES, scale=arena.SCALE, preview='intro')

SONGS = [
    dict(name='VOLTAGE HEART', style='ARENA ROCK', row=arena.ROW, level=3,
         sections=arena.SECTIONS, themes=arena.THEMES, scale=arena.SCALE, preview='chorus'),
    dict(name='NEON UNDERTOW', style='ELECTROPOP', row=neon.ROW, level=2,
         sections=neon.SECTIONS, themes=neon.THEMES, scale=neon.SCALE, preview='chorus'),
]

"""The songs in the game, in song select order (12 at most; the tube has 12 lanes).

name and style: up to 20 characters. level: 1-5 stars. preview: the section played on song
select. gap: the closest two notes may be, in sixteenths (2 unless given; higher is easier).
"""
import afrobeat, anchors, arena, deep_house, dub_techno, funk, groove_metal, indie_dance
import kpop, neon, nu_disco, reggaeton


def song(module, name, style, level, preview='chorus', **more):
    return dict(name=name, style=style, level=level, preview=preview, row=module.ROW,
                sections=module.SECTIONS, themes=module.THEMES, scale=module.SCALE, **more)


TITLE = dict(song(arena, 'title', '', 0, preview='intro'), sections=arena.TITLE_SECTIONS)

SONGS = [
    song(arena, 'VOLTAGE HEART', 'ARENA ROCK', 3),
    song(neon, 'NEON UNDERTOW', 'ELECTROPOP', 2),
    song(deep_house, 'LOW TIDE', 'DEEP HOUSE', 1),
    song(nu_disco, 'MIRROR BAY', 'NU-DISCO', 3),
    song(anchors, 'ANCHORS UP', 'ARENA ROCK', 4),
    song(indie_dance, 'SALT AND STATIC', 'INDIE DANCE', 2),
    song(funk, 'SEA LEGS', 'FUNK', 4),
    song(kpop, 'SPLASH!', 'K-POP', 3),
    song(dub_techno, 'DEPTH SOUNDER', 'DUB TECHNO', 1),
    song(groove_metal, 'KRAKEN', 'GROOVE METAL', 5, gap=1),
    song(afrobeat, 'HARBOR SUN', 'AFROBEAT', 3),
    song(reggaeton, 'MAREA ALTA', 'REGGAETON', 2),
]

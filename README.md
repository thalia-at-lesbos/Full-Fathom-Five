# Riffstorm

A rhythm game for the TurboGrafx-16 / PC Engine: rock-guitar note charts played on a
Tempest-style 3D tube. Standard HuCard, 60 frames per second.

## Playing

| Button | Action |
| --- | --- |
| Left / Right | Move the claw around the rim (Right = counterclockwise, so it moves right at the bottom) |
| I | Strum when a gem reaches the rim in your lane. Keep holding for gems with a trail |
| II | Superzapper, when the ZAP meter is full: clears the tube and doubles your score for 4 bars |
| Run | Start / pause |
| Select | Watch the demo (title screen) |

Bright rings reach the rim exactly on the beat. Every 10 hits in a row raises the multiplier,
up to X4. Missing a note silences your guitar until the next hit and drains the ROCK meter;
the song ends if it empties.

## Building

    make        # writes riffstorm.pce
    make run    # opens it in Mesen (set up a controller for port 1 first)

Needs Python 3 (standard library only) and the toolchain in the parent folder.

## How it works

- `riffstorm.c`: screens and main loop
- `src/tube.c`: the tube. Tiles store a depth slice, not a color. Each lane has its own 7
  palette entries, rewritten every frame, so 84 polygon colors animate with no tile updates.
- `src/game.c`: chart, judging, scoring and sprites
- `src/music.c`: six-channel PSG player
- `src/video.c`: sprite table, frame sync and far-memory copies
- `tools/build_assets.py`: projects and rasterizes all the 3D polygon art
- `tools/build_songs.py`: compiles songs, and derives the note chart from the guitar part
- `songs/arena.py`: the demo song, "Voltage Heart"

## Editing the song

Each bar in `songs/arena.py` is 16 sixteenth-notes written as `NOTE:LENGTH`. The chart
follows the guitar part automatically: melody direction steers the lanes, and notes at least
6 sixteenths long become sustains. Tempo is fixed at 128 BPM (7 frames per sixteenth); the tube
animation relies on that, so `ROW` in `build_songs.py` and `BEAT` in `build_assets.py` go together.

To add a song, append to `SONGS`; `mus_open(n)` selects one. All songs share one 8 KB bank
(the demo uses about 4 KB).

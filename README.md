# Full Fathom Five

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

    make        # writes full-fathom-five.pce
    make run    # opens it in Mesen (set up a controller for port 1 first)

## Environment

The toolchain is not part of this repository. The Makefile runs everything through
`../../start-tg16-dev.sh`, so it expects this layout:

    tg16/
      start-tg16-dev.sh               sets PATH, PCE_INCLUDE and PCE_PCEAS
      huc-2026-11-04-Linux/huc/       HuC/HuCC toolchain
      Mesen_2.1.1_Linux_ARM64/        Mesen2 emulator
      projects/full-fathom-five/      this repository

If your script is somewhere else, use `make ENV=/path/to/start-tg16-dev.sh`. If `hucc` and
`Mesen` are already on your `PATH` and those variables are set, use `make ENV=`.

| Tool | Needed for | Version used |
| --- | --- | --- |
| HuCC and PCEAS | building | 2026-11-04 release, compiled from source for ARM64 |
| Python 3 | building the art and music (standard library only) | 3.13 |
| GNU Make | building | |
| Mesen2 | playing | 2.1.1 |
| .NET 8 runtime | running Mesen2 | 8.0 |
| SDL2 | running Mesen2 | 2.32 |

Developed on Debian 13 (ARM64). In Mesen, set port 1 to a PC Engine controller. If Mesen is
already open, `make run` loads the game in the existing window.

## How it works

- `full-fathom-five.c`: screens and main loop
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

# Full Fathom Five

A rhythm game for the TurboGrafx-16 / PC Engine: rock-guitar note charts played on a
Tempest-style 3D tube. Standard HuCard, 60 frames per second.

## Playing

| Button | Action |
| --- | --- |
| Left / Right | Choose a song; in a song, move the claw around the rim (Right = counterclockwise, so it moves right at the bottom) |
| I | Strum when a gem reaches the rim in your lane. Keep holding for gems with a trail |
| II | Back to the title (song select); in a song, Superzapper, when the ZAP meter is full: clears the tube and doubles your score for 4 bars |
| Run | Start / pause |
| Select | Watch a demo (title screen); the songs take turns |

Bright rings reach the rim exactly on the beat. Every 10 hits in a row raises the multiplier,
up to X4. Missing a note silences your guitar until the next hit and drains the ROCK meter;
the song ends if it empties.

Each song has a lane on the song select screen, and a preview plays when you stop on one.
Best scores are kept until the console is switched off.

| Song | Style | Tempo | Level |
| --- | --- | --- | --- |
| Voltage Heart | Arena rock | 128 BPM | 3 |
| Neon Undertow | Electropop | 112 BPM | 2 |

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
- `tools/build_songs.py`: compiles songs, and derives each note chart from the player's part
- `tools/tempo.py`: supported tempos and the tube's color ramps
- `songs/setlist.py`: the songs in the game

## Adding a song

1. Write `songs/yoursong.py`, using `arena.py` or `neon.py` as a guide. Each bar is 16
   sixteenth-notes written as `NOTE:LENGTH`, and `section.py` explains the fields.
2. Add it to `SONGS` in `songs/setlist.py`, with its name, style, level and preview section.
3. Run `make`. The song select screen picks it up. There is room for 12.

The chart follows the player's part automatically: melody direction steers the lanes, and notes
at least 6 sixteenths long become sustains.

Each song has four color themes, its own 8 KB of space (these two use about 4 KB) and one of the
tempos in `tools/tempo.py`: 7 frames per sixteenth is 128 BPM, and 8 is 112 BPM.

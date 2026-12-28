# Run "make" to build riffstorm.pce, "make run" to play it in Mesen.
ENV  := ../../start-tg16-dev.sh
SRC  := riffstorm.c $(wildcard src/*.c)
GEN  := gen/tables.h gen/music.h

all: riffstorm.pce

riffstorm.pce: $(SRC) $(GEN)
	$(ENV) hucc -O2 -fno-recursive -gC riffstorm.c

gen/tables.h: tools/build_assets.py
	python3 tools/build_assets.py gen

gen/music.h: tools/build_songs.py $(wildcard songs/*.py)
	python3 tools/build_songs.py gen

run: riffstorm.pce
	$(ENV) Mesen riffstorm.pce

clean:
	rm -rf gen riffstorm.pce riffstorm.s riffstorm.sym riffstorm.lst

.PHONY: all run clean

# Run "make" to build full-fathom-five.pce, "make run" to play it in Mesen.
ENV  := ../../start-tg16-dev.sh
SRC  := full-fathom-five.c $(wildcard src/*.c)
GEN  := gen/tables.h gen/music.h gen/songs.h

all: full-fathom-five.pce

full-fathom-five.pce: $(SRC) $(GEN)
	$(ENV) hucc -O2 -fno-recursive -gC full-fathom-five.c

gen/tables.h: tools/build_assets.py tools/geometry.py tools/colors.py
	python3 tools/build_assets.py gen

gen/music.h gen/songs.h &: tools/build_songs.py tools/geometry.py tools/colors.py $(wildcard songs/*.py)
	python3 tools/build_songs.py gen

run: full-fathom-five.pce
	$(ENV) Mesen full-fathom-five.pce

clean:
	rm -rf gen full-fathom-five.pce full-fathom-five.s full-fathom-five.sym full-fathom-five.lst

.PHONY: all run clean

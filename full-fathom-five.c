/*
 * FULL FATHOM FIVE - a rhythm game for the TurboGrafx-16 / PC Engine.
 * Notes ride down a 3D tube; steer the claw to their lane and strum on the beat.
 */
#include "huc.h"

#incbin(web_game_chr, "gen/web_game.chr");
#incbin(web_game_bat, "gen/web_game.bat");
#incbin(web_title_chr, "gen/web_title.chr");
#incbin(web_title_bat, "gen/web_title.bat");
#incbin(sprites, "gen/sprites.bin");
#incbin(claw_art, "gen/claw.bin");
#incbin(logo_art, "gen/logo.bin");
#incbin(spr_pal_data, "gen/sprites.pal");
#incbin(hud_chr, "gen/hud.chr");

#include "gen/tables.h"
#include "gen/music.h"
#include "gen/songs.h"

#define HUD_CHR	0x3300
#define RGB(r, g, b)	(((g) << 6) | ((r) << 3) | (b))

#include "src/video.c"
#include "src/tube.c"
#include "src/music.c"
#include "src/game.c"

void load_screen(unsigned char game)
{
	disp_off();
	mus_silence();
	spr_begin();
	frame_sync();
	if (game) {
		load_vram(CHR_BASE, web_game_chr, WEB_GAME_WORDS);
		load_vram(CLAW_BASE, claw_art, 6144);
		load_vram(0, web_game_bat, 896);
	} else {
		load_vram(CHR_BASE, web_title_chr, WEB_TITLE_WORDS);
		load_vram(CLAW_BASE, logo_art, LOGO_WORDS);
		load_vram(0, web_title_bat, 896);
	}
	load_vram(HUD_CHR, hud_chr, 144);
	last_irq = irq_cnt;
}

/* The stars around the tube. */
void twinkle(void)
{
	switch (anim & 31) {
	case 0:  set_color(13 * 16 + 1, RGB(7, 7, 7)); set_color(13 * 16 + 2, RGB(1, 1, 3)); break;
	case 8:  set_color(13 * 16 + 3, RGB(5, 6, 7)); set_color(13 * 16 + 4, RGB(1, 1, 2)); break;
	case 16: set_color(13 * 16 + 1, RGB(2, 2, 4)); set_color(13 * 16 + 2, RGB(6, 5, 7)); break;
	case 24: set_color(13 * 16 + 3, RGB(2, 1, 3)); set_color(13 * 16 + 4, RGB(7, 6, 4)); break;
	}
}

/* One row of the logo: 32-pixel columns, each a 32x32 sprite, over a 32x16 one if tall. */
void draw_logo(unsigned char row, unsigned char columns, int x, int y)
{
	unsigned int top, bottom;
	top = logo_pat[row];
	bottom = logo_pat[row + 1];
	do {
		spr_add(x, y, top, 0x118C);
		if (bottom) spr_add(x, y + 32, bottom, 0x018C);
		x += 32;
		top += 8;
		if (bottom) bottom += 4;
	} while (--columns);
}

/* Returns 1 to start the demo, 0 to start a game. */
unsigned char title(void)
{
	unsigned char i, pad;
	unsigned int idle;

	load_screen(0);
	text(9, 26, "SELECT - DEMO", 12);
	song_open(0);
	mus_on = 1;
	idle = 0;
	disp_on();
	for (;;) {
		spr_begin();
		draw_logo(0, 5, 48, 37 + wobble[(anim >> 3) & 15]);
		draw_logo(2, 8, 0, 74 + wobble[((anim >> 3) + 3) & 15]);
		draw_logo(4, 5, 48, 128 + wobble[((anim >> 3) + 6) & 15]);
		tube_shade((beat_count << 1) + (beat_phase >= beat_frames >> 1));
		tube_colors(mus_theme, beat_phase);
		twinkle();
		if ((anim & 31) == 0) text(11, 24, "PRESS RUN", 14);
		if ((anim & 31) == 22) text(11, 24, "         ", 14);
		frame_sync();
		for (i = ticks; i; --i) {
			mus_tick();
			if (++beat_phase == beat_frames) {
				beat_phase = 0;
				++beat_count;
			}
		}
		pad = joytrg(0);
		if (pad & (JOY_RUN | JOY_I)) return 0;
		if (pad & JOY_SEL) return 1;
		if (++idle == 2700) return 1;
	}
}

/* Clear the middle of the screen for text. */
void panel(void)
{
	unsigned char y;
	for (y = 7; y < 21; ++y) text(6, y, "                    ", 12);
}

/* Song select: one lane per song, and the claw points at the current one.
   Returns the song to play, or 0 to go back to the title. */
unsigned char song_select(unsigned char song)
{
	unsigned char i, pad, wait, move;

	load_screen(1);
	for (i = 10; i < 18; ++i) text(8, i, "                ", 12);	/* small, to show off the tube */
	text(1, 1, "SELECT", 14);
	text(1, 2, "SONG", 14);
	text(1, 25, "II-BACK", 12);
	text(25, 25, "I-PLAY", 12);
	memset(lane_flash, 0, 12);
	strum_time = 0;
	move = 1;
	for (;;) {
		if (move) {		/* show the newly chosen song */
			mus_silence();
			song_open(song);
			claw = song <= 4 ? 4 - song : 16 - song;
			text(8, 10, "                ", 12);
			text(8, 11, "                ", 12);
			text(8, 10, SONG_NAME, 12);
			text(8, 11, SONG_STYLE, 14);
			text(9, 13, "LENGTH", 12);
			text(18, 13, SONG_LENGTH, 12);
			text(9, 14, "LEVEL         ", 12);
			for (i = 0; i < SONG_LEVEL; ++i) text(18 + i, 14, "*", 14);
			text(9, 15, "BEST", 12);
			put_number(best_score[song], 5, 17, 15);
			text(22, 15, best_score[song] ? "0" : " ", 12);
			text(12, 17, "<", 14);
			text(18, 17, ">", 14);
			text(15, 17, "/", 12);
			put_number(song, 2, 13, 17);
			put_number(NUM_SONGS, NUM_SONGS < 10 ? 1 : 2, 16, 17);
			lane_flash[claw] = 16;
			wait = 30;
			move = 0;
			disp_on();
		}
		spr_begin();
		draw_claw();
		tube_shade(beat_count);
#if NUM_SONGS < 12
		for (i = 1; i <= NUM_SONGS; ++i) {	/* light the lanes that hold a song */
			pad = i <= 4 ? 4 - i : 16 - i;
			lane_ramp[pad] = RAMP_FLASH + 3;
		}
#endif
		lane_ramp[claw] = RAMP_CLAW + (claw & 1);
		if (lane_flash[claw]) {
			--lane_flash[claw];
			lane_ramp[claw] = RAMP_FLASH + 3 - (lane_flash[claw] >> 2);
		}
		tube_colors(mus_theme, beat_phase);
		twinkle();
		frame_sync();
		for (i = ticks; i; --i) {
			if (wait) {
				if (--wait == 0) {	/* rest on a song to hear it */
					mus_preview();
					beat_phase = beat_count = 0;
				}
			}
			mus_tick();
			if (++beat_phase == beat_frames) {
				beat_phase = 0;
				++beat_count;
			}
		}
		pad = joytrg(0);
		if (pad & (JOY_RUN | JOY_I)) return song;
		if (pad & JOY_II) return 0;
		if (pad & JOY_RIGHT) {
			if (++song > NUM_SONGS) song = 1;
			move = 1;
		}
		if (pad & JOY_LEFT) {
			if (--song == 0) song = NUM_SONGS;
			move = 1;
		}
	}
}

void results(unsigned char failed)
{
	unsigned char y, stars, pct;

	mus_silence();
	spr_begin();
	frame_sync();
	pct = 0;
	if (total) pct = hits * 100 / total;
	panel();
	if (failed) {
		text(10, 8, "SONG FAILED", 14);
	} else {
		text(9, 8, "YOU ROCKED IT!", 14);
		stars = 1;
		if (pct >= 50) stars = 2;
		if (pct >= 70) stars = 3;
		if (pct >= 85) stars = 4;
		if (pct >= 95) stars = 5;
		text(8, 17, "RATING", 12);
		for (y = 0; y < stars; ++y) text(19 + y, 17, "*", 14);
	}
	text(8, 11, "SCORE", 12);
	put_number(score, 5, 18, 11);
	if (score) put_digit(0, 23, 11);
	text(8, 13, "NOTES HIT", 12);
	put_number(pct, 3, 20, 13);
	text(23, 13, "%", 12);
	text(8, 15, "BEST STREAK", 12);
	put_number(best_streak, 4, 20, 15);
	if (score > best_score[mus_song]) {
		best_score[mus_song] = score;
		text(11, 9, "NEW BEST!", 12);
	}
	text(11, 19, "PRESS RUN", 14);
	do {
		tube_shade(anim >> 3);
		if (failed) memset(lane_ramp, RAMP_MISS, 12);
		if (anim & 1) beat_phase = beat_phase == beat_frames - 1 ? 0 : beat_phase + 1;
		tube_colors(mus_theme, beat_phase);
		twinkle();
		spr_begin();
		frame_sync();
	} while (!(joytrg(0) & JOY_RUN));
}

void play(unsigned char song)
{
	unsigned char i, end;

	load_screen(1);
	game_reset(song);
	text(1, 1, "SCORE", 14);
	text(25, 1, "STREAK", 14);
	text(27, 3, "MULT", 14);
	text(1, 24, "ZAP", 14);
	text(27, 24, "ROCK", 14);
	if (demo) text(1, 4, "DEMO", 14);
	disp_on();
	end = 0;
	for (;;) {
		spr_begin();
		draw_claw();
		draw_notes();
		draw_hub();
		draw_tube();
		hud_update();
		twinkle();
		frame_sync();
		for (i = ticks; i; --i) song_step();
		chart_spawn();
		if (demo) {
			if (joytrg(0) & (JOY_RUN | JOY_SEL | JOY_I)) return;
		} else if (joytrg(0) & JOY_RUN) {
			mus_silence();
			text(1, 4, "PAUSED", 14);
			do {
				vsync();
			} while (!(joytrg(0) & JOY_RUN));
			text(1, 4, "      ", 14);
			last_irq = irq_cnt;
		}
		controls();
		judge();
		if (strum_time) --strum_time;
		if (!rock && !demo) {
			results(1);
			return;
		}
		if (started && !mus_on && ++end == 90) {
			if (!demo) results(0);
			return;
		}
	}
}

void main(void)
{
	unsigned char song, choice, demo_song;
	init_256x224();
	set_screen_size(SCR_SIZE_32x32);
	songs_init();
	tube_init();
	load_palette(16, spr_pal_data, 14);
	set_color(12 * 16 + 1, RGB(6, 7, 7));		/* 12: plain text, zap meter */
	set_color(12 * 16 + 2, RGB(0, 6, 7));
	set_color(12 * 16 + 3, RGB(1, 1, 3));
	set_color(14 * 16 + 1, RGB(7, 6, 1));		/* 14: highlighted text */
	set_color(15 * 16 + 3, RGB(2, 1, 1));		/* 15: rock meter */
	set_font_color(1, 0);
	set_font_pal(12);
	load_default_font();
	load_vram(SPR_BASE, sprites, SPR_WORDS);
	song = demo_song = 1;
	for (;;) {
		demo = title();
		if (demo) {			/* demos take turns */
			play(demo_song);
			if (++demo_song > NUM_SONGS) demo_song = 1;
			continue;
		}
		for (;;) {
			choice = song_select(song);
			if (!choice) break;
			song = choice;
			play(song);
		}
	}
}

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
#incbin(theme0, "gen/theme0.bin");
#incbin(theme1, "gen/theme1.bin");
#incbin(theme2, "gen/theme2.bin");
#incbin(theme3, "gen/theme3.bin");
#incbin(songs, "gen/songs.bin");

#include "gen/tables.h"
#include "gen/music.h"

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
	mus_open(0);
	mus_on = 1;
	beat_phase = beat_count = 0;
	idle = 0;
	disp_on();
	for (;;) {
		spr_begin();
		draw_logo(0, 5, 48, 37 + wobble[(anim >> 3) & 15]);
		draw_logo(2, 8, 0, 74 + wobble[((anim >> 3) + 3) & 15]);
		draw_logo(4, 5, 48, 128 + wobble[((anim >> 3) + 6) & 15]);
		tube_shade((beat_count << 1) + (beat_phase >= 14));
		tube_colors(mus_theme, beat_phase);
		twinkle();
		if ((anim & 31) == 0) text(11, 24, "PRESS RUN", 14);
		if ((anim & 31) == 22) text(11, 24, "         ", 14);
		frame_sync();
		for (i = ticks; i; --i) {
			mus_tick();
			if (++beat_phase == BEAT) {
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

void results(unsigned char failed)
{
	unsigned char y, stars, pct;

	mus_silence();
	spr_begin();
	frame_sync();
	pct = 0;
	if (total) pct = hits * 100 / total;
	for (y = 7; y < 21; ++y) text(6, y, "                    ", 12);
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
	text(11, 19, "PRESS RUN", 14);
	do {
		tube_shade(anim >> 3);
		if (failed) memset(lane_ramp, RAMP_MISS, 12);
		if (anim & 1) beat_phase = beat_phase == BEAT - 1 ? 0 : beat_phase + 1;
		tube_colors(mus_theme, beat_phase);
		twinkle();
		spr_begin();
		frame_sync();
	} while (!(joytrg(0) & JOY_RUN));
}

void play(void)
{
	unsigned char i, end;

	load_screen(1);
	game_reset();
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
	init_256x224();
	set_screen_size(SCR_SIZE_32x32);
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
	for (;;) {
		demo = title();
		play();
	}
}

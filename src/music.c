/* Six-channel PSG music player. Call mus_tick() once per 1/60 second. */

#define CH_GTR	0		/* the player's guitar */
#define CH_FX	5		/* cymbals, borrowed for sound effects */

unsigned char mus_on, mus_loop, mus_bars, mus_bar, mus_row, mus_cnt;
unsigned char mus_first;		/* bar to loop back to */
unsigned char mus_song;		/* 0 = title music, then 1 .. NUM_SONGS */
unsigned char row_even, row_odd;	/* frames per row; uneven rows make swing */
unsigned char pair_frames;	/* the two added together */
unsigned char mus_theme;
unsigned char gtr_mute;
unsigned int mus_order, mus_themes, mus_chart;
unsigned char song_head[80];	/* layout: see tools/build_songs.py */
#define SONG_LEVEL	song_head[10]
#define SONG_LENGTH	(song_head + 16)
#define SONG_NAME	(song_head + 24)
#define SONG_STYLE	(song_head + 48)
unsigned char bar_pat[6];
unsigned char bar_rows[192];	/* 6 channels x 16 rows x (note, instrument) */

unsigned char ch_ins[6], ch_wave[6], ch_step[6], ch_div[6], ch_age[6], ch_on[6];
unsigned int ch_per[6];
unsigned char fx_time;

const signed char wobble[16] = { 0, 1, 2, 3, 3, 3, 2, 1, 0, -1, -2, -3, -3, -3, -2, -1 };

void song_read(unsigned int offset, unsigned int dst, unsigned int len)
{
	fc_bank = song_bank[mus_song];
	fc_src = song_addr[mus_song] + offset;
	fc_dst = dst;
	fc_len = len;
	far_copy();
}

void mus_silence(void)
{
	unsigned char c;
	poke(0x0801, 0xFF);
	poke(0x0809, 0x80);
	for (c = 0; c < 6; ++c) {
		poke(0x0800, c);
		poke(0x0804, 0);
		poke(0x0807, 0);
		ch_on[c] = 0;
		ch_wave[c] = 255;
	}
}

/* Read a song's header, and leave the chart position in mus_chart. */
void mus_open(unsigned char song)
{
	mus_song = song;
	song_read(0, (unsigned int) song_head, 80);
	mus_bars = song_head[0];
	mus_loop = song_head[1];
	mus_order = song_head[2] + ((unsigned int) song_head[3] << 8);
	mus_themes = song_head[4] + ((unsigned int) song_head[5] << 8);
	mus_chart = song_head[6] + ((unsigned int) song_head[7] << 8);
	row_even = song_head[8];
	row_odd = song_head[9];
	pair_frames = row_even + row_odd;
	beat_frames = pair_frames << 1;
	theme_set = song_head[13] << 2;
	mus_first = mus_bar = mus_row = mus_cnt = 0;
	gtr_mute = 0;
	fx_time = 0;
	mus_on = 0;
	song_read(mus_themes, (unsigned int) &mus_theme, 1);
}

/* Loop just the preview section of the open song. */
void mus_preview(void)
{
	mus_first = mus_bar = song_head[11];
	mus_bars = song_head[12];
	mus_loop = 1;
	mus_on = 1;
}

void note_on(unsigned char c, unsigned char note, unsigned char ins)
{
	unsigned char i, w;
	const unsigned char *p;

	ch_ins[c] = ins;
	ch_per[c] = mus_period[note];
	ch_step[c] = ch_div[c] = ch_age[c] = 0;
	ch_on[c] = 1;
	w = ins_wave[ins];
	poke(0x0800, c);
	if (ch_wave[c] != w) {
		ch_wave[c] = w;
		if (c >= 4) poke(0x0807, 0);
		poke(0x0804, 0x40);	/* reset the waveform pointer */
		poke(0x0804, 0x00);
		p = mus_wave + ((unsigned int) w << 5);
		for (i = 32; i; --i) poke(0x0806, *p++);
	}
	poke(0x0805, ins_pan[ins]);
}

void fx_play(unsigned char ins, unsigned char note, unsigned char time)
{
	note_on(CH_FX, note, ins);
	fx_time = time;
}

void mus_row_start(void)
{
	unsigned char c, n;
	unsigned char *p;

	if (!mus_row) {
		song_read(mus_order + (unsigned int) mus_bar * 6, (unsigned int) bar_pat, 6);
		song_read(mus_themes + mus_bar, (unsigned int) &mus_theme, 1);
		for (c = 0; c < 6; ++c)
			song_read(80 + ((unsigned int) bar_pat[c] << 5),
				(unsigned int) bar_rows + ((unsigned int) c << 5), 32);
	}
	p = bar_rows + (mus_row << 1);
	for (c = 0; c < 6; ++c) {
		n = *p;
		if (n && (c != CH_FX || !fx_time)) {
			if (n == 1) ch_on[c] = 0;
			else note_on(c, n, p[1]);
		}
		p += 32;
	}
}

void mus_channels(void)
{
	unsigned char c, ins, vol, nf;
	unsigned int per;

	for (c = 0; c < 6; ++c) {
		poke(0x0800, c);
		if (!ch_on[c]) {
			poke(0x0804, 0);
			continue;
		}
		ins = ch_ins[c];
		vol = mus_env[((unsigned int) ins_env[ins] << 5) + ch_step[c]];
		if (c == CH_GTR && gtr_mute) vol = 0;
		per = ch_per[c];
		if (ins_vib[ins] && ch_age[c] > 14)
			per += wobble[ch_age[c] & 15];
		poke(0x0802, per);
		poke(0x0803, per >> 8);
		if (c >= 4) {
			nf = ins_noise[ins];
			if (nf != 255 && ch_age[c] >= ins_nstart[ins]) poke(0x0807, 0x80 | nf);
			else poke(0x0807, 0);
		}
		poke(0x0804, 0x80 | vol);

		ch_per[c] += ins_slide[ins];
		if (++ch_div[c] == ins_speed[ins]) {
			ch_div[c] = 0;
			if (ch_step[c] != 31) ++ch_step[c];
		}
		if (++ch_age[c] == 0) ch_age[c] = 128;
	}
}

void mus_tick(void)
{
	unsigned char len;
	if (mus_on) {
		if (!mus_cnt) mus_row_start();
		len = mus_row & 1 ? row_odd : row_even;
		if (++mus_cnt == len) {
			mus_cnt = 0;
			if (++mus_row == 16) {
				mus_row = 0;
				if (++mus_bar == mus_bars) {
					mus_bar = mus_first;
					if (!mus_loop) mus_on = 0;
				}
			}
		}
	}
	if (fx_time) --fx_time;
	mus_channels();
}

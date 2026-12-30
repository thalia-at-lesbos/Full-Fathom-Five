/* Gameplay: the note chart, judging, scoring and drawing. */

#define HIT_WINDOW	7	/* frames either side of the beat */
#define PERFECT_WINDOW	3
#define METER_MAX	48

#define N_LIVE	0
#define N_HOLD	1
#define N_MISS	2
#define N_DONE	3

int note_time[32];
unsigned char note_lane[32], note_len[32], note_state[32];
unsigned char head, tail;		/* notes in the tube: head .. tail-1 */
unsigned int chart_ptr;
unsigned char next_note[4];
int next_time;
unsigned char chart_done;

int song_pos;				/* frames; 0 = first beat */
unsigned char beat_phase, beat_count;
unsigned char started;

unsigned char claw, claw_repeat, strum_time, old_pad;
unsigned char demo;
unsigned char lane_flash[12], lane_miss[12];
unsigned char burst_lane[4], burst_age[4], burst_next;
unsigned char hold_note;		/* index of the sustain being held, or 255 */

unsigned int score;			/* shown times ten */
unsigned int streak, best_streak, hits, total;
unsigned char mult, rock, zap;
int zap_time;
unsigned char zap_div;		/* frames per step of the draining meter */
unsigned char hud_dirty;
#define HUD_SCORE	1
#define HUD_STREAK	2
#define HUD_ZAP		4
#define HUD_ROCK	8

/* The art covers a quarter of the tube; the other lanes are mirror images. */
const unsigned char lane_art[12] = { 0, 1, 2, 2, 1, 0, 0, 1, 2, 2, 1, 0 };
const unsigned int lane_flip[12] = {
	0, 0, 0, 0x0800, 0x0800, 0x0800, 0x8800, 0x8800, 0x8800, 0x8000, 0x8000, 0x8000 };
const unsigned char lane_color[12] = { 0, 1, 2, 3, 4, 0, 1, 2, 3, 4, 2, 3 };

int px, py;
int approach;				/* frames from the far end to the rim */
unsigned char flight[1300];		/* path of a note at this tempo; see tools/geometry.py */
unsigned int pos_base[3], depth_base, y_base;
unsigned int best_score[NUM_SONGS + 1];

/* Open a song and set up everything that depends on its tempo. */
void song_open(unsigned char song)
{
	unsigned char i;
	unsigned int a;
	mus_open(song);
	approach = (int) pair_frames << 3;
	zap_div = (pair_frames << 1) / 3 + 1;
	a = OVERSHOOT;
	for (i = 0; i < 3; ++i) {
		pos_base[i] = a;
		a += approach + OVERSHOOT + 1;
	}
	y_base = a - OVERSHOOT;
	depth_base = y_base + a;
	song_read(song_head[14] + ((unsigned int) song_head[15] << 8), (unsigned int) flight,
		depth_base + approach + 1);
	beat_phase = beat_count = 0;
}

/* Screen position of a gem's center, "rem" frames before it reaches the rim. */
void lane_pos(unsigned char lane, int rem)
{
	unsigned int i;
	i = pos_base[lane_art[lane]] + rem;
	px = flight[i];
	py = flight[i + y_base];
	if (lane >= 3 && lane < 9) px = -px;
	if (lane >= 6) py = -py;
	px += 128;
	py += 112;
}

void draw_meter(unsigned char x, unsigned char y, unsigned char v, unsigned char pal)
{
	unsigned char i, n;
	unsigned int a, t;
	a = vram_addr(x, y);
	t = ((unsigned int) pal << 12) | (HUD_CHR >> 4);
	for (i = 0; i < 6; ++i) {
		n = v > 8 ? 8 : v;
		v -= n;
		put_vram(a, t + n);
		++a;
	}
}

void hud_update(void)		/* at most one item per frame */
{
	if (hud_dirty & HUD_STREAK) {
		hud_dirty &= ~HUD_STREAK;
		text(29, 4, "X", 12);
		put_digit(zap_time ? mult << 1 : mult, 30, 4);
		put_number(streak, 4, 27, 2);
	} else if (hud_dirty & HUD_SCORE) {
		hud_dirty &= ~HUD_SCORE;
		set_font_pal(12);
		put_number(score, 5, 1, 2);
		if (score) put_digit(0, 6, 2);
	} else if (hud_dirty & HUD_ZAP) {
		hud_dirty &= ~HUD_ZAP;
		draw_meter(1, 25, zap, 12);
		if (zap == METER_MAX && !zap_time) text(1, 26, "II=ZAP", 14);
		else text(1, 26, "      ", 14);
	} else if (hud_dirty & HUD_ROCK) {
		hud_dirty &= ~HUD_ROCK;
		draw_meter(25, 25, rock, 15);
		if (rock < 14) set_color(15 * 16 + 2, RGB(7, 0, 0));
		else if (rock < 30) set_color(15 * 16 + 2, RGB(7, 6, 0));
		else set_color(15 * 16 + 2, RGB(0, 7, 0));
	}
}

void add_score(unsigned char n)
{
	unsigned int old;
	old = score;
	n *= mult;
	if (zap_time) n <<= 1;
	score += n;
	if (score < old) score = 65535;
	hud_dirty |= HUD_SCORE;
}

void good_hit(unsigned char i, unsigned char perfect)
{
	unsigned char lane;
	lane = note_lane[i];
	++hits;
	++streak;
	if (streak > best_streak) best_streak = streak;
	/* HuCC gets nested ?: wrong, so chains like this are written as ifs */
	mult = 1;
	if (streak >= 10) mult = 2;
	if (streak >= 20) mult = 3;
	if (streak >= 30) mult = 4;
	add_score(perfect ? 10 : 5);
	if (rock < METER_MAX) ++rock;
	if (!zap_time) {
		zap += perfect ? 2 : 1;
		if (zap > METER_MAX) zap = METER_MAX;
	}
	lane_flash[lane] = 16;
	burst_lane[burst_next] = lane;
	burst_age[burst_next] = 1;
	burst_next = (burst_next + 1) & 3;
	gtr_mute = 0;
	hud_dirty |= HUD_STREAK | HUD_ZAP | HUD_ROCK;
}

void bad_hit(unsigned char lane, unsigned char cost)
{
	streak = 0;
	mult = 1;
	if (rock > cost) rock -= cost; else rock = 0;
	lane_miss[lane] = 10;
	gtr_mute = 1;
	hud_dirty |= HUD_STREAK | HUD_ROCK;
}

void chart_fetch(void)
{
	song_read(chart_ptr, (unsigned int) next_note, 4);
	chart_ptr += 4;
	if (next_note[1] == 0xFF) chart_done = 1;
	next_time = next_note[0] + ((unsigned int) next_note[1] << 8);
}

void chart_spawn(void)
{
	while (!chart_done && next_time - song_pos <= approach) {
		note_time[tail] = next_time;
		note_lane[tail] = next_note[2];
		note_len[tail] = next_note[3];
		note_state[tail] = N_LIVE;
		tail = (tail + 1) & 31;
		++total;
		chart_fetch();
	}
}

/* One video frame of song time. */
void song_step(void)
{
	++song_pos;
	if (++beat_phase == beat_frames) {
		beat_phase = 0;
		++beat_count;
		if (song_pos < 0) fx_play(INS_CLANK, 60, 8);	/* count-in */
	}
	if (song_pos == 0) {
		mus_on = 1;
		started = 1;
	}
	if (zap_time) {
		--zap_time;
		if ((zap_time & 15) == 0) {
			zap = zap_time / zap_div;
			hud_dirty |= HUD_ZAP | HUD_STREAK;
		}
	}
	mus_tick();
}

void strum(void)
{
	unsigned char i;
	int d;
	strum_time = 6;
	for (i = head; i != tail; i = (i + 1) & 31) {
		if (note_state[i] != N_LIVE || note_lane[i] != claw) continue;
		d = note_time[i] - song_pos;
		if (d > HIT_WINDOW) break;
		if (d < 0) d = -d;
		good_hit(i, d <= PERFECT_WINDOW);
		if (note_len[i]) {
			note_state[i] = N_HOLD;
			hold_note = i;
		} else {
			note_state[i] = N_DONE;
		}
		return;
	}
	bad_hit(claw, 1);
	fx_play(INS_CLANK, 60, 5);
}

void superzap(void)
{
	unsigned char i;
	for (i = head; i != tail; i = (i + 1) & 31) {
		if (note_state[i] == N_LIVE) {
			good_hit(i, 1);
			note_state[i] = N_DONE;
		}
	}
	zap_time = (int) pair_frames << 5;		/* four bars of double score */
	for (i = 0; i < 12; ++i) lane_flash[i] = 16;
	fx_play(INS_ZAP, 84, 20);
}

/* Demo mode: walk to the next note and strum on the beat. */
unsigned char demo_pad(void)
{
	unsigned char i, d;
	if (zap == METER_MAX && !zap_time && hold_note == 255) return JOY_II;
	if (hold_note != 255) return JOY_I;
	for (i = head; i != tail; i = (i + 1) & 31) {
		if (note_state[i] != N_LIVE) continue;
		if (note_lane[i] == claw) {
			if (note_time[i] <= song_pos) return JOY_I;
			return 0;
		}
		d = note_lane[i] + 12 - claw;
		if (d >= 12) d -= 12;
		if (d < 6) return JOY_LEFT;
		return JOY_RIGHT;
	}
	return 0;
}

void controls(void)
{
	unsigned char pad, trg;
	if (demo) pad = demo_pad(); else pad = joy(0);
	trg = pad & ~old_pad;
	old_pad = pad;

	/* Lanes number clockwise; the claw starts at the bottom, so right = lane - 1. */
	if (pad & (JOY_LEFT | JOY_RIGHT)) {
		if (trg & (JOY_LEFT | JOY_RIGHT)) claw_repeat = 1;
		if (--claw_repeat == 0) {
			claw_repeat = trg & (JOY_LEFT | JOY_RIGHT) ? 10 : 4;
			if (pad & JOY_LEFT) {
				if (++claw == 12) claw = 0;
			} else {
				if (claw == 0) claw = 12;
				--claw;
			}
		}
	}

	if (hold_note != 255) {		/* sustains pay while I stays down */
		if (note_time[hold_note] + (((int) note_len[hold_note] * pair_frames) >> 1) - 8 <= song_pos) {
			note_state[hold_note] = N_DONE;
			hold_note = 255;
		} else if (!(pad & JOY_I) || claw != note_lane[hold_note]) {
			note_state[hold_note] = N_DONE;
			hold_note = 255;
			gtr_mute = 1;
		} else if ((anim & 7) == 0) {
			add_score(1);
		}
	}
	if (trg & JOY_I) strum();
	if ((trg & JOY_II) && zap == METER_MAX && !zap_time) superzap();
}

void judge(void)
{
	unsigned char i;
	for (i = head; i != tail; i = (i + 1) & 31) {
		if (note_state[i] == N_LIVE && note_time[i] - song_pos < -HIT_WINDOW) {
			note_state[i] = N_MISS;
			bad_hit(note_lane[i], 1);
		}
	}
	while (head != tail) {
		if (note_state[head] == N_DONE ||
		    (note_state[head] == N_MISS && note_time[head] - song_pos <= -OVERSHOOT))
			head = (head + 1) & 31;
		else
			break;
	}
}

void draw_claw(void)
{
	unsigned char k;
	unsigned int f;
	lane_pos(claw, 0);
	px += claw_dx[claw];		/* from the gem's center down to the rim */
	py += claw_dy[claw];
	k = lane_art[claw] << 2;
	if (strum_time) k += 2;
	f = lane_flip[claw] | 0x3186;
	if (f & 0x0800) {
		spr_add(px, py - 32, claw_pat[k], f);
		spr_add(px - 32, py - 32, claw_pat[k + 1], f);
	} else {
		spr_add(px - 32, py - 32, claw_pat[k], f);
		spr_add(px, py - 32, claw_pat[k + 1], f);
	}
}

void draw_notes(void)
{
	unsigned char i, k, lane, pal, n;
	int d;
	for (i = 0; i < 4; ++i) {
		if (!burst_age[i]) continue;
		lane_pos(burst_lane[i], 0);
		spr_add(px - 16, py - 16, burst_pat[(burst_age[i] - 1) >> 2], 0x1187);
		if (++burst_age[i] == 17) burst_age[i] = 0;
	}
	for (i = head; i != tail; i = (i + 1) & 31) {
		if (note_state[i] == N_DONE) continue;
		d = note_time[i] - song_pos;
		lane = note_lane[i];
		pal = lane_color[lane];
		if (zap_time) pal = 5;
		if (note_state[i] == N_MISS) pal = 13;
		if (note_state[i] != N_HOLD) {
			if (d < -OVERSHOOT) continue;
			lane_pos(lane, d);
			k = (lane_art[lane] << 4) + flight[depth_base + d];
			if (note_big[k])
				spr_add(px - 16, py - 16, note_pat[k], lane_flip[lane] | 0x1180 | pal);
			else
				spr_add(px - 8, py - 8, note_pat[k], lane_flip[lane] | 0x0080 | pal);
		}
		for (n = note_len[i] >> 1; n; --n) {	/* sustain trail */
			d += pair_frames;
			if (d > approach) break;
			if (d < 0) continue;
			lane_pos(lane, d);
			k = 0;
			if (d < 66) k = 1;
			if (d < 28) k = 2;
			spr_add(px - 8, py - 8, tail_pat[k], 0x0080 | pal);
		}
	}
}

void draw_hub(void)
{
	spr_add(112, 96, hub_pat[(anim >> 2) & 7], 0x1180 | (zap_time ? 5 : 7 + mult));
}

void draw_tube(void)
{
	unsigned char i;
	tube_shade(beat_count);
	lane_ramp[claw] = RAMP_CLAW + (claw & 1);
	for (i = 0; i < 12; ++i) {
		if (zap_time && ((anim + (i << 2)) & 15) < 4) lane_ramp[i] = RAMP_ZAP + (i & 1);
		if (lane_miss[i]) {
			--lane_miss[i];
			lane_ramp[i] = RAMP_MISS;
		}
		if (lane_flash[i]) {
			--lane_flash[i];
			lane_ramp[i] = RAMP_FLASH + 3 - (lane_flash[i] >> 2);
		}
	}
	if (hold_note != 255) lane_ramp[claw] = RAMP_HOLD;
	tube_colors(mus_theme, beat_phase);
}

void game_reset(unsigned char song)
{
	song_open(song);
	head = tail = 0;
	chart_done = started = 0;
	song_pos = -approach - 1;
	beat_phase = beat_frames - 1;
	beat_count = 0;
	claw = 2;
	claw_repeat = 1;
	strum_time = 0;
	memset(lane_flash, 0, 12);
	memset(lane_miss, 0, 12);
	memset(burst_age, 0, 4);
	burst_next = 0;
	hold_note = 255;
	score = streak = best_streak = hits = total = 0;
	mult = 1;
	rock = 30;
	zap = 0;
	zap_time = 0;
	old_pad = 0xFF;
	chart_ptr = mus_chart;
	chart_fetch();
	hud_dirty = HUD_SCORE | HUD_STREAK | HUD_ZAP | HUD_ROCK;
}

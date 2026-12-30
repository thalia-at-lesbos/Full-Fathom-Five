/* The tube. Its tiles never change: every frame we choose a color ramp for each
   lane and write 7 depth slices x 12 lanes straight into the palettes. */

#define RAMP_CLAW	8
#define RAMP_FLASH	10
#define RAMP_ZAP	14
#define RAMP_MISS	16
#define RAMP_HOLD	17
#define NUM_RAMPS	18

unsigned int tube_pal[192];
unsigned char lane_ramp[12];
unsigned char beat_frames;
unsigned char slice_at[7];		/* where each depth slice reads its color */
unsigned int slice_color[7];
unsigned char dst1_lo[12], dst1_hi[12], dst2_lo[12], dst2_hi[12];
unsigned char tc_bank;
unsigned int tc_base;
unsigned int spoke;
unsigned char theme_set;		/* first of the current song's four themes */

const unsigned char light[12] = { 0, 0, 2, 2, 4, 6, 6, 6, 4, 4, 2, 0 };

void tube_init(void)
{
	unsigned char i;
	unsigned int a;
	for (i = 0; i < 12; ++i) {	/* lane i is in palettes i and i-1 */
		a = (unsigned int) tube_pal + ((unsigned int) i << 5) + 2;
		if (i & 1) a += 14;
		dst1_lo[i] = a;
		dst1_hi[i] = a >> 8;
		if (i) a -= 32; else a += 11 * 32;
		dst2_lo[i] = a;
		dst2_hi[i] = a >> 8;
	}
	memset((unsigned char *) tube_pal, 0, 384);
}

/* A ramp is one beat of tube wall: 128 colors, 256 bytes, so an 8-bit index wraps
   around it by itself. Pick 7 colors per lane and store them in both its palettes. */
void tube_copy(void)
{
#asm
	tma3
	pha
	tma4
	pha
	lda	_tc_bank
	tam3
	inc	a
	tam4
	lda	#14
	sta	ram_tii_len
	stz	ram_tii_len+1
	lda	#low(_slice_color)
	sta	ram_tii_src
	lda	#high(_slice_color)
	sta	ram_tii_src+1
	lda	_tc_base
	sta	<__ptr
	clx
.tube_lane:
	lda	_lane_ramp, x
	clc
	adc	_tc_base+1
	sta	<__ptr+1
	ldy	_slice_at+0
	lda	[__ptr], y
	sta	_slice_color+0
	iny
	lda	[__ptr], y
	sta	_slice_color+1
	ldy	_slice_at+1
	lda	[__ptr], y
	sta	_slice_color+2
	iny
	lda	[__ptr], y
	sta	_slice_color+3
	ldy	_slice_at+2
	lda	[__ptr], y
	sta	_slice_color+4
	iny
	lda	[__ptr], y
	sta	_slice_color+5
	ldy	_slice_at+3
	lda	[__ptr], y
	sta	_slice_color+6
	iny
	lda	[__ptr], y
	sta	_slice_color+7
	ldy	_slice_at+4
	lda	[__ptr], y
	sta	_slice_color+8
	iny
	lda	[__ptr], y
	sta	_slice_color+9
	ldy	_slice_at+5
	lda	[__ptr], y
	sta	_slice_color+10
	iny
	lda	[__ptr], y
	sta	_slice_color+11
	ldy	_slice_at+6
	lda	[__ptr], y
	sta	_slice_color+12
	iny
	lda	[__ptr], y
	sta	_slice_color+13
	lda	_dst1_lo, x
	sta	ram_tii_dst
	lda	_dst1_hi, x
	sta	ram_tii_dst+1
	jsr	ram_tii
	lda	_dst2_lo, x
	sta	ram_tii_dst
	lda	_dst2_hi, x
	sta	ram_tii_dst+1
	jsr	ram_tii
	inx
	cpx	#12
	beq	.tube_done
	jmp	.tube_lane
.tube_done:
	pla
	tam4
	pla
	tam3
#endasm
}

const unsigned char slice_start[7] = { 18, 54, 92, 128, 164, 202, 238 };

/* phase: 0..beat_frames-1, where 0 puts the beat line on the rim. */
void tube_colors(unsigned char theme, unsigned char phase)
{
	unsigned int *p;
	unsigned int pos;
	unsigned char i;

	theme += theme_set;
	tc_bank = theme_bank[theme];
	tc_base = theme_addr[theme];
	pos = ((unsigned int) phase << 7) / beat_frames;
	pos <<= 1;
	for (i = 0; i < 7; ++i) slice_at[i] = slice_start[i] + pos;
	tube_copy();

	fc_bank = tc_bank;
	fc_src = tc_base + (NUM_RAMPS << 8) + pos;
	fc_dst = (unsigned int) &spoke;
	fc_len = 2;
	far_copy();
	p = tube_pal + 15;
	for (i = 0; i < 12; ++i) {
		*p = spoke;
		p += 16;
	}
	load_palette(0, tube_pal, 12);
}

/* Lit facets, with the light turning around the tube. */
void tube_shade(unsigned char turn)
{
	unsigned char i;
	while (turn >= 12) turn -= 12;
	for (i = 0; i < 12; ++i) {
		lane_ramp[i] = light[turn] + (i & 1);
		if (++turn == 12) turn = 0;
	}
}

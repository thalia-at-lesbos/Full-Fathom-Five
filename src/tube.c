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
unsigned char ramp_lo[NUM_RAMPS], ramp_hi[NUM_RAMPS];
unsigned char dst1_lo[12], dst1_hi[12], dst2_lo[12], dst2_hi[12];
unsigned char tc_bank;
unsigned int tc_base;
unsigned int spoke;
unsigned char theme_bank[4];
unsigned int theme_addr[4];

const unsigned char light[12] = { 0, 0, 2, 2, 4, 6, 6, 6, 4, 4, 2, 0 };

void tube_init(void)
{
	unsigned char i;
	unsigned int a;
	theme_bank[0] = BANK(theme0); theme_addr[0] = (unsigned int) theme0;
	theme_bank[1] = BANK(theme1); theme_addr[1] = (unsigned int) theme1;
	theme_bank[2] = BANK(theme2); theme_addr[2] = (unsigned int) theme2;
	theme_bank[3] = BANK(theme3); theme_addr[3] = (unsigned int) theme3;
	a = 0;
	for (i = 0; i < NUM_RAMPS; ++i) {
		ramp_lo[i] = a;
		ramp_hi[i] = a >> 8;
		a += RAMP_BYTES;
	}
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
	clx
.tube_lane:
	ldy	_lane_ramp, x
	clc
	lda	_tc_base
	adc	_ramp_lo, y
	sta	ram_tii_src
	lda	_tc_base+1
	adc	_ramp_hi, y
	sta	ram_tii_src+1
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
	bne	.tube_lane
	pla
	tam4
	pla
	tam3
#endasm
}

/* phase: 0..BEAT-1, where 0 puts the beat line on the rim. */
void tube_colors(unsigned char theme, unsigned char phase)
{
	unsigned int *p;
	unsigned char i;

	tc_bank = theme_bank[theme];
	tc_base = theme_addr[theme] + (unsigned int) phase * 14;
	tube_copy();

	fc_bank = tc_bank;
	fc_src = theme_addr[theme] + (NUM_RAMPS * RAMP_BYTES) + (phase << 1);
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

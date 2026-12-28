/* Sprites, frame timing and far-memory copies. */

unsigned char sat[512];		/* sprite table, sent to VRAM once per frame */
unsigned int *sat_ptr;
unsigned char sat_used, sat_prev;

unsigned char ticks;		/* video frames since the previous frame_sync() */
unsigned char last_irq;
unsigned char anim;		/* free-running frame counter */

unsigned char fc_bank;
unsigned int fc_src, fc_dst, fc_len;

/* Copy fc_len bytes from fc_bank:fc_src to RAM. */
void far_copy(void)
{
#asm
	tma3
	pha
	tma4
	pha
	lda	_fc_bank
	tam3
	inc	a
	tam4
	lda	_fc_src
	sta	ram_tii_src
	lda	_fc_src+1
	sta	ram_tii_src+1
	lda	_fc_dst
	sta	ram_tii_dst
	lda	_fc_dst+1
	sta	ram_tii_dst+1
	lda	_fc_len
	sta	ram_tii_len
	lda	_fc_len+1
	sta	ram_tii_len+1
	jsr	ram_tii
	pla
	tam4
	pla
	tam3
#endasm
}

void sat_upload(void)
{
#asm
	lda	#VDC_MAWR
	sta	<vdc_reg
	sta	VDC_AR
	stz	VDC_DL
	lda	#$7F
	sta	VDC_DH
	lda	#VDC_VWR
	sta	<vdc_reg
	sta	VDC_AR
	tia	_sat, VDC_DL, 512
#endasm
}

void spr_begin(void)
{
	sat_ptr = (unsigned int *) sat;
	sat_used = 0;
}

/* x and y are screen coordinates of the top-left corner. */
void spr_add(int x, int y, unsigned int pat, unsigned int attr)
{
	if (sat_used == 64) return;
	*sat_ptr++ = y + 64;
	*sat_ptr++ = x + 32;
	*sat_ptr++ = pat;
	*sat_ptr++ = attr;
	++sat_used;
}

void spr_end(void)
{
	unsigned char n;
	for (n = sat_used; n < sat_prev; ++n) {
		*sat_ptr = 0;
		sat_ptr += 4;
	}
	sat_prev = sat_used;
}

/* Finish the frame. "ticks" says how much time really passed, so the music and
   the notes stay in step even if a frame runs long. */
void frame_sync(void)
{
	spr_end();
	vsync();
	sat_upload();
	ticks = irq_cnt - last_irq;
	last_irq += ticks;
	if (ticks > 8) ticks = 1;	/* we were loading, not running late */
	++anim;
}

void text(unsigned char x, unsigned char y, char *s, unsigned char pal)
{
	set_font_pal(pal);
	put_string(s, x, y);
}

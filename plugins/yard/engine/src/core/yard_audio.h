#ifndef YARD_AUDIO_H
#define YARD_AUDIO_H
#include <gb/gb.h>

enum {
    Y_SELECT, Y_JUMP, Y_STEP, Y_DODGE, Y_STAR, Y_BUMP,
    Y_LAUNCH, Y_LAND, Y_SHIELD, Y_COMBO, Y_PAUSE,
    Y_WALK, Y_ROLL, Y_GROWL
};
/* Themes 0..3 and 9..12 are the eight yards. 4 picker, 5 high five,
   6 win, 7 pause, 8 retry, 13 bonus. */
void yard_music(uint8_t theme) BANKED;
/* Stage is the zero-based yard (0..7). Flags are bit 0 powered, bit 1
   low time, bit 2 personal high five, bit 3 fast incoming fruit. */
void yard_mix(uint8_t stage, uint8_t flags, uint8_t hero) BANKED;
void yard_sound(uint8_t cue) BANKED;
void yard_tick(void) BANKED;
#endif

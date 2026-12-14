#pragma bank 255
#include "yard_audio.h"

/* One pitch table serves pulse lead, pulse cues and the octave-lower wave bass.
   Each entry is 2048 - round(131072 / Hz). */
static const uint16_t pitch[] = {
    1046,1102,1155,1205,1253,1297,1339,1379,1417,1452,1486,1517,
    1547,1575,1602,1627,1650,1673,1694,1714,1732,1750,1767,1783,
    1798,1812,1825,1837,1849,1860,1871,1881,1890,1899,1907,1915,
    1923,1930,1936,1943,1949,1954,1959,1964,1969,1974,1978,1982
};
enum {
    C3,Cs3,D3,Ds3,E3,F3,Fs3,G3,Gs3,A3,As3,B3,
    C4,Cs4,D4,Ds4,E4,F4,Fs4,G4,Gs4,A4,As4,B4,
    C5,Cs5,D5,Ds5,E5,F5,Fs5,G5,Gs5,A5,As5,B5,
    C6,Cs6,D6,Ds6,E6,F6,Fs6,G6,Gs6,A6,As6,B6, R=255
};

/* One row per bar. R lets a pluck decay into the space before the next one.
   The opening four-note call returns in the selection and victory themes. */
static const uint8_t tune[][8] = {
    /* Moonlit shuffle */
    {E5, R, D5,G4, R,C5, R,A4}, {G4, R, R,C5,D5, R, E5, R},
    {F5, R, E5,A4, R,D5, R,C5}, {B4, R,G4, R, R,A4, B4,D5},
    {E5, R, D5,G4, R,C5,E5, R}, {G5, R, R,E5, R,D5, C5, R},
    {A4,C5, R, D5, R, R,B4,G4}, {C5, R, R, R, R,G4, A4,C5},
    /* The firefly hop */
    { R, E5,A4, R,C5, R, D5, R}, {E5, R, R,D5, R,C5, B4, R},
    { R, D5,G4, R,B4, R,C5, R}, {D5, R, R, B4, R, R, G4, R},
    { R, C5,F4, R,A4, R, B4,C5}, { R, A4, R, R, E5, R, C5, R},
    {B4, R, E4, R, R,Gs4,B4, R}, {A4, R, R, C5, R, R, R,D5},
    /* Lantern race */
    {B4, D5, R, R,G5, R,D5, R}, {E5, R, R,B4, R,D5,E5, R},
    {G5, R,E5, R, R,D5, C5, R}, {A4, R, D5, R, R, A4,C5,D5},
    {B4, D5, R, R,G5, R,A5, R}, {B5, R, R,G5, R, D5, E5, R},
    {C5, R,D5,E5, R, D5, A4, R}, {G4, R, R, B4, R, R, R,D5},
    /* Bells on ice */
    {D5, R, R,A5, R,Fs5, R, R}, {E5, R, D5, R, B4, R, R,A4},
    {G4, B4, R,D5, R, E5, R, R}, {Cs5, R, R, R, A4, R, R,Cs5},
    {D5, R, R,Fs5, R, A5, R, R}, {B5, R,A5, R,Fs5, R, R,D5},
    {E5, R,Fs5,G5, R, E5,Cs5, R}, {D5, R, R, R, R, R, R, A4},
    /* Family roll call */
    {E5, R,D5,G4, R,C5, R, R}, { R,A4, C5, R, E5, R, R, R},
    {D5, R, C5,F4, R,A4, R, R}, { R,G4, A4, R, D5, R, R, R},
    {E5, R, D5,G4, R,C5, R,E5}, {A5, R, G5, R, R, E5, R, R},
    {F5, R,E5, R, D5, R, B4, R}, {C5, R, R, R, R, R, R, R},
    /* Playground. The second phrase answers the first one an octave up. */
    {C5,A4, R,F4, R, A4, C5, R}, {D5, R,F5, R, D5, R,C5, R},
    {As4, R,D5, R,F5, R,D5, C5}, {G4, R, R, R, R, E4, G4,A4},
    {C6,A5, R,F5, R, C5, F5, R}, {D5, R,F5, R, A5, R,G5, R},
    {F5, R,D5, R,C5, R, G4, E4}, {F4, R, R,C5, R, R, R, R},
    /* Construction fort. Short notes alternate with the bass like wood blocks. */
    {D4, R, R,A4, R,C5, D5, R}, { R, F5, R, D5, R,C5, A4, R},
    {As4, R,F4, R, R, D5, R,As4}, {G4, R, R,E4, R,G4, C5, R},
    {D4, R, R,A4, R,C5, D5, F5}, { R, E5, R, C5, R, G4, R, R},
    {G4,As4, R,D5, R, E5, R,Cs5}, {D5, R, R,A4, R, R, R, R},
    /* Rooftops. A floating melody over a syncopated climbing bass. */
    {E5, R, R, R, D5, R,C5, R}, {G4, R, R, C5, R, E5, R, R},
    {A5, R, R, G5, R, E5, R,D5}, {C5, R, R, R, R, A4,C5,D5},
    {E5, R, R, R, G5, R, R,B5}, {C6, R, R, A5, R, G5, R, R},
    {D5, R, R, F5, E5, R, D5, R}, {C5, R, R, R, R, R, G4,C5},
    /* Gorilla Kingdom. The family call returns as a march. */
    {E5, R,D5,G4, C5, R,G4, R}, {E5, R, G5, R,C6, R, G5, R},
    {F5, R,E5,A4, D5, R, A4, R}, {G5, R, D5, R,B4, R, R, D5},
    {E5, R, D5,G4, C5, R, E5, G5}, {A5, R, E5, R,C5, R, D5, E5},
    {F5, R, D5, R, G5, R, B5, R}, {C6, R, G5, R, C5, R, R, R},
    /* Bonus. Shorter, four-bar loop in A major. */
    {Cs5,E5, R,A5, R, E5, R,Cs5}, {D5, R,Fs5, R,A5, R,Fs5,D5},
    {E5, R, B4, R,Gs4,B4, D5, E5}, {A5, R,E5,Cs5, A4, R, R, R}
};
/* A single bar per player, in Kaia, Max, Mom and Dad order. */
static const uint8_t high_five[][8] = {
    {C5,E5,G5, R, A5,G5,C6, R},
    {G4,C5, R,G5, C6, R,G5, R},
    {E5, R,G5,A5, G5,E5,C5, R},
    {C4,G4,C5, R, G4, R,C5, R}
};
static const uint8_t finale[][8] = {
    {E5, R,D5,G4, R, C5,E5,G5}, {A5, R, G5,B5, C6, R, R, R},
    {E5, R,C5, R, G4, A4, R, R}
};
static const uint8_t harmony[][8] = {
    {C4,A3,D4,G3,C4,A3,F3,C4},
    {A3,A3,G3,G3,F3,F3,E3,A3},
    {G3,E3,C4,D4,G3,E3,D4,G3},
    {D4,B3,G3,A3,D4,B3,A3,D4},
    {C4,A3,F3,G3,C4,A3,G3,C4},
    {F3,D4,As3,C4,F3,D4,C4,F3},
    {D4,D4,As3,C4,D4,C4,A3,D4},
    {A3,C4,F3,C4,E3,F3,G3,C4},
    {C4,C4,D4,G3,C4,A3,G3,C4},
    {A3,D4,E3,A3}
};
static const uint8_t bass_offset[][8] = {
    {0,R,7,R,12,R,7,R}, {0,R,R,12,R,R,7,R},
    {0,R,12,R,7,R,R,12}, {0,R,R,7,12,R,R,R},
    {0,R,R,R,7,R,R,R}, {0,R,12,R,7,12,R,R},
    {0,7,R,R,12,R,0,R}, {0,R,R,7,R,12,R,R},
    {0,R,7,R,0,R,12,R}, {0,R,7,12,R,7,R,R}
};
static const uint8_t wave[16] = {
    0x89,0xbd,0xef,0xfe,0xdc,0xba,0xaa,0x99,
    0x76,0x42,0x10,0x01,0x23,0x45,0x55,0x66
};
/* Loops occupy consecutive groups of eight bars. Jingles live separately
   so entering and leaving power mode never resets the play position. */
static const uint8_t speed[] = {14,13,12,15,16,9,10,0,11,13,14,13,12,10};
static const uint8_t duty[] = {0x40,0x80,0x40,0,0x80,0x40,0x80,0x80,0x80,0x40,0,0x80,0x40,0};
static uint8_t theme,beat,wait_frames,paused_theme,playing,bass_time;
static uint8_t effect,cue_delay,part,alternator;
static uint8_t surface,mix_flags,featured,roll_wait,walk_wait,noise_time,loop_id;

void yard_mix(uint8_t stage,uint8_t flags,uint8_t hero) BANKED {
    surface=stage&7;
    mix_flags=flags;
    if(flags&4)featured=hero&3;
}

void yard_music(uint8_t song) BANKED {
    uint8_t resume = (theme==7 && paused_theme==song && (song<4 || song>=9));
    if(song==4 && theme==4 && playing)return;
    if(song==7 && theme!=7)paused_theme=theme;
    NR52_REG=0x80;
    NR51_REG=0;
    NR50_REG=0x77;
    NR10_REG=0;
    NR12_REG=NR22_REG=NR42_REG=0;
    NR30_REG=NR32_REG=0;
    if(song!=7) {
        for(uint8_t i=0;i<16;++i)AUD3WAVE[i]=wave[i];
        NR30_REG=0x80;
    }
    NR51_REG=0xff;
    if(!resume)beat=wait_frames=0;
    if(song>=4 && song<=6)mix_flags=0;
    else if(song==8 || (song==13 && !resume))mix_flags=0;
    theme=song;
    loop_id=song<5?song:(song>=9?song-4:255);
    playing=song!=7;
    walk_wait=roll_wait=noise_time=0;
    bass_time=cue_delay=0;
}

static void noise(uint8_t envelope,uint8_t color) {
    NR41_REG=0;
    NR42_REG=envelope;
    NR43_REG=color;
    NR44_REG=0x80;
}

static void play_beat(void) {
    uint8_t bar=beat>>3, step=beat&7;
    uint8_t powered=mix_flags&1;
    uint8_t note,root=0,last=64;
    uint8_t timbre=duty[theme];
    uint8_t envelope=step&1 ? 0x42 : 0x52;
    uint16_t period;
    if(loop_id!=255) {
        note=tune[(loop_id<<3)+bar][step];
        root=harmony[loop_id][bar];
        if(theme==13)last=32;
        if(powered) {
            // Brassier lead and a high answering pluck in the gaps.
            timbre=(timbre==0x80)?0x40:0x80;
            if(note==R && (step&1)) {
                note=root+((step&2)?24:19);
                envelope=0x31;
            }
        }
    } else {
        envelope=0x82;
        last=theme==6?16:8;
        if(theme==5)note=high_five[featured][step];
        else note=finale[theme==6?bar:2][step];
    }
    if(note!=R) {
        period=pitch[note];
        NR11_REG=timbre;
        NR12_REG=envelope;
        NR13_REG=(uint8_t)period;
        NR14_REG=0x80|(period>>8);
    }
    if(loop_id!=255) {
        note=bass_offset[loop_id][step];
        if(note!=R)note+=root;
        if(!noise_time) {
            if(step==2 || step==6)noise(0x31,theme==10?0x4b:0x35);
            else if(!(step&3))noise(0x31,theme==12?0x65:0x64);
            else if(powered || theme==2 || step==7)noise(0x11,0x22);
        }
    } else {
        note=(step&1) ? R : (theme==8 ? A3 : C4);
    }
    if(note!=R) {
        period=pitch[note];
        NR32_REG=0x40;
        NR33_REG=(uint8_t)period;
        NR34_REG=0x80|(period>>8);
        bass_time=16;
    }
    wait_frames=speed[theme];
    if(theme==0 || theme==9)wait_frames+=(step&1)?-2:2;
    if(mix_flags&2)wait_frames-=2;
    if(++beat==last) {
        beat=0;
        if(loop_id==255)playing=0;
    }
}

/* Separate pulse voice. Priority prevents a footfall canceling a reward.
   The jump and bump bend continuously, with a single envelope attack. */
typedef struct {
    uint8_t priority, interval, envelope, notes[6];
} Cue;
static const Cue cues[] = {
    {2,4,0x72,{G5,C6,R}},
    {3,2,0x93,{C4,F4,A4,C5,E5,R}},
    {1,3,0x41,{G4,R}},
    {4,4,0x81,{E5,B5,R}},
    {5,4,0x82,{C5,G5,C6,R}},
    {6,3,0xa3,{F4,D4,A3,E3,C3,R}},
    {2,4,0x61,{C4,G3,R}},
    {1,3,0x41,{C3,R}},
    {5,4,0x72,{A4,E5,A5,E5,A5,R}},
    {5,3,0x82,{G4,B4,D5,G5,B5,R}},
    {7,5,0x72,{A5,E5,R}},
    /* Walk and roll use the percussion channel only. */
    {0,0,0,{R}}, {0,0,0,{R}},
    {2,3,0x72,{G3,C4,Fs3,E3,C3,R}}
};
static void play_cue(void) {
    const Cue *cue=&cues[effect];
    uint8_t note=cue->notes[part];
    uint16_t period;
    if(note==R)return;
    if(effect==Y_STEP && (++alternator&1))note=C5;
    period=pitch[note];
    if(part && (effect==Y_JUMP || effect==Y_BUMP || effect==Y_GROWL)) {
        NR23_REG=(uint8_t)period;
        NR24_REG=period>>8;
    } else {
        NR21_REG=(effect==Y_BUMP || effect==Y_LAND)?0x80:0x40;
        NR22_REG=cue->envelope;
        NR23_REG=(uint8_t)period;
        NR24_REG=0x80|(period>>8);
    }
    ++part;
    cue_delay=cue->interval;
}

/* Grass, timber, asphalt, packed snow, rubber, planks, tiles, stone. */
static const uint8_t tread[]={0x55,0x5a,0x43,0x33,0x4b,0x59,0x39,0x65};
void yard_sound(uint8_t cue) BANKED {
    if(cue==Y_WALK) {
        if(!walk_wait && !noise_time) {
            noise(0x21,tread[surface]);
            walk_wait=7;
            noise_time=2;
        }
        return;
    }
    if(cue==Y_ROLL) {
        if(!roll_wait && !noise_time) {
            uint8_t fast=mix_flags&10;
            noise(fast?0x32:0x22,fast?0x5c:0x6c);
            roll_wait=fast?9:15;
            noise_time=3;
        }
        return;
    }
    if(cue_delay && cues[effect].priority>cues[cue].priority)return;
    effect=cue;
    part=0;
    if(cue==Y_BUMP){noise(0x62,0x56);noise_time=6;}
    else if(cue==Y_LAND){noise(0x31,tread[surface]);noise_time=3;}
    else if(cue==Y_GROWL){noise(0x43,0x65);noise_time=8;}
    play_cue();
}
void yard_tick(void) BANKED {
    if(noise_time)--noise_time;
    if(roll_wait)--roll_wait;
    if(walk_wait)--walk_wait;
    if(cue_delay && !--cue_delay)play_cue();
    if(bass_time) {
        --bass_time;
        if(bass_time==8)NR32_REG=0x60;
        if(!bass_time)NR32_REG=0;
    }
    if(playing && (!wait_frames || !--wait_frames))play_beat();
}

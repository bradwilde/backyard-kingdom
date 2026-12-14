#pragma bank 255
#include <string.h>
#include "kingdom.h"
#include "system.h"

/* GB Studio stores its three data banks in banks 0..2. Keep two generations
   in bank 3, so power loss mid-write still leaves one verified table. */
typedef struct {
    uint16_t points;
    uint8_t hero;
    char tag[3];
} Entry;
typedef struct {
    Entry leaders[4];
    Entry personal[4];
} League;
static League leagues[2];
static uint8_t seq, slot;
static const char tags[4][4]={"KAI","MAX","MOM","DAD"};
static const char family[4][5]={"KAIA","MAX","MOM","DAD"};
static const char glyphs[]=" ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!?<>-.";

#define COPY0 ((volatile uint8_t *)0xB800u)
#define COPY1 ((volatile uint8_t *)0xB900u)
#define PAYLOAD 5
#define END_DATA (PAYLOAD+sizeof(leagues))

static uint16_t crc(const volatile uint8_t *base){
    uint16_t v=0xffffu;
    for(uint8_t i=1;i<END_DATA;i++){
        v^=(uint16_t)base[i]<<8;
        for(uint8_t bit=0;bit<8;bit++){
            if(v&0x8000u)v=(v<<1)^0x1021u;
            else v<<=1;
        }
    }
    return v;
}
static uint8_t valid(const volatile uint8_t *base){
    return base[0]=='B' && base[1]=='K' && base[2]=='A' && base[3]==1 &&
        crc(base)==(base[END_DATA]|((uint16_t)base[END_DATA+1]<<8));
}
static void restore(void){
    uint8_t old=_current_ram_bank;
    ENABLE_RAM_MBC5;
    SWITCH_RAM_BANK(3,RAM_BANKS_ONLY);
    uint8_t a=valid(COPY0),b=valid(COPY1);
    slot=0;seq=0;
    if(a || b){
        if(b && (!a || (uint8_t)(COPY1[4]-COPY0[4])<128))slot=1;
        const volatile uint8_t *base=slot?COPY1:COPY0;
        seq=base[4];
        for(uint8_t i=0;i<sizeof(leagues);i++)((uint8_t *)leagues)[i]=base[PAYLOAD+i];
    }else memset(leagues,0,sizeof(leagues));
    SWITCH_RAM_BANK(old,RAM_BANKS_AND_FLAGS);
}
static void commit(void){
    uint8_t old=_current_ram_bank;
    SWITCH_RAM_BANK(3,RAM_BANKS_ONLY);
    volatile uint8_t *base=slot?COPY0:COPY1;
    base[0]=0;
    base[1]='K';base[2]='A';base[3]=1;base[4]=++seq;
    for(uint8_t i=0;i<sizeof(leagues);i++)base[PAYLOAD+i]=((uint8_t *)leagues)[i];
    uint16_t sum=crc(base);
    base[END_DATA]=(uint8_t)sum;
    base[END_DATA+1]=sum>>8;
    base[0]='B';
    SWITCH_RAM_BANK(old,RAM_BANKS_AND_FLAGS);
}
static void text_at(uint8_t x,uint8_t y,const char *msg){
    while(*msg && x<20){
        const char *g=glyphs;
        while(*g && *g!=*msg)++g;
        set_bkg_tile_xy(x++,y,g-glyphs);
        ++msg;
    }
}
static void points_at(uint8_t x,uint8_t y,uint16_t n){
    for(uint8_t i=0;i<5;i++){
        set_bkg_tile_xy(x+4-i,y,27+n%10);
        n/=10;
    }
}
static void backdrop(void){
    yard_load(8);
    DISPLAY_OFF;
    VBK_REG=1;
    fill_bkg_rect(0,7,20,11,5);
    VBK_REG=0;
    fill_bkg_rect(0,7,20,11,0);
}
static void note(const char *tag){
    League *l=&leagues[s.arcade];
    Entry e;
    e.hero=s.hero;e.points=s.score;
    memcpy(e.tag,tag,3);
    if(e.points>l->personal[s.hero].points)l->personal[s.hero]=e;
    for(uint8_t i=0;i<4;i++){
        if(e.points<=l->leaders[i].points)continue;
        for(uint8_t j=3;j>i;j--)l->leaders[j]=l->leaders[j-1];
        l->leaders[i]=e;
        break;
    }
    commit();
}
static void letters(const char *tag,uint8_t cursor){
    for(uint8_t i=0;i<3;i++){
        uint8_t x=6+3*i;
        set_bkg_tile_xy(x,11,tag[i]-'A'+1);
        set_bkg_tile_xy(x,10,cursor==i?190:0);
        set_bkg_tile_xy(x,12,cursor==i?191:0);
    }
}
void yard_initials(void) BANKED {
    uint8_t cursor=0;
    char tag[3];
    memcpy(tag,tags[s.hero],3);
    restore();
    backdrop();
    if(s.duo)text_at(3,7,s.turn?"P2 INITIALS":"P1 INITIALS");
    else text_at(6,7,"INITIALS");
    text_at(4,9,family[s.hero]);
    points_at(11,9,s.score);
    letters(tag,cursor);
    text_at(2,14,"< >  PICK LETTER");
    text_at(2,15,"UP DOWN  CHANGE");
    text_at(1,17,"A SAVE  B DEFAULT");
    DISPLAY_ON;
    for(;;){
        yard_read();
        uint8_t keys=s.pressed;
        if(keys&(J_A|J_START|J_B)){
            note((keys&J_B)?tags[s.hero]:tag);
            yard_sound(Y_STAR);
            return;
        }
        if(keys&J_RIGHT)cursor=cursor==2?0:cursor+1;
        else if(keys&J_LEFT)cursor=cursor?cursor-1:2;
        else if(keys&J_UP)tag[cursor]=tag[cursor]=='Z'?'A':tag[cursor]+1;
        else if(keys&J_DOWN)tag[cursor]=tag[cursor]=='A'?'Z':tag[cursor]-1;
        else continue;
        letters(tag,cursor);yard_sound(Y_SELECT);
    }
}
static void list_scores(uint8_t mode,uint8_t personal){
    text_at(2,7,mode?"< ARCADE RECORDS >":"< FAMILY RECORDS >");
    text_at(1,9,personal?"PLAYER  TAG  BEST ":"NO NAME TAG  SCORE");
    for(uint8_t i=0;i<4;i++){
        Entry *e=personal?&leagues[mode].personal[i]:&leagues[mode].leaders[i];
        uint8_t row=10+i;
        fill_bkg_rect(0,row,20,1,0);
        if(!personal)set_bkg_tile_xy(1,row,28+i);
        if(personal)text_at(1,row,family[i]);
        else if(e->points)text_at(4,row,family[e->hero&3]);
        if(e->points){
            for(uint8_t j=0;j<3;j++)set_bkg_tile_xy(9+j,row,e->tag[j]-'A'+1);
            points_at(14,row,e->points);
        }else text_at(9,row,"---  -----");
    }
    text_at(1,15,personal?"SELECT  SHOW TOP 4":"SELECT  BEST EACH ");
    text_at(7,17,"B BACK");
}
void yard_rank(void) BANKED {
    uint8_t mode=s.arcade,personal=0;
    restore();
    backdrop();
    list_scores(mode,personal);
    DISPLAY_ON;
    for(;;){
        yard_read();
        if(s.pressed&(J_START|J_A|J_B))return;
        if(s.pressed&J_SELECT)personal^=1;
        else if(s.pressed&(J_LEFT|J_RIGHT|J_UP|J_DOWN))mode^=1;
        else continue;
        list_scores(mode,personal);
        yard_sound(Y_SELECT);
    }
}

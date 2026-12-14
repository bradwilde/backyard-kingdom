#ifndef KINGDOM_H
#define KINGDOM_H
#include <gb/gb.h>
#include <gb/cgb.h>
#include <stdint.h>
#include "yard_audio.h"
enum { NORMAL, BROKEN, HANG, DOUBLE, LIFT };
enum { BAT=1, SHOES, BUBBLE, FREEZE, GOLD, HEART_UP };
enum { FREE=0, DONE=1, RETRY=2, OFF=255, TOP=3, COUNT=4 };
enum { IDLE, WAVE, THROW, POUND, STOMP, LAUGH, ALERT, DEFEAT };
typedef struct {
    uint8_t left[4],right[4],rung[6],kind[6],gap,lo,hi,start,goal,stars[3],power_y,power_x;
    int8_t slope[4];
} Board;
typedef struct {
    uint8_t x,y,f,dir,drop,warn,style,hit,speed,turn;
} Roller;
typedef struct {
    Board map;
    uint8_t hero,stage,arcade,lap,lives,turn,duo,demo;
    uint8_t held,pressed,phase,seconds,frame;
    uint8_t x,y,f,face,step,climb,lad,top,jump,buffer,spring,fall,land,skid;
    int8_t glide;
    uint8_t immunity,stun,checkpoint,highest,stars,combo,chain,hits;
    uint8_t power,duration,shield,used,secret,smack;
    uint8_t swing,tilt,bridge,crack,wind;
    uint8_t pose,pose_time,launch,serial,shake,burst,phase_id;
    uint8_t pop,xp,yp,amount,fx,fx_x,fx_y,clean,near,air_count,dirty;
    uint16_t score;
    Roller balls[COUNT];
    uint8_t pest_x,pest_y,pest_f,pest_move,pest_active,pest_dir;
    uint8_t rung_lock,assist;
} Yard;
extern Yard s;
static const uint8_t heights[]={0,3,5,7,9,11,13,14,15,16,17,18,18,19,19,19,19,19,19,18,18,17,16,15,14,13,11,9,7,5,3,0};
static inline uint8_t delta(uint8_t a,uint8_t b){return a>b?a-b:b-a;}
static inline uint8_t ground(uint8_t f,uint8_t x){
    int8_t a=s.map.slope[f], dy=(int8_t)(x>>4)-5;
    return 128-32*f+(a?(a>0?dy:-dy):0);
}
static inline uint8_t spring_x(uint8_t f){return f==0?83:f==1?53:114;}
static inline uint8_t elevator(uint8_t i){
    uint8_t t=(s.phase+(i?64:0))&127;
    return t<32?0:(t<64?t-32:(t<96?32:128-t));
}
static inline uint8_t lift_y(uint8_t i){
    uint8_t low=ground(i>>1,s.map.rung[i]);
    uint8_t rise=elevator(i);
    return rise==32?ground(1+(i>>1),s.map.rung[i]):low-rise;
}
static inline uint8_t missing(void){
    return s.map.gap!=OFF && (s.stage<5 || (s.stage==5?s.bridge:s.crack>20));
}
static inline void event_pose(uint8_t pose,uint8_t time){
    s.pose=pose;s.pose_time=time;
}
void yard_physics(void) BANKED;
void yard_seed(void) BANKED;
void yard_traffic(void) BANKED;
void yard_environment(void) BANKED;
void yard_items(void) BANKED;
void yard_hit(void) BANKED;
void yard_points(uint16_t amount) BANKED;
void yard_frame(void) BANKED;
void yard_party(uint8_t t) BANKED;
void yard_load(uint8_t id) BANKED;
void yard_picker(uint8_t mode,uint8_t load) BANKED;
uint8_t yard_pause(uint8_t bonus) BANKED;
void yard_hud(void) BANKED;
void yard_actor(uint8_t x,uint8_t y,uint8_t pose,uint8_t flip) BANKED;
void yard_flush(void) BANKED;
void yard_read(void) BANKED;
void yard_rank(void) BANKED;
void yard_initials(void) BANKED;
#endif

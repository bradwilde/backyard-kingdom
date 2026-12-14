#pragma bank 255
#include "kingdom.h"

static uint8_t open_lane(uint8_t f) {
    for(uint8_t i=0;i<COUNT;i++)if(s.balls[i].f==f)return 0;
    return 1;
}
static void spawn(Roller *p,uint8_t f,uint8_t x){
    p->f=f;p->x=x;p->y=ground(f,x);
    p->style=++s.serial;
    p->dir=(s.stage^f^1)&1;
    p->warn=p->drop=p->hit=p->turn=p->speed=0;
}
void yard_seed(void) BANKED {
    for(uint8_t i=0;i<COUNT;i++)s.balls[i].f=OFF;
    // Bottom hazard approaches from across the yard.
    spawn(&s.balls[0],0,s.stage&1?32:128);
    s.balls[0].dir=s.stage&1;
    spawn(&s.balls[1],2,s.stage&1?100:60);
    // Family starts with a clear first landing, even in the later yards.
    if(s.arcade)spawn(&s.balls[2],1,s.stage&1?56:108);
    s.launch=s.arcade?54:120;
    s.pest_f=1;s.pest_x=s.stage&1?24:136;
    s.pest_y=ground(1,s.pest_x);
    s.pest_active=s.stage==1 || s.stage==4 || s.stage==6 || s.stage==7;
    s.pest_dir=s.stage&1;
}
// Floating rewards use 50-point units, including every bonus and multiplier.
static void reward(uint8_t units){
    s.amount=s.power==GOLD?units*2:units;s.pop=23;s.xp=s.x;s.yp=s.y>39?s.y-36:6;
    yard_points(units*50u);
}
void yard_hit(void) BANKED {
    if(s.immunity||s.stun||s.demo)return;
    if(s.shield){
        s.shield=0;s.dirty=1;s.immunity=55;
        yard_sound(Y_SHIELD);reward(2);
        return;
    }
    if(s.arcade && s.lives)--s.lives;
    s.immunity=s.arcade?80:(s.hits?160:104);
    s.hits=1;
    s.jump=s.buffer=s.combo=s.chain=s.glide=0;
    s.y=ground(s.f,s.x);s.stun=17;s.shake=5;
    event_pose(LAUGH,32);s.dirty=1;
    yard_sound(Y_BUMP);
}
static uint8_t touch(uint8_t x,uint8_t bottom){
    if(s.stun||s.fall||s.climb||s.spring||s.demo)return 0;
    uint8_t gap=delta(s.x,x);
    if(s.power==BAT && gap<20){
        s.smack=12;reward(4);yard_sound(Y_DODGE);return 1;
    }
    if(gap>8)return 0;
    if(s.jump && s.y+8<=bottom){
        // A slow roller can take longer than a standing jump to pass the
        // player's centre. Count a clear jump as soon as its edge passes.
        if(!s.arcade || gap<=3){
            if(s.seconds){
                if(s.chain && s.combo<3)++s.combo;
                s.chain=146;
                ++s.air_count;
                uint8_t units=2u<<s.combo;
                if(s.air_count>1)units+=10;
                if(bottom-s.y<=11){++units;++s.near;}
                reward(units);
            }
            s.fx=10;s.fx_x=x;s.fx_y=bottom;
            yard_sound(s.combo?Y_COMBO:Y_DODGE);
            return 1;
        }
    }else if(!s.immunity){
        yard_hit();
        return 1;
    }
    return 0;
}
static void drop(Roller *p) {
    p->drop=1;p->turn=0;p->speed=0;
    --p->f;p->dir=(s.stage^p->f^1)&1;
}
static void advance(Roller *p){
    uint8_t f=p->f;
    if(p->drop){
        uint8_t target=ground(f,p->x);
        p->y+=1+(p->drop>>2)+(s.stage==2);
        if(p->y<target){++p->drop;return;}
        p->drop=0;p->y=target;p->hit=12;
    }else if(p->warn){
        if(!--p->warn)drop(p);
        return;
    }else{
        // Arcade measures quarter pixels. Family uses eighths, so the
        // player has longer to react without slowing any input or timers.
        uint8_t speed=4+s.lap+(s.stage==2);
        if(s.map.slope[f] && (s.map.slope[f]>0)==p->dir){
            if(++p->hit>64)p->hit=65;
            speed+=p->hit>>5;
        }
        if(s.stage==7){
            uint8_t beat=(s.phase+p->style*16)&63;
            if(beat<14)speed=0;
            else if(beat<30)speed=(s.arcade?7:6)+s.phase_id;
        }
        p->speed+=speed;
        uint8_t dx;
        if(s.arcade){dx=p->speed>>2;p->speed&=3;}
        else{dx=p->speed>>3;p->speed&=7;}
        uint8_t end=p->dir?s.map.right[f]+4:s.map.left[f]-4;
        if(delta(end,p->x)<=dx)p->x=end;
        else if(p->dir)p->x+=dx;else p->x-=dx;
        if(p->x==end){
            if(!f){p->f=OFF;return;}
            if(p->x+4<s.map.left[f-1] || p->x>s.map.right[f-1]+4){
                p->dir^=1;p->turn=1;
            }else if(open_lane(f-1))p->warn=s.arcade?4:18;
            else if(!p->turn && s.stage>1){p->dir^=1;p->turn=1;}
        }else if(f && s.map.gap==f && missing() && p->x>s.map.lo && p->x<s.map.hi){
            if(open_lane(f-1)){drop(p);return;}
            p->x=p->dir?s.map.lo:s.map.hi;
            p->dir^=1;
        }else if(f && open_lane(f-1)){
            uint8_t i=(f-1)*2+((p->style>>1)&1);
            if((s.stage || s.arcade) && s.map.kind[i]==NORMAL && delta(p->x,s.map.rung[i])<=1 &&
               (((p->style+f)&1) || (s.arcade && delta(p->x,s.x)<30))){
                p->x=s.map.rung[i];p->warn=s.arcade?18:42;
            }
        }
        p->y=ground(f,p->x);
        if(f!=TOP && (s.stage==4||s.stage==1))p->y-=heights[(s.phase+8*p->style)&31]>>2;
        else if(f!=TOP && p->hit && p->hit<=12 && !s.map.slope[f])p->y-=heights[(--p->hit)*2]>>2;
    }
    if(f==s.f && touch(p->x,p->y))p->f=OFF;
}
static void critter(void){
    if(!s.pest_active)return;
    uint8_t f=s.pest_f;
    if(s.pest_move){
        s.pest_y+=s.pest_move==1?-1:1;
        if(s.pest_y==ground(f,s.pest_x))s.pest_move=0;
        return;
    }
    if(!(s.phase&1)){
        if(s.pest_x<=s.map.left[f])s.pest_dir=1;
        if(s.pest_x>=s.map.right[f])s.pest_dir=0;
        if(s.pest_dir)++s.pest_x;else --s.pest_x;
        s.pest_y=ground(f,s.pest_x);
        if(s.f==f && !(s.phase&63))s.pest_dir=s.x>s.pest_x;
        if(f==s.map.gap && missing() && s.pest_x>s.map.lo && s.pest_x<s.map.hi){
            // When a roof tile breaks, the beetle falls with it.
            s.pest_move=2;s.pest_f=f-1;
            return;
        }
        for(uint8_t i=2;i<4;i++)if(s.map.kind[i]==NORMAL && s.pest_x==s.map.rung[i] &&
                ((f==1 && s.f>=2)||(f==2 && s.f<2))){
            s.pest_move=f==1?1:2;s.pest_f=3-f;
            return;
        }
    }
    if(f==s.f && touch(s.pest_x,s.pest_y))s.pest_active=0;
}
void yard_traffic(void) BANKED {
    if(s.pose_time && !--s.pose_time)s.pose=IDLE;
    if(s.power==FREEZE)return;
    // Collecting the last star disarms hazards on this very frame.
    if(s.stage==7 && s.stars==7){
        s.pest_active=0;
        for(uint8_t i=0;i<COUNT;i++)s.balls[i].f=OFF;
        return;
    }
    // Check after movement so a jump on the contact frame can clear the swing.
    if(s.stage==1 && s.f==1 && !s.demo && !s.climb && !s.fall && !s.spring &&
        !s.jump && delta(s.x,58+s.swing)<7)yard_hit();
    critter();
    Roller *empty=0;
    // Extra travel time must not leave a roller on every floor.
    uint8_t limit=s.arcade?COUNT:(s.stage<4?2:3);
    for(uint8_t i=0;i<limit;i++){
        Roller *p=&s.balls[i];
        if(p->f==OFF)empty=p;
        else advance(p);
    }
    if(s.launch>24)--s.launch;
    else if(empty && open_lane(TOP) && !(s.f==TOP && delta(s.x,s.map.goal)<56)){
        if(s.launch==24)event_pose(WAVE,18);
        if(!--s.launch){
            spawn(empty,TOP,s.stage&1?39:121);
            event_pose(THROW,15);
            s.launch=(s.arcade?84:180)-s.stage*4-s.phase_id*6;
            yard_sound(Y_LAUNCH);
        }
    }
}

void yard_environment(void) BANKED {
    if(s.shake)--s.shake;
    if(s.stage==1){
        uint8_t t=s.phase&63;
        s.swing=t>32?64-t:t;
    }
    if(s.stage==4)s.tilt=(s.phase>>6)&1;
    if(s.stage==5)s.bridge=(s.phase&127)>=82;
    if(s.stage==6){
        if(s.crack && ++s.crack==100)s.crack=0;
        s.wind=(s.phase&127)<52?0:1+(s.phase>>7);
    }
    if(s.stage==7){
        s.phase_id=((s.stars&1)!=0)+((s.stars&2)!=0)+((s.stars&4)!=0);
        if(s.phase_id==3){
            s.pest_active=0;
            if(!s.pose_time)event_pose(DEFEAT,30);
            return;
        }
    }
    if(s.demo || s.power==FREEZE)return;
    if((s.phase==134 || (s.stage==7 && s.phase==6)) && !s.pose_time){
        event_pose(POUND,28);yard_sound(Y_GROWL);
    }
    if((s.phase==162 || (s.stage==7 && s.phase==34)) && !s.stun){
        event_pose(STOMP,16);s.shake=6;
        yard_sound(Y_LAND);
        if(s.stage==7) {
            for(uint8_t i=0;i<COUNT;i++){
                Roller *p=&s.balls[i];
                // Reversing a roller repeatedly traps it between stomps.
                // Permit one reversal per deck, renewed when it drops.
                if(p->f<3 && !p->drop && !p->warn && !p->turn && delta(p->x,s.x)>34){
                    p->dir^=1;p->turn=1;
                }
            }
        }
    }
}

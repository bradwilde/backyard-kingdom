#pragma bank 255
#include "kingdom.h"

static void dock(uint8_t f){
    s.f=f;s.y=ground(f,s.x);
    // Finish on the deck even when another ladder is only a step away.
    s.rung_lock=s.held&(J_UP|J_DOWN);
    s.checkpoint=s.x;
    s.climb=s.jump=s.spring=s.fall=s.glide=0;s.land=4;
    if(f>s.highest){
        s.highest=f;yard_points(100);
        if(f==2)event_pose(ALERT,25);
    }
    if(s.immunity<16)s.immunity=16;
}
static void ascend(void){
    uint8_t i=s.lad, bottom=i>>1, low=ground(bottom,s.x), high=ground(s.top,s.x);
    uint8_t type=s.map.kind[i];
    if(type==LIFT){
        s.y=lift_y(i);
        uint8_t rise=elevator(i);
        if(rise==32)dock(s.top);
        else if(rise<=5 && !(s.held&J_UP) && (s.held&(J_DOWN|J_LEFT|J_RIGHT)))dock(bottom);
        return;
    }
    if(type==BROKEN){
        high=low-14;
        // Rolling the pad from Up to a diagonal should leave the refuge.
        if((s.held&(J_LEFT|J_RIGHT)) && s.y==high){dock(bottom);return;}
    }
    if(s.held&J_UP){
        if(s.y>high)s.y-=1+(s.phase&1);
        if(s.y<=high){
            s.y=high;
            if(type!=BROKEN)dock(s.top);
            return;
        }
    }else if(s.held&J_DOWN){
        s.y+=1+(s.phase&1);
        if(s.y>=low){dock(bottom);return;}
    }else if(s.held&(J_LEFT|J_RIGHT)){
        if(type!=BROKEN && s.y-high<8)dock(s.top);
        else if(low-s.y<8 || type==BROKEN)dock(bottom);
        else if(type==DOUBLE && delta(s.y,ground(bottom+1,s.x))<8)dock(bottom+1);
        return;
    }else return;
    if(!(s.phase&7))yard_sound(Y_STEP);
}
static uint8_t connect(void){
    uint8_t up=s.held&J_UP;
    if(s.rung_lock)return 0;
    if((!up && (!(s.held&J_DOWN)||!s.f||s.jump)) || (up && s.f==TOP))return 0;
    for(uint8_t i=0;i<6;i++){
        uint8_t kind=s.map.kind[i], bottom=i>>1,top=bottom+1+(kind==DOUBLE);
        // Enter a continuous ladder on either segment. Keep both endpoints
        // available when reversing direction part way through a climb.
        if((up?bottom:top)!=s.f && !(kind==DOUBLE && s.f==bottom+1))continue;
        uint8_t reach=(s.held&(J_LEFT|J_RIGHT))?7:11;
        // A centred jump with Up should catch a hanging ladder even when
        // the wind pushed the player to the edge of its rails.
        if(!s.arcade && kind==HANG && up && s.jump && reach==11)reach=17;
        if(delta(s.x,s.map.rung[i])>reach)continue;
        if(kind==BROKEN){
            if(!up || s.jump)continue;
            // A diagonal carried over from another ladder is not a request
            // to hide. Still allow a fresh Up press while running.
            if((s.held&(J_LEFT|J_RIGHT)) && !(s.pressed&J_UP))continue;
        }
        if(kind==HANG && up && (!s.jump || heights[s.jump]<9))continue;
        if(kind==LIFT && (!up || s.jump || elevator(i)>5))continue;
        s.x=s.map.rung[i];s.lad=i;s.top=top;
        s.climb=1;s.jump=s.glide=0;
        ascend();return 1;
    }
    return 0;
}
static void walk(void){
    int8_t direction=s.held&J_LEFT?-1:(s.held&J_RIGHT?1:0);
    int8_t dx=direction;
    if(direction){
        uint8_t face=direction<0?S_FLIPX:0;
        if(face!=s.face && s.glide)s.skid=5;
        s.face=face;
        s.glide=direction*9;
        if(!(s.phase&3) || (s.power==SHOES && (s.phase&1)))dx+=direction;
        s.step+=dx>0?dx:-dx;
        if(!(s.step&15) && !s.jump&&!s.spring)yard_sound(Y_WALK);
    }else if(s.glide){
        if(s.stage==3 && !s.jump)dx=s.glide<0?-1:1;
        s.glide+=s.glide<0?1:-1;
    }
    if(s.stage==6 && s.wind && !(s.phase&3) && (s.arcade || direction || !(s.held&J_UP)))dx+=s.wind==1?1:-1;
    if(s.stage==4 && s.f==1 && !s.jump && !s.spring && !(s.phase&3))dx+=s.tilt?1:-1;
    uint8_t l=s.map.left[s.f],r=s.map.right[s.f];
    if(s.spring){
        if(s.map.left[s.f+1]>l)l=s.map.left[s.f+1];
        if(s.map.right[s.f+1]<r)r=s.map.right[s.f+1];
    }
    s.x+=dx;
    if(s.x<=l || s.x>=r){s.x=s.x<=l?l:r;s.glide=0;}
}
static uint8_t hole(void){
    return missing() && s.f==s.map.gap && s.x>s.map.lo && s.x<s.map.hi;
}
void yard_physics(void) BANKED {
    if((s.held&(J_LEFT|J_RIGHT))==(J_LEFT|J_RIGHT))s.held&=~(J_LEFT|J_RIGHT);
    if((s.held&(J_UP|J_DOWN))==(J_UP|J_DOWN))s.held&=~(J_UP|J_DOWN);
    s.rung_lock&=s.held;
    if(s.rung_lock && delta(s.x,s.checkpoint)>11)s.rung_lock=0;
    if(s.immunity)--s.immunity;
    if(s.land)--s.land;
    if(s.skid)--s.skid;
    if(s.stun){
        if(!--s.stun){s.x=s.checkpoint;s.y=ground(s.f,s.x);}
        return;
    }
    if(s.buffer)--s.buffer;
    if(s.pressed&(J_A|J_B))s.buffer=8;
    if(s.fall){
        // Only a late takeoff close to a lip can recover a fall. A buffered
        // button before landing in the middle of a gap is not a second jump.
        if(s.buffer && s.fall<5 && (s.x<=s.map.lo+3 || s.x+3>=s.map.hi))s.fall=0;
        else{
            s.y+=s.fall<4?1:3;
            ++s.fall;
            if(s.y>=ground(s.f-1,s.x)){
                dock(s.f-1);s.assist=!s.arcade;yard_sound(Y_LAND);
            }
            return;
        }
    }
    if(s.climb){ascend();return;}
    if(!s.spring && !s.jump && s.buffer){
        s.buffer=0;s.jump=1;s.air_count=0;
        yard_sound(Y_JUMP);
    }
    if(!s.spring && (!s.jump || s.jump>4) && connect())return;
    walk();
    if(s.stage==4 && !s.jump && !s.spring && s.f<TOP && delta(s.x,spring_x(s.f))<=7){
        s.spring=1;yard_sound(Y_SHIELD);
    }
    if(s.spring){
        uint8_t step=s.spring++;
        s.y=ground(s.f,s.x)-step-heights[step];
        if(s.spring>=32)dock(s.f+1);
        return;
    }
    s.y=ground(s.f,s.x);
    if(s.jump){
        uint8_t h=heights[s.jump];
        if(s.f==TOP && h>9)h=9;
        s.y-=h;
        if(++s.jump==32){s.jump=0;s.land=5;yard_sound(Y_LAND);}
    }
    if(s.stage==6 && !s.crack && s.f==s.map.gap && s.x>=s.map.lo && s.x<=s.map.hi && !s.jump)s.crack=1;
    if(!s.jump && hole()){
        // Family mode spots the next takeoff after a missed crossing.
        if(s.assist && (((s.held&J_RIGHT) && s.x<=s.map.lo+3) ||
                        ((s.held&J_LEFT) && s.x+3>=s.map.hi))){
            s.jump=1;s.air_count=0;yard_sound(Y_JUMP);
        }else s.fall=1;
    }
}

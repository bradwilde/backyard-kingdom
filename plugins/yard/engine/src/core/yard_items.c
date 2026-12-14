#pragma bank 255
#include "kingdom.h"

void yard_items(void) BANKED {
    static const uint8_t supply[]={BUBBLE,SHOES,BAT,FREEZE,GOLD,HEART_UP,SHOES,BAT};
    if(s.pop)--s.pop;
    if(s.smack)--s.smack;
    if(s.fx)--s.fx;
    if(s.chain && !--s.chain)s.combo=0;
    if(s.duration && !--s.duration){
        // A frozen snowball may be sitting on the player at thaw.
        if(s.power==FREEZE && s.immunity<20)s.immunity=20;
        s.power=0;s.dirty=1;
    }
    if(s.demo || s.climb || s.stun || s.fall)return;
    if(s.f<3){
        uint8_t bit=1<<s.f;
        if(!(s.stars&bit) && delta(s.x,s.map.stars[s.f])<=10){
            s.stars|=bit;
            s.pop=22;s.amount=s.power==GOLD?20:10;s.xp=s.x;s.yp=s.y>32?s.y-32:0;
            yard_points(500);yard_sound(Y_STAR);
            if(s.stage==7)event_pose(s.stars==7?DEFEAT:ALERT,30);
        }
        if(!s.secret && s.f==1 && s.jump && heights[s.jump]>=15 &&
           delta(s.x,s.stage&1?126:34)<10){
            s.secret=1;s.shield=1;s.fx=22;s.fx_x=s.x;s.fx_y=s.y;
            yard_points(750);yard_sound(Y_COMBO);
        }
    }
    if(s.used || s.f!=s.map.power_y || delta(s.x,s.map.power_x)>9)return;
    s.used=1;
    uint8_t type=supply[s.stage];
    if(type==HEART_UP){
        if(s.arcade && s.lives<3){
            ++s.lives;
            // A roller crossing the heart must not instantly take it back.
            if(s.immunity<20)s.immunity=20;
        }else s.shield=1;
    } else if(type==BUBBLE)s.shield=1;
    else {s.duration=type==FREEZE?195:250;s.power=type;}
    s.fx=15;s.fx_x=s.x;s.fx_y=s.y;
    yard_points(200);yard_sound(Y_SHIELD);
}

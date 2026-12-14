#pragma bank 255
#include "kingdom.h"
#include <gb/metasprites.h>
// A short catch game between yards. No lives or scores can be lost.
static void progress(uint8_t n){
    static const uint8_t title[]={3,1,20,3,8,0,19,20,1,18,19};
    fill_win_rect(0,0,20,1,0);
    set_win_tiles(0,0,11,1,title);
    for(uint8_t i=0;i<6;++i)set_win_tile_xy(13+i,0,i<n?254:255);
}
void yard_bonus(void) BANKED {
    static const uint8_t drops[]={40,72,118,60,26,114};
    static const uint8_t title[]={2,15,14,21,19};
    uint8_t total=0;
    yard_load(s.stage);
    yard_music(13);
    s.power=0;s.x=80;
    // Preview the first landing spot before dropping the star.
    for(uint8_t t=0;t<54;t++){
        yard_read();
        yard_actor(80,128,0,s.face);
        yard_flush();
        set_sprite_tile(9,88);set_sprite_prop(9,7);
        move_sprite(9,drops[s.stage==2?0:5]+4,22);
        if(!t || (s.pressed&J_START)){
            if((s.pressed&J_START) && !yard_pause(1))return;
            fill_win_rect(0,0,20,1,0);
            set_win_tiles(7,0,5,1,title);
        }
        if(s.pressed&(J_LEFT|J_RIGHT))break;
    }
    progress(0);
    for(uint8_t i=0;i<6;i++){
        uint8_t x=drops[s.stage==2?i:5-i];
        uint8_t caught=0;
        for(uint8_t t=0;t<56;++t){
            yard_read();
            if(s.pressed&J_START){
                if(!yard_pause(1))return;
                progress(total);
            }
            if((s.held&J_LEFT) && s.x>12){s.x-=2;s.face=S_FLIPX;}
            else if((s.held&J_RIGHT) && s.x<148){s.x+=2;s.face=0;}
            uint8_t y=t*2+6;
            if(!caught && y>=96 && delta(s.x,x)<14){
                caught=1;set_win_tile_xy(13+total++,0,254);yard_points(300);yard_sound(Y_STAR);
            }
            yard_actor(s.x,128,caught?17:((s.held&(J_LEFT|J_RIGHT))?6+(t>>2)%6:0),s.face);
            yard_flush();
            set_sprite_tile(9,caught?118:88);set_sprite_prop(9,7);
            move_sprite(9,x+4,y+16);
        }
    }
}

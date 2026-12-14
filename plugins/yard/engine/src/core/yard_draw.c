#pragma bank 255
#include "kingdom.h"
#include "yard_cast.h"
#include <gb/metasprites.h>
#include "interrupts.h"
#include "ui.h"
#include "scroll.h"

void yard_wave(uint8_t stage,uint8_t pose) BANKED;
void yard_gorilla(uint8_t stage) BANKED;
void yard_sprites(uint8_t hero) BANKED;
void yard_extras(void) BANKED;
void yard_portrait(uint8_t hero) BANKED;
void yard_scene_0(void) BANKED;
void yard_scene_1(void) BANKED;
void yard_scene_2(void) BANKED;
void yard_scene_3(void) BANKED;
void yard_scene_4(void) BANKED;
void yard_scene_5(void) BANKED;
void yard_scene_6(void) BANKED;
void yard_scene_7(void) BANKED;
void yard_scene_8(void) BANKED;
void yard_title_load(void) BANKED;

static uint8_t slot,gesture,old_gap;
static uint8_t map_save[6],loads[38];
// Bucket all lines in groups of four. Count the hero as three per line,
// then reserve a complete shape for each visible hazard. Small effects last.
static uint8_t room(uint8_t y,uint8_t w,uint8_t h){
    uint8_t a=y>>2,b=(y+h-1)>>2;
    if(y>=136 || slot+w*(h>>3)>40)return 0;
    for(uint8_t i=a;i<=b;i++)if(loads[i]+w>10)return 0;
    for(uint8_t i=a;i<=b;i++)loads[i]+=w;
    return 1;
}
static void part(uint8_t x,uint8_t y,uint8_t t,uint8_t c){
    set_sprite_tile(slot,t);set_sprite_prop(slot,c);
    move_sprite(slot++,x+8,y+16);
}
static void icon(uint8_t x,uint8_t y,uint8_t t,uint8_t c){
    if(room(y,1,8))part(x,y,t,c);
}
void yard_flush(void) BANKED {
    hide_sprites_range(slot,40);slot=0;
    for(uint8_t i=0;i<38;++i)loads[i]=0;
}
void yard_actor(uint8_t cx,uint8_t y,uint8_t pose,uint8_t flip) BANKED {
    const uint8_t *colors=costume+(uint16_t)s.hero*180+pose*9;
    uint8_t tile=(pose>=6?pose-6:pose)*9;
    if(pose>=6)flip|=S_BANK;
    if(y<24)y=24;
    if(!room(y-24,3,24))return;
    for(uint8_t row=0;row<3;++row){
        for(uint8_t col=0;col<3;++col){
            uint8_t dx=(flip&S_FLIPX)?2-col:col;
            part(cx-12+dx*8,y-24+row*8,tile++,(*colors++)|flip);
        }
    }
}
void yard_load(uint8_t id) BANKED {
    DISPLAY_OFF;
    HIDE_WIN;
    VBK_REG=0;
    SPRITES_8x8;
    gesture=old_gap=0;
    draw_scroll_x=draw_scroll_y=SCX_REG=SCY_REG=0;
    yard_flush();
    if(id==9){
        win_pos_y=144;
        yard_title_load();
        SHOW_BKG;SHOW_SPRITES;DISPLAY_ON;
        return;
    }
    switch(id){
        case 0:yard_scene_0();break;
        case 1:yard_scene_1();break;
        case 2:yard_scene_2();break;
        case 3:yard_scene_3();break;
        case 4:yard_scene_4();break;
        case 5:yard_scene_5();break;
        case 6:yard_scene_6();break;
        case 7:yard_scene_7();break;
        default:yard_scene_8();break;
    }
    yard_sprites(s.hero);
    if(id>=8){
        win_pos_y=144;
        yard_portrait(s.hero);
        if(id==10)yard_picker(s.arcade,1);
    }else{
        static const uint8_t attrs[20]={3,3,3,4,5,5,5,5,5,5,5,5,5,5,3,5,5,5,5,5};
        yard_gorilla(id);
        yard_extras();
        if(id==5||id==6){
            for(uint8_t i=0;i<6;++i)
                map_save[i]=get_bkg_tile_xy((s.map.lo>>3)+i%3,(id==5?12:8)+i/3);
        }
        LCDC_REG|=LCDCF_WIN9C00;
        VBK_REG=1;
        set_win_tiles(0,0,20,1,attrs);
        VBK_REG=0;
        win_pos_x=0;win_pos_y=136;
        fill_win_rect(0,0,20,1,0);
    }
    SHOW_BKG;SHOW_SPRITES;
    DISPLAY_ON;
}
static void human(void){
    uint8_t y=s.y,flip=s.face,p=0;
    if(s.stun){p=5;y-=heights[(s.stun-1)*2>31?31:(s.stun-1)*2]>>1;}
    else if(s.climb && s.map.kind[s.lad]!=LIFT){
        p=(s.held&J_DOWN)?18:4;flip=(y&4)?S_FLIPX:0;
    }else if(s.fall)p=12;
    else if(s.jump||s.spring){
        uint8_t f=s.jump?s.jump:s.spring;
        p=f<=2?13:(f>=18?12:3);
    }else if(s.land)p=14;
    else if(s.skid)p=15;
    else if(s.held&(J_LEFT|J_RIGHT))p=6+((s.step>>2)%6);
    else if(delta(s.x,s.map.left[s.f])<=2 || delta(s.x,s.map.right[s.f])<=2)p=16;
    else if((s.phase&127)<5)p=5;
    else if((s.phase&127)>98)p=19;
    yard_actor(s.x,y,p,flip);
}
static void animate_keeper(void){
    uint8_t pose=s.pose_time?s.pose:((s.phase&127)<20?WAVE:IDLE);
    if(pose==POUND && (s.phase&4))pose=IDLE;
    if(pose==LAUGH && (s.phase&8))pose=WAVE;
    if(gesture!=pose){gesture=pose;yard_wave(s.stage,pose);}
}

static void terrain(void){
    if(s.shake)draw_scroll_x=(s.shake&1)?1:-1;
    else draw_scroll_x=0;
    if(!(s.phase&31))set_bkg_palette_entry(7,3,(s.phase&32)?RGB(31,27,18):RGB(23,19,15));
    if(s.stage==1){
        uint8_t u=58+s.swing;
        uint8_t y=ground(1,u)-9-(delta(16,s.swing)>>2);
        icon(70+(s.swing>>2)-4,71,118,7);
        icon(u-4,y,137,S_BANK|6);
    }
    if(s.stage==5||s.stage==6){
        uint8_t open=missing();
        if(open!=old_gap){
            old_gap=open;
            uint8_t first=s.map.lo>>3,n=(s.map.hi-s.map.lo)>>3,row=s.stage==5?12:8;
            for(uint8_t i=0;i<n;++i){
                set_bkg_tile_xy(first+i,row,open?0:map_save[i]);
                set_bkg_tile_xy(first+i,row+1,open?0:map_save[i+3]);
            }
        }
        if((s.stage==5 && (s.phase&127)>60 && !open) || (s.stage==6 && s.crack && !open))
            icon((s.map.lo+s.map.hi)/2-4,ground(s.map.gap,s.map.lo)-12,119,6);
    }
    if(s.stage==6 && s.wind){
        for(uint8_t i=0;i<2;++i)icon(s.wind==1?(s.phase*2+i*41)%151:151-(s.phase*2+i*41)%151,41+i*32,120,3);
    }
    if(s.stage==4)icon(s.tilt?72:85,99,122,7|S_FLIPY);
    for(uint8_t i=0;i<6;i++)if(s.map.kind[i]==LIFT){
        uint8_t y=lift_y(i);
        if(room(y,2,8)){
            part(s.map.rung[i]-8,y,135,S_BANK|7);
            part(s.map.rung[i],y,135,S_BANK|7);
        }
    }
}
static void danger(Roller *p){
    uint8_t x=p->x,y=p->y;
    uint8_t tile=(s.stage==3?54:91)+((0u-x)&12u),color=s.stage==3?3:6;
    if(s.stage==7){
        uint8_t beat=(s.phase+p->style*16)&63;
        tile=70;
        if(beat<14 && (s.phase&4))color=7;
        if(beat>=14 && beat<30)tile+=s.phase&12;
    }
    if(s.power==FREEZE)color=3;
    if(s.stage==2){
        icon(x-4,y-8,136,S_BANK|3|((x&4)?S_FLIPX:0));
    }else if(room(y-14,2,16)){
        for(uint8_t j=0;j<4;++j)part(x-8+(j&1)*8,y-14+(j>>1)*8,tile+j,color);
    }else icon(x-4,y-8,86+((x>>2)&1),color);
    if(p->warn>5)icon(x-4,y-23,119,(s.phase&4)?7:6);
}
static void feedback(void){
    if(!s.arcade && s.climb && s.map.kind[s.lad]==BROKEN && ground(s.f,s.x)-s.y>=13)
        icon(s.x-4,s.y-32+((s.phase>>4)&1),122,7|S_FLIPY);
    if(s.smack)icon(s.face?s.x-16:s.x+9,s.y-18,138,S_BANK|7);
    if(s.fx)icon(s.fx_x+6-(s.fx>>1),s.fx_y-12-(20-s.fx),118,7);
    if(s.land || s.skid)icon(s.face?s.x+6:s.x-12,s.y-8,120,3);
    if(s.pop){
        uint8_t py=s.yp>6?s.yp-((24-s.pop)>>2):2;
        if(delta(s.x,s.xp)<18 && py+32>s.y)py=s.y>32?s.y-32:0;
        if(room(py,2,8)){
            uint8_t x=s.xp<8?8:(s.xp>152?152:s.xp);
            part(x-8,py,140+2*s.amount,S_BANK|7);
            part(x,py,141+2*s.amount,S_BANK|7);
        }
    }else if(s.stage==7 && s.f && !s.climb && s.stars!=7 &&
             (s.f==3 || ((s.stars&(1<<s.f)) && (s.stars&((1<<s.f)-1))!=((1<<s.f)-1)))){
        // The finale can be revisited from above. Mark a real down ladder,
        // never the broken refuge or the gorilla on the far side.
        uint8_t x=s.f==3?(s.x<96?72:120):(s.f==2?48:88);
        icon(x-4,ground(s.f,x)-11-((s.phase>>4)&1),122,7|S_FLIPY);
    }else if(s.f==3)icon(s.map.goal>80?111:41,6,89,6);
    else if(!s.arcade && !s.jump && !s.climb && !s.fall && !s.spring){
        uint8_t i=s.f*2;
        if(s.map.kind[i]==BROKEN || (s.map.kind[i+1]==NORMAL && (s.map.kind[i]!=NORMAL ||
            delta(s.x,s.map.rung[i+1])<delta(s.x,s.map.rung[i]))) ||
            (s.map.kind[i+1]==LIFT && s.x>=80))++i;
        uint8_t x=s.map.rung[i];
        uint8_t star=s.stage==7 && !(s.stars&(1<<s.f));
        if(star)x=s.map.stars[s.f];
        uint8_t left=s.f*2;
        uint8_t h=s.map.kind[left]==HANG?left:left+1;
        if(!star && s.map.kind[h]==HANG && delta(s.x,s.map.rung[h])<=17){
            // Show the exact two inputs while standing under a hanging rail.
            uint8_t bx=s.map.rung[h],by=ground(s.f,bx)-32;
            if(room(by,2,8)){
                part(bx-8,by,122,7);
                part(bx,by,140,S_BANK|7);
            }
        }else if(delta(x,s.x)>11)icon(x-4,ground(s.f,x)-25+((s.phase>>4)&1),122,star?7|S_FLIPY:7);
    }
    if(s.y>=32 && !s.pop){
        // The shield is also shown on the HUD. Keep the timed item visible
        // when both are equipped and blink just before it expires.
        if(s.duration && (s.duration>48 || (s.duration&4)))icon(s.x-4,s.y-32,127+s.power,S_BANK|7);
        else if(s.shield)icon(s.x-4,s.y-32,117,7);
        else if(s.immunity && s.hits && (s.phase&4))icon(s.x-4,s.y-32,89,7);
    }
}
void yard_frame(void) BANKED {
    static const uint8_t gifts[]={3,2,1,4,5,6,2,1};
    human();
    animate_keeper();
    terrain();
    for(uint8_t i=0;i<COUNT;i++)if(s.balls[i].f!=OFF)danger(&s.balls[i]);
    if(s.pest_active)icon(s.pest_x-4,s.pest_y-8-(s.phase>>3&1),134,S_BANK|6);
    for(uint8_t i=0;i<3;++i)if(!(s.stars&(1<<i))){
        uint8_t x=s.map.stars[i];
        icon(x-4,ground(i,x)-16-((s.phase>>3)&1),88,7);
    }
    if(!s.used){
        uint8_t x=s.map.power_x;
        icon(x-4,ground(s.map.power_y,x)-14-((s.phase>>3)&1),127+gifts[s.stage],S_BANK|(s.stage==5?6:7));
    }
    if(!s.secret && (s.phase&63)<12)icon(s.stage&1?122:30,72,139,S_BANK|7);
    feedback();
    yard_flush();
}
void yard_party(uint8_t t) BANKED {
    if(!t){yard_wave(s.stage,DEFEAT);draw_scroll_x=0;}
    uint8_t x=s.map.goal>80?112:48;
    yard_actor(x,32-(heights[t&31]>>2),17,s.map.goal>80?0:S_FLIPX);
    for(uint8_t i=0;i<16;++i)icon(3+10*i,(t*2+19*i)&127,i&1?118:88,i&1?6:7);
    yard_flush();
}

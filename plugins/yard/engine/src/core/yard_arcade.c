#pragma bank 255
#include <string.h>
#include <stddef.h>
#include "vm.h"
#include "ui.h"
#include "interrupts.h"
#include "kingdom.h"
#include "yard_levels.h"

Yard s;
static const char *const names[]={"KAIA","MAX","MOM","DAD"};
static const char *const yards[]={"BACKYARD","TREEHOUSE","DRIVEWAY","WINTER YARD","PLAYGROUND","CONSTRUCTION FORT","ROOFTOPS","GORILLA KINGDOM"};
static const char *const clues[]={"UP CLIMBS  A JUMPS","HOLD UP AND JUMP","HOLD UP AT THE LIFT","JUMP THE GAP!","TRY THE SPRINGS","TIME THE BRIDGE","JUMP THE CRACKS","GET ALL THREE STARS"};
static const char glyphs[]=" ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!?<>-.";
static uint8_t previous,ticks,stage_count;
typedef struct{uint8_t hero,lives;uint16_t score;} Player;
static Player players[2];

static void label(uint8_t col,uint8_t line,const char *str){
    while(*str && col<20){
        const char *p=glyphs;
        while(*p && *p!=*str)++p;
        if(line==OFF)set_win_tile_xy(col++,0,p-glyphs);
        else set_bkg_tile_xy(col++,line,p-glyphs);
        ++str;
    }
}
static void number(uint8_t col,uint8_t line,uint16_t n){
    for(uint8_t i=0;i<5;++i){
        uint8_t t=27+(n%10);
        if(line==OFF)set_win_tile_xy(col+4-i,0,t);
        else set_bkg_tile_xy(col+4-i,line,t);
        n/=10;
    }
}
static void banner(const char *msg){
    fill_win_rect(0,0,20,1,0);
    label(10-(strlen(msg)>>1),OFF,msg);
}
void yard_read(void) BANKED {
    vsync();++ticks;
    s.held=joypad();s.pressed=s.held & ~previous;previous=s.held;
    yard_tick();
}
// Only change dynamic cells during play. Decimal subtraction avoids SDCC
// division in frames with a pickup, a pose change and a full set of sprites.
static uint8_t cached[13];
static void cell(uint8_t x,uint8_t tile){
    if(cached[x]!=tile){cached[x]=tile;set_win_tile_xy(x,0,tile);}
}
static void refresh(void){
    static const uint16_t places[5]={10000,1000,100,10,1};
    for(uint8_t i=0;i<3;++i){
        if(s.arcade)cell(i,i<s.lives?250:251);
        cell(i+4,s.stars&(1<<i)?254:255);
    }
    cell(3,s.shield?253:(s.power?" BSIFGH"[s.power]-64:0));
    uint16_t n=s.score;
    for(uint8_t i=0;i<5;++i){
        uint16_t unit=places[i];
        uint8_t digit=27;
        while(n>=unit){n-=unit;++digit;}
        cell(i+8,digit);
    }
    s.dirty=0;
}
static void timer(void){
    set_win_tile_xy(15,0,27+s.seconds/10);
    set_win_tile_xy(16,0,27+s.seconds%10);
}
void yard_hud(void) BANKED {
    fill_win_rect(0,0,20,1,0);
    memset(cached,0,sizeof(cached));
    refresh();
    if(!s.arcade)label(0,OFF,s.duo?(s.turn?"P2":"P1"):"FAM");
    set_win_tile_xy(14,0,252);
    timer();
    label(18,OFF,"Y");set_win_tile_xy(19,0,28+s.stage);
    s.dirty=0;
}
void yard_points(uint16_t n) BANKED {
    if(s.demo)return;
    if(s.power==GOLD)n+=n;
    if(s.score>65535u-n)s.score=65535u;
    else s.score+=n;
    s.dirty=1;
}
static void reset_yard(void){
    uint16_t points=s.score;
    memset(&s.held,0,sizeof(s)-offsetof(Yard,held));
    s.score=points;
    s.map=boards[s.stage];
    s.x=s.checkpoint=s.map.start;
    s.y=128;s.face=s.x>80?S_FLIPX:0;
    s.immunity=28;s.seconds=25;
    yard_seed();
    yard_load(s.stage);
    yard_music(s.stage<4?s.stage:s.stage+5);
}
static void demo(void){
    s.demo=1;s.stage=0;s.score=0;
    reset_yard();
    banner("DEMO    PRESS START");
    for(uint16_t t=0;t<430;++t){
        yard_read();
        if(s.pressed)break;
        s.held=s.pressed=0;
        if(s.climb)s.held=J_UP;
        else if(s.f<3){
            uint8_t target=s.f==0?72:(s.f==1?32:112);
            s.held=delta(target,s.x)<5?J_UP:(target>s.x?J_RIGHT:J_LEFT);
            if(t==33||t==113||t==150)s.pressed=J_A;
        }else if(s.x<112)s.held=J_RIGHT;
        ++s.phase;
        yard_physics();
        yard_traffic();
        yard_frame();
    }
    s.demo=0;
}
void yard_title_animate(uint8_t t) BANKED;
static void title(void){
    for(;;){
        yard_load(9);yard_music(4);
        for(uint16_t t=0;;++t){
            yard_read();
            if(t==840){demo();if(!s.pressed)break;}
            if(s.pressed&(J_START|J_A)){yard_sound(Y_SELECT);return;}
            if(s.pressed&J_B){yard_rank();break;}
            if(t==840)break;
            if(!(t&127))label(4,15,">PRESS START<");
            if((t&127)==98)label(4,15,"             ");
            yard_title_animate((uint8_t)t);
        }
    }
}
static void mode_label(uint8_t which){
    label(10,8,s.arcade?"  ARCADE  ":"  FAMILY  ");
    if(!which){set_bkg_tile_xy(10,8,190);set_bkg_tile_xy(19,8,191);}
}
static void choose(void){
    uint8_t which=0;
    title();
    for(;;){
        yard_load(10);
        yard_music(4);
        mode_label(which);
        label(10,14,"<       > ");
        label(14-(strlen(names[s.hero])>>1),14,names[s.hero]);
        label(10,15,s.duo?(which?" PLAYER 2":" PLAYER 1"):"   SOLO");
        uint16_t idle=0;
        for(;;){
            yard_read();
            if(!(idle&127)){
                label(0,17,"                    ");
                if(idle&128)label(1,17,which?"B  BACK TO P1":s.duo?"SELECT  SOLO PLAY":"SELECT  TWO PLAYERS");
                else label(2,17,which?"P2   A  PLAY":s.duo?"P1   A  READY":"A PLAY    B BACK");
            }
            yard_actor(116,104,6+(ticks>>3)%6,0);
            yard_flush();
            if(s.pressed&(J_START|J_A|J_B|J_SELECT))break;
            // Up always points at Family, Down at Arcade. Move the highlight
            // without reloading portraits or restarting the menu tune.
            if(s.pressed&(J_UP|J_DOWN)){
                uint8_t next=!!(s.pressed&J_DOWN);
                if(!which && next!=s.arcade){
                    s.arcade=next;
                    yard_picker(s.arcade,0);mode_label(0);
                    yard_sound(Y_SELECT);
                }
            }else if(s.pressed&(J_LEFT|J_RIGHT))break;
            ++idle;
        }
        yard_sound(Y_SELECT);
        if(s.pressed&(J_A|J_START)){
            players[which].hero=s.hero;
            if(!s.duo||which)return;
            ++which;s.hero=(s.hero+1)&3;
        }else if(s.pressed&J_B){
            if(which){which=0;s.hero=players[0].hero;}
            else title();
        }else if(s.pressed&J_SELECT){
            if(which)s.hero=players[0].hero;
            which=0;s.duo^=1;
        }else if(s.pressed&(J_LEFT|J_RIGHT))s.hero=(s.hero+((s.pressed&J_LEFT)?3:1))&3;
    }
}
// The same pause button works during both bonus rounds. Repeated jump
// presses must never quit a game, even if the player is holding B.
uint8_t yard_pause(uint8_t bonus) BANKED {
    uint8_t confirm=0;
    yard_music(7);yard_sound(Y_PAUSE);
    banner(bonus?"START PLAY   B SKIP":"START PLAY   B EXIT");
    for(;;){
        yard_read();
        if(s.pressed&J_START)break;
        if(confirm){
            if(s.pressed&J_B){confirm=0;banner("START PLAY   B EXIT");}
            else if(s.pressed&J_A)return 0;
        }else if(s.pressed&J_A)break;
        else if(s.pressed&J_B){
            if(bonus)return 0;
            confirm=1;banner("QUIT?  A YES  B BACK");
        }
    }
    s.pressed=0;
    if(!bonus)yard_hud();
    yard_music(bonus?13:s.stage<4?s.stage:s.stage+5);
    return 1;
}
static uint8_t play(void){
    reset_yard();
    if(s.duo){
        banner(s.turn?"PLAYER 2        ":"PLAYER 1        ");
        label(12,OFF,names[s.hero]);
        do{yard_read();yard_frame();}while(!(s.pressed&(J_START|J_A)));
    }
    uint8_t first=0;
    for(uint8_t t=0;t<156;++t){
        yard_read();
        if(!t)banner(yards[s.stage]);
        if(t==60)banner(clues[s.stage]);
        // Keep lift and moving-platform positions consistent with the first
        // playable frame. A tap during the tip counts as a real input.
        s.phase=t<128?0:t-128;
        yard_frame();
        if(s.pressed){first=s.pressed&~(J_START|J_SELECT);break;}
    }
    s.phase=0;
    uint8_t hint=0;
    yard_hud();
    for(;;){
        yard_read();
        if(first){s.held|=first;s.pressed|=first;first=0;}
        if(s.pressed&J_START){if(!yard_pause(0))return FREE;hint=0;}
        ++s.phase;
        if(++s.frame==60){s.frame=0;if(s.seconds){--s.seconds;if(!hint)timer();}}
        yard_environment();
        yard_physics();
        yard_items();
        yard_traffic();
        uint8_t speed=s.arcade || s.stage==2 || s.stage==7;
        yard_mix(s.stage,((s.power!=0) | ((s.seconds<=5 && s.seconds>0)<<1) | (speed<<3)),s.hero);
        if(s.power!=FREEZE && !(s.phase&31))for(uint8_t i=0;i<COUNT;i++){
            if(s.balls[i].f==s.f && delta(s.x,s.balls[i].x)<44){yard_sound(Y_ROLL);break;}
        }
        if(s.stage==7 && s.f==3 && s.stars!=7){
            if(!hint){banner("DOWN FOR STARS");hint=1;}
        }else if(hint){yard_hud();hint=0;}
        else if(s.dirty)refresh();
        yard_frame();
        if(!s.lives && !s.stun)return RETRY;
        if(s.f==3 && !s.climb && !s.stun && delta(s.x,s.map.goal)<=20 && (s.stage!=7 || s.stars==7))break;
    }
    s.power=0;
    yard_points(500+s.seconds*25+(s.stars==7?1000:0)+(s.hits?0:500));
    if(s.stars==7 && s.lives<3)++s.lives;
    yard_mix(s.stage,4,s.hero);yard_music(5);
    banner(s.stage==7?"GORILLA HUG!":s.stars==7?"ALL STARS! 1000":s.hits?"HIGH FIVE!":"PERFECT! 500");
    for(uint8_t t=0;t<82;t++){
        yard_read();
        if(t==45){banner("TIME BONUS       ");number(13,OFF,s.seconds*25);}
        yard_party(t);
    }
    return DONE;
}
static uint8_t result(uint8_t won){
    yard_load(8);yard_music(won?6:8);
    label(10,8,won?" YOU WIN!":"SO CLOSE!");
    label(10,14,names[s.hero]);number(15,14,s.score);
    if(s.duo && won){
        label(10,15,players[0].score==players[1].score?"  TIE!":players[0].score>players[1].score?" P1 WINS!":" P2 WINS!");
    }else label(10,15,won?(s.lap<2?"  FASTER!":"TOP SPEED"):"TRY AGAIN");
    label(0,17,won?" A NEXT RUN  B HOME":" A RETRY     B HOME");
    for(;;){
        yard_read();
        yard_actor(116,104-(won?(heights[ticks&31]>>2):0),won?17:0,0);
        yard_flush();
        if(s.pressed&J_B)return 0;
        if(s.pressed&(J_A|J_START))return 1;
    }
}
static void story(uint8_t end){
    if(!end)memset(&s.held,0,sizeof(s)-offsetof(Yard,held));
    s.stage=end?7:0;
    s.map=boards[s.stage];yard_load(s.stage);yard_music(end?6:4);
    banner(end?"KINGDOM LIGHTS UP!":"A RACE TO THE TOP!");
    for(uint8_t i=0;i<(end?220:132);++i){
        yard_read();
        if(s.pressed&(J_A|J_START|J_B))break;
        if(end){
            if(i==85)banner("KAIA MAX MOM DAD");
            if(i==158)banner("THANKS FOR PLAYING");
            yard_party(i);
        }else{
            if(i==65)banner("HIGH FIVE AT THE TOP");
            s.phase=i;s.pose_time=1;s.pose=i<48?WAVE:POUND;
            s.x=i<58?i+10:68;s.y=128;s.f=0;s.face=0;
            s.held=i<58?J_RIGHT:0;s.step=i;
            s.used=1;s.stars=7;s.secret=1;s.pest_active=0;
            for(uint8_t j=0;j<COUNT;j++)s.balls[j].f=OFF;
            yard_frame();
        }
    }
}
void yard_bonus(void) BANKED;
void yard_arcade(SCRIPT_CTX *THIS) OLDCALL BANKED {
    stage_count=*(uint16_t *)VM_REF_TO_PTR(FN_ARG0);
    hide_sprites=0;
    _shadow_OAM_base=(uint8_t)((uint16_t)&shadow_OAM>>8);
    __render_shadow_OAM=_shadow_OAM_base;
    memset(&s,0,sizeof(s));previous=joypad();
    for(;;){
        choose();
        players[0].lives=players[1].lives=3;
        players[0].score=players[1].score=0;
        s.hero=players[0].hero;s.turn=s.lap=0;
        story(0);
        for(;;){
            Player *p=&players[s.turn];
            s.hero=p->hero;s.score=p->score;s.lives=p->lives;
            uint8_t status=play();
            if(!status)break;
            if(status==RETRY){
                if(!result(0))break;
                p->lives=3;continue;
            }
            if(s.stage==2||s.stage==5)yard_bonus();
            p->score=s.score;p->lives=s.lives;
            if(s.duo && !s.turn){s.turn=1;continue;}
            s.turn=0;
            if(++s.stage<stage_count)continue;
            story(1);
            for(uint8_t j=0;j<=s.duo;++j){
                s.turn=j;s.hero=players[j].hero;s.score=players[j].score;
                yard_initials();
            }
            if(s.duo && players[0].score>=players[1].score){s.hero=players[0].hero;s.score=players[0].score;}
            s.turn=0;
            if(!result(1))break;
            if(s.lap<2)++s.lap;
            players[0].lives=players[1].lives=3;
            s.stage=0;
        }
    }
}

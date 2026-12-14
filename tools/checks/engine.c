// Host-only checks. These compile the gameplay sources with sound and score
// I/O stubbed out. Never link this file into a cartridge build.
#include <stdio.h>
#include <string.h>
#include <assert.h>
#include "kingdom.h"
#include "yard_levels.h"
Yard s;
void yard_sound(uint8_t cue){}
void yard_points(uint16_t amount){s.score+=amount*(1+(s.power==GOLD));}
#include "yard_traffic.c"
#include "yard_items.c"
#include "yard_physics.c"
void reset(int y,int a,int lap){
 memset(&s,0,sizeof(s));s.lives=3;s.map=boards[y];s.stage=y;s.x=s.checkpoint=s.map.start;s.y=128;s.arcade=a;s.lap=lap;s.seconds=25;
 yard_seed();
}
void one_roller(int y,int f,int x){
 reset(y,1,0);s.f=f;s.x=x;s.y=ground(s.f,x);s.checkpoint=x;
 for(int i=0;i<COUNT;i++)s.balls[i].f=OFF;
 spawn(&s.balls[0],s.f,x);
}
void update(){s.phase++;yard_environment();yard_physics();yard_items();yard_traffic();}
#include <stdlib.h>
static unsigned int seed=23456027;
unsigned toss(){seed=seed*1664525u+1013904223u;return seed>>8;}
void init(int y,int f,int x){
 memset(&s,0,sizeof(s)); s.stage=y-1; s.map=boards[s.stage]; s.x=s.checkpoint=x; s.f=f;s.y=ground(f,x);s.arcade=1;

}
void tick(uint8_t keys,int n){
 while(n--){
 s.pressed=keys&~s.held;s.held=keys;++s.phase;
 s.tilt=(s.phase>>6)&1;
 s.bridge=(s.phase&127)>=82;
 if(s.crack && ++s.crack==100)s.crack=0;
 s.wind=(s.phase&127)<52?0:1+(s.phase>>7);
 yard_physics();
 assert(s.y>=21 && s.y<=140 && s.f<4 && (s.climb+s.fall<2 || !s.climb));
 assert(s.x>=s.map.left[s.f] && s.x<=s.map.right[s.f]);
 assert(!!s.climb+!!s.jump+!!s.fall+!!s.spring<=1);
 }
}
void show(const char* name){
 printf("%-22s %3d,%3d deck%d climb%d jump%d spring%d fall%d air%d\n",name,s.x,s.y,s.f,s.climb,s.jump,s.spring,s.fall,s.air_count);
}
void ladders(void){
 int ok=0,down=0,miss=0;
 for(int stage=0;stage<8;stage++)for(int k=0;k<6;k++)for(int t=0;t<256;t++){
   int bottom=k/2,top=bottom+1+(boards[stage].kind[k]==DOUBLE), x=boards[stage].rung[k];
   int kind=boards[stage].kind[k],start=0;
   init(stage+1,bottom,x);s.phase=t;
   for(int i=0;i<180;i++){
    tick(J_UP|(kind==HANG && !i ? J_A:0),1);
    if(s.f==top){ok++;break;}
    if(kind==BROKEN && s.climb && s.y==ground(bottom,x)-14){
      tick(J_UP,60);assert(s.climb && s.f==bottom);
      tick(J_LEFT|J_UP,14);
      if(s.f==bottom && !s.climb)ok++;else if(miss++<10)show("broken left");
      break;
    }
    if(i==179){
      if(miss++<10){printf("stage %d k%d t%d ",stage+1,k,t);show("missed");}
    }
   }
   if(kind==BROKEN || kind==LIFT)continue;
   init(stage+1,top,x);s.phase=t;
   for(int i=0;i<48;i++){
    tick(J_DOWN,1);
    if(s.f==bottom){down++;break;}
    if(i==47 && miss++<10){printf("stage %d k%d t%d ",stage+1,k,t);show("missed down");}
   }
 }
 printf("ascended/refuged %d descended %d missed %d\n",ok,down,miss);
 assert(miss==0 && ok==12288 && down==9472);
}
void collisions(void){
 one_roller(7,2,133);s.stars=3;update();
 assert(s.lives==3 && s.balls[0].f==OFF && !s.pest_active); printf("final star, lives %d, all gone %d\n",s.lives,s.balls[0].f==OFF);
 one_roller(1,1,59);s.balls[0].f=OFF;s.pressed=J_A;update();
 assert(s.lives==3 && s.jump); printf("jump under acorn, lives %d, jump %d\n",s.lives,s.jump);
 one_roller(3,1,105);s.used=1;s.power=FREEZE;s.duration=1;update();
 assert(s.lives==3 && s.immunity); printf("thaw, lives %d, immunity %d\n",s.lives,s.immunity);
 one_roller(6,2,32);s.crack=25;s.pest_f=2;s.pest_x=70;update();update();
 assert(s.pest_f==1); printf("critter drops after crack %d\n",s.pest_f==1);
 one_roller(3,1,70);s.power=FREEZE;s.duration=42;s.used=1; int frozen=1;
 for(int i=0;i<40;i++){update();if(s.balls[0].x!=70 || s.lives!=3)frozen=0;}
 assert(frozen); printf("frozen %d\n",frozen);
 one_roller(3,1,56);s.shield=1;update();assert(!s.shield && s.lives==3); printf("shield consumed %d lives %d\n",!s.shield,s.lives);
 one_roller(3,1,56);s.power=BAT;s.duration=100;update();assert(s.balls[0].f==OFF && s.score==200 && s.lives==3); printf("bat clear %d score %d lives %d\n",s.balls[0].f==OFF,s.score,s.lives);
 one_roller(5,2,69);s.lives=2;update();assert(s.used && s.lives==3); printf("heart restored %d lives %d\n",s.used,s.lives);
 one_roller(4,2,108);s.y=25;s.spring=22;yard_items();assert(s.yp==0); printf("spring star y %d\n",s.yp);
 for(int y=0;y<8;y++){
  reset(y,1,0);s.x=s.map.power_x;s.f=s.map.power_y;s.y=ground(s.f,s.x);yard_items();int score=s.score;yard_items();
  assert(score==s.score && s.used);
  for(int f=0;f<3;f++){s.x=s.map.stars[f];s.f=f;s.y=ground(f,s.x);yard_items();score=s.score;yard_items();assert(score==s.score);}
  assert(s.stars==7);
 }
 puts("one time pickup checks passed");
}
void pacing(void){
 // In the same opening second, the first Family apple travels half as
 // far as its Arcade counterpart. The first landing stays clear.
 for(int mode=0;mode<=1;mode++){
  reset(0,mode,0);
  assert(s.launch==(mode?54:120));
  for(int i=0;i<60;i++)update();
  assert(s.balls[0].x==(mode?68:98));
  if(!mode)assert(open_lane(1) && open_lane(TOP));
 }
 // A child should be able to jump in place from one sprite width away.
 for(int gap=12;gap<=20;gap++){
  reset(0,0,0);
  s.balls[0].x=s.x+gap;
  s.pressed=J_B;update();s.pressed=0;
  for(int t=0;t<40;t++)update();
  assert(!s.hits && !s.jump && s.score==100 && s.balls[0].f==OFF);
 }
 for(int yard=0;yard<8;yard++){
  reset(yard,0,0);
  assert(open_lane(1));
  for(int t=0;t<2400;t++){
   ++s.phase;s.immunity=2;
   yard_environment();yard_traffic();
   int count=0;
   for(int i=0;i<COUNT;i++)count+=s.balls[i].f!=OFF;
   assert(count<=(yard<4?2:3));
  }
 }
 puts("Opening rollers 30 vs 60 pixels in 60 ticks, standing jumps and Family roller caps passed");
}
int main(void){
 ladders();collisions();pacing();
 int worst=0;
 for(int y=0;y<8;y++)for(int a=0;a<2;a++)for(int l=0;l<=2;l++)for(int pos=0;pos<8;pos++){
 reset(y,a,l);s.x=10+pos*16;s.f=pos%3;s.stars=pos%3;
 int last=0,age[4]={},longest=0,worstidx=0,beat=0;
 for(int t=0;t<200000;t++){
   s.phase++;s.immunity=2;
   uint8_t serial=s.serial;
   yard_environment();
   yard_traffic();
   for(int i=0;i<4;i++){
     Roller* p=&s.balls[i];
     if(p->f==OFF){age[i]=0;continue;}
     if(p->f>3 || p->y>136 || p->x<2 || p->x>158){printf("BAD %d %d %d %d %d %d %d %d %d\n",y,a,l,t,i,p->x,p->y,p->f,p->dir);return 1;}
     if(++age[i]>longest){longest=age[i];worstidx=i;}
   }
   if(s.serial!=serial)last=t;
   if(t-last>beat)beat=t-last;
 }
 if(longest>3000 ||beat>2500){
   printf("stall Y%d a%d l%d pos%d longest %d idx %d gap %d",y+1,a,l,pos,longest,worstidx,beat);
   for(int i=0;i<4;i++)printf(" x%d f%d d%d w%d",s.balls[i].x,s.balls[i].f,s.balls[i].dir,s.balls[i].warn);
   return 1;
 }
 if(beat>worst)worst=beat;
 }
 printf("worst interval %d\n",worst);

 unsigned special=0;
 unsigned long laps=0;
 for(int y=0;y<8;y++)for(int a=0;a<2;a++)for(int l=0;l<=2;l++)for(int pos=0;pos<8;pos++){
  reset(y,a,l);int oldkey=0,hold=0;
  for(int t=0;t<100000;t++){
   if(!hold){
    s.held=toss()%64;
    hold=toss()%45+1;
   }
   s.pressed=s.held & ~oldkey;
   oldkey=s.held;
   hold--;
   s.frame++;if(s.frame>=60){s.frame=0;if(s.seconds)s.seconds--;}
   update();laps++;
   if(s.f>3 || s.y>136 || s.x>154 || s.x<6 || s.y<20 || s.air_count>8 || s.combo>3 || s.jump>31 || s.spring>31 || s.stars>7 || s.lives>3 || s.pest_y>136 || s.amount>54){
    printf("FAIL Y%d a%d l%d f%d x%d y%d jump%d spring%d air%d combo%d lives%d pest%d\n", y+1,a,l,s.f,s.x,s.y,s.jump,s.spring,s.air_count,s.combo,s.lives,s.pest_y);return 1;
   }
   if(!s.lives || (s.f==3&&!s.climb && !s.stun && delta(s.x,s.map.goal)<=20 && (s.stage!=7 || s.stars==7))){reset(y,a,l);special++;}
  }
 }
 printf("Random frames %lu resets %u\n",laps,special);
}

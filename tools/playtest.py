"""Fresh-boot regression. Read the visible tile map and OAM. Drive only buttons."""
from io import BytesIO
from pathlib import Path
from pyboy import PyBoy
from yards import floor, stages
import os
root=Path(__file__).resolve().parents[1]
ROM=(root/'build/Backyard Kingdom.gbc').read_bytes()
GLYPHS=" ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!?<>-."
OUT=os.getenv('PHOTOS')
class Run:
    def __init__(self,ram=None,record=None,cartridge=None):
        self.record=record
        self.catches=0
        self.pickups=set()
        self.game=PyBoy(str(cartridge) if cartridge else BytesIO(ROM),window='null',ram_file=ram,sound_emulated=bool(record))
        self.game.set_emulation_speed(0)
        self.mem=self.game.memory
        self.held=set()
        self.peak=0
        self.game.tick(160,True)
    def text(self,line=-1):
        addr=0x9c00 if line==-1 else 0x9800+line*32
        return ''.join(GLYPHS[n] if n<len(GLYPHS) else '_' for n in self.mem[addr:addr+20])
    def pos(self):
        m=self.mem
        if not m[0xfe00]:return (0,0,0)
        return (min(m[0xfe01],m[0xfe09])+4,m[0xfe00]+8,m[0xfe02]//9+(6 if m[0xfe03]&8 else 0))
    def tick(self,buttons='',frames=1):
        keys=set(buttons.split())
        for key in self.held-keys:self.game.button_release(key)
        for key in keys-self.held:self.game.button_press(key)
        self.held=keys
        for _ in range(frames):
            self.game.tick(1,True,bool(self.record))
            if self.record:self.record(self.game)
            lines=[0]*144
            for addr in range(0xfe00,0xfea0,4):
                row=self.mem[addr]-16
                for i in range(max(0,row),min(144,row+8)):lines[i]+=1
            self.peak=max(self.peak,max(lines))
            assert self.peak<=10,(self.game.frame_count,self.pos(),self.peak)
    def snap(self,name):
        if OUT:
            print(name,self.game.frame_count,self.pos(),self.text(),self.text(8),flush=True)
            self.game.screen.image.resize((480,432),0).save(Path(OUT)/(name+'.png'))
    def tap(self,key,d=15):
        self.tick(key,4);self.tick('',d)
    def wait(self,word,line=-1,n=450):
        for _ in range(n):
            if word in self.text(line):return
            self.tick()
        self.snap('error')
        raise AssertionError((word,self.pos(),self.text(),self.text(7),self.text(8)))
    def choose(self,hero=0,arcade=0,duo=0):
        self.snap('title')
        assert 'PRESS START' in self.text(15),self.text(15)
        self.tap('start',25)
        self.snap('picker')
        if arcade:self.tap('down')
        for _ in range(hero):self.tap('right')
        if duo:self.tap('select');self.tap('a')
        self.hero=hero
        self.arcade=arcade
        self.snap('chosen')
        assert ('ARCADE' if arcade else 'FAMILY') in self.text(8)
        assert ('KAIA','MAX','MOM','DAD')[(hero+duo)%4] in self.text(14)
        assert ('PLAYER 2' if duo else 'SOLO') in self.text(15)
        self.tap('start')
        self.snap('intro')
    def stop(self):
        self.game.stop(save=False)
    def hazards(self,x,y,direction):
        m=self.mem
        for j in range(0xfe24,0xfea0,4):
            t=m[j+2]
            if not m[j]:continue
            if (54<=t<86 and (t-54)%4==0) or (91<=t<=106 and (t-91)%4==0):
                ex,ey=m[j+1],m[j]-2
            elif t in (134,136,137):
                ex,ey=m[j+1]-4,m[j]-8
            else:continue
            if abs(y-ey)<7 and 10<=(ex-x)*direction<=29:return True
        return False
    def yard(self,index,other=False):
        board=stages[index]
        self.wait('Y'+str(index+1),n=780)
        self.tick('',3)
        self.snap(f'yard{index}')
        f=0
        last=-99
        routes=[[72,32,112],[88,32,64],[112,128,32],[104,32,120],[128,96,80],[88,120,64],[56,112,80],[88,48,120]]
        alt=[[120,32,56],[48,32,128],[48,128,88],[40,72,120],[40,96,24],[40,32,64],[128,112,40],[32,48,72]]
        route=(alt if other else routes)[index]
        for t in range(1550):
            hud=self.text().strip()
            if hud.endswith('Y'+str(index+1)) and self.mem[0x9c03]:
                self.pickups.add((index+1,self.mem[0x9c03]))
            if hud.startswith(('PERFECT','ALL STARS','HIGH FIVE','GORILLA HUG','TIME BONUS')):
                self.tick('',8);self.snap('clear'+str(index));return True
            if 'SO CLOSE!' in self.text(8):return False
            x,y,pose=self.pos()
            if not x:self.tick();continue
            if pose not in (3,4,5,12,13,18):
                for i in range(4):
                    if floor(board,i,x)==y:f=i
            target=route[f] if f<3 else board.goal
            collecting=index==7 and f<3 and self.mem[0x9c04+f]!=254
            if collecting:target=board.stars[f]
            distance=abs(x-target)
            direction=1 if target>x else -1
            jump=pose in (3,12,13)
            if pose==4:
                key='up'
            elif f<3 and distance<=4 and not collecting:
                key='up'
                if board.ladders[f][1 if target==board.ladders[f][0]*8 else 3]=='h' and not jump and t-last>12:
                    key+=' a';last=t
            else:
                key='right' if direction>0 else 'left'
                need=False
                if board.gap and board.gap[0]==f:
                    _,a,b=board.gap
                    edge=a*8 if direction>0 else (a+b)*8
                    need=-1<=direction*(edge-x)<=8 and (target-edge)*direction>0
                if not jump and pose!=5 and t-last>10 and (need or (distance>10 and self.hazards(x,y,direction))):
                    key+=' a';last=t
            if os.getenv('TRACE')==str(index) and not t%16:print(t,x,y,pose,f,target,key,hud,flush=True)
            self.tick(key)
        self.snap('stuck')
        raise AssertionError(('timeout',index,self.pos(),f,target,self.text()))
    def bonus(self):
        self.wait('CATCH STARS')
        self.tick('',4)
        count=0
        last=0
        for _ in range(355):
            if 'CATCH STARS' not in self.text():break
            x=self.pos()[0]
            target=self.mem[0xfe25]-4
            t=self.mem[0xfe26]
            if t==118 and last==88:count+=1
            last=t
            self.tick('' if abs(x-target)<3 else ('right' if target>x else 'left'))
        assert count==6,('bonus',count)
        self.catches+=count
    def finish(self,other=False,duo=False,custom=False):
        retries=0
        for i in range(8):
            for turn in range(1+duo):
                if duo:
                    self.wait('PLAYER '+str(turn+1),n=780)
                    assert ('KAIA','MAX','MOM','DAD')[(self.hero+turn)%4] in self.text()
                    self.tap('start')
                while not self.yard(i,other):
                    retries+=1
                    assert retries<=5,('retry',i)
                    self.tap('a',15)
                    if duo:self.wait('PLAYER');self.tap('a')
                if i in (2,5):self.bonus()
        self.wait('KINGDOM LIGHTS')
        self.wait('INITIALS',7)
        self.tick('',6);self.snap('initials')
        assert ('KAIA','MAX','MOM','DAD')[self.hero] in self.text(9)
        if custom:
            self.tap('up');self.tap('right');self.tap('down')
            assert 'L  Z  I' in self.text(11)
        self.tap('a',22)
        if duo:
            self.wait('INITIALS',7)
            assert ('KAIA','MAX','MOM','DAD')[(self.hero+1)%4] in self.text(9)
            self.tap('a',22)
        self.wait('YOU WIN',8)
        self.tick('',8);self.snap('win')
        return retries

def title_flow():
    r=Run()
    try:
        assert "PRESS START" in r.text(15)
        r.tick('right',20)
        assert "FAMILY" not in r.text(8)
        r.tick('start',180)
        assert "FAMILY" in r.text(8) and "KAIA" in r.text(14)
        r.tick('',900)
        assert "KAIA" in r.text(14)
        r.tap('right');r.tap('b',38)
        assert 'PRESS START' in r.text(15)
        r.tap('start',35)
        assert 'MAX' in r.text(14)
        r.tap('start')
        r.wait('Y1')
    finally:r.stop()
    print('Passed title, held Start, picker idle, Back, Max selection and fresh start')

def mode_picker():
    """Both mode cards stay visible while either player chooses a hero."""
    r=Run()
    try:
        r.tap('start',30)
        panel=lambda:r.game.screen.image.crop((0,0,160,56)).tobytes()
        family=panel()
        assert "FAMILY" in r.text(8)
        r.tap('up')
        assert panel()==family
        r.tick('down',145)
        arcade=panel()
        assert "ARCADE" in r.text(8) and arcade!=family
        r.tap('right',24)
        assert panel()==arcade and "MAX" in r.text(14)
        r.tap('down')
        assert panel()==arcade
        r.tap('select')
        r.tap('a')
        r.tap('up')
        assert "PLAYER 2" in r.text(15) and panel()==arcade
        r.tap('b')
        r.tap('up')
        assert "PLAYER 1" in r.text(15) and panel()==family
        r.tap('select')
        r.tap('start')
        r.wait('Y1')
        assert "FAM" in r.text()
    finally:r.stop()
    print('Passed visible mode cards, directional choice, hero changes, shared mode and return to solo')

def controls():
    r=Run()
    try:
        r.wait('DEMO',n=900)
        r.tick('',46)
        r.tap('start',42)
        assert 'FAMILY' in r.text(8)
        r.tap('start')
        r.wait('Y1')
        r.tap('start',40)
        assert 'B EXIT' in r.text()
        before=r.pos()
        r.tick('right',100)
        assert before==r.pos()
        r.tap('start')
        assert 'Y1' in r.text()
        r.tap('b',8)
        assert r.pos()[1]<120
        r.tick('',45)
        r.tap('start');r.tap('b');assert 'QUIT?' in r.text()
        r.tap('b');assert 'B EXIT' in r.text()
        r.tap('b');r.tap('a',42)
        assert 'PRESS START' in r.text(15)
        r.choose(0,1)
        r.wait('Y1')
        r.wait('SO CLOSE',8,5000)
        r.tap('a');r.wait('Y1')
        assert 'Y1' in r.text()
        assert list(r.mem[0x9c00:0x9c03])==[250]*3
        assert '00000' in r.text()
    finally:r.stop()
    print('Passed demo, start, pause, B jump, exit, Arcade hearts and retry')

def recovery():
    r=Run()
    try:
        r.choose();r.wait('Y1')
        r.tick('right',35);r.tick('right a',47);r.tick('up',85)
        r.tick('left',13);r.tick('up',100)
        assert r.pos()==(104,81,4),r.pos()
        r.tick('right',8)
        assert r.pos()[1]>=92 and r.pos()[0]>104
    finally:r.stop()
    r=Run()
    try:
        r.choose()
        for i in range(2):assert r.yard(i)
        r.wait('Y3',n=800)
        r.tick('right',27);r.tick('up',45)
        assert r.pos()[:2]==(48,98),r.pos()
        r.tick('right',49)
        assert r.pos()[1]==128
        r.tick('left',35);r.tick('up',45);r.tick('right',60)
        assert r.pos()[0]>105 and r.pos()[1]<100,r.pos()
    finally:r.stop()
    r=Run()
    try:
        r.choose()
        for i in range(7):assert r.yard(i)
        r.wait('Y8',n=800)
        r.tick('left',22);r.tick('left a',24);r.tick('up',40)
        r.tick('left',32);r.tick('up',35)
        r.tick('right',19);r.tick('up',45)
        assert 'DOWN FOR STARS' in r.text()
        r.tick('down',45)
        assert r.pos()[1]>60 and 'Y8' in r.text()
    finally:r.stop()
    print('Passed broken ladder refuge and exit, held Up, Family gap recovery, missed stars and return')

def records():
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as d:
        cartridge=Path(d)/'test.gbc'
        cartridge.write_bytes(ROM)
        run=Run(cartridge=cartridge)
        run.choose()
        run.finish(custom=True)
        score=run.text(14)[-5:]
        run.game.stop(save=True)
        run=Run(cartridge=cartridge)
        try:
            run.tap('b',35)
            assert 'KAIA LZI' in run.text(10) and score in run.text(10),run.text(10)
            run.tap('select',20)
            assert 'BEST' in run.text(9) and score in run.text(10)
            run.tap('right')
            assert 'ARCADE' in run.text(7) and '-----' in run.text(10)
            run.tap('b',30)
            assert 'PRESS START' in run.text(15)
        finally:run.stop()
    print('Passed initials editing, full emulator restart, high scores, personal best and separate modes')

def matrix():
    from hashlib import sha256
    print('Testing',len(ROM),'bytes',sha256(ROM).hexdigest(),flush=True)
    peak=rounds=caught=frames=0
    collected=set()
    for mode in (0,1):
        for hero in range(4):
            for alternate in (False,True):
                for duo in ([0,1] if hero==mode else [0]):
                    r=Run()
                    try:
                        r.choose(hero,mode,duo)
                        repeats=3 if hero==3 and not alternate and not duo else 1
                        retries=0
                        for lap in range(repeats):
                            if lap:r.tap('a')
                            retries+=r.finish(bool(lap&1)^alternate,duo)
                            assert r.text(14)[-5:].isdigit()
                            rounds+=1
                        assert r.catches==12*(1+duo)*repeats
                        collected.update(r.pickups)
                        peak=max(peak,r.peak)
                        frames+=r.game.frame_count-160
                        caught+=r.catches
                        print(('Family','Arcade')[mode],('Kaia','Max','Mom','Dad')[hero],
                              ('direct','alternate')[alternate],1+duo,'player(s)',repeats,
                              'finish(es)',retries,'retries',r.text(14)[-5:],flush=True)
                    finally:r.stop()
    print(rounds,'endings,',caught,'bonus stars,',frames,'frames, peak sprites per scanline',peak)
    expected={(1,253),(2,19),(3,2),(4,6),(5,7),(6,253),(7,19),(8,2)}
    assert expected<=collected,expected-collected
    print('All eight yards gave the expected pickup indicator')
    title_flow();mode_picker();controls();recovery();records()
if __name__=='__main__':matrix()

"""Reproducible control noise, pause and restart checks. Never inject game state.

Run after rom_build with captureDebugArtifacts enabled. Only the compiled ROM
and the address of its Yard structure are used. PyBoy receives button input
through the same driver as the complete-game tests. A short debug read checks
for silent freezes even after the bonus timer has expired.
"""
from argparse import ArgumentParser
from collections import Counter, deque
from hashlib import sha256
from random import Random
import re
from playtest import Run, ROM, root, stages


def state_address():
    symbol_file=root/'build/Backyard Kingdom.gbc.debug/symbols.noi'
    # Both release maps put the Yard structure at the same address.
    # Other builds must use the symbol file from their own compiler run.
    if sha256(ROM).hexdigest() in (
        'af4826eae81dde4b2ccff4d686736e324ad965c01189a5fa95693778c16da989',
        'a1468308817c7bd43112bc7b5e12a45f0cc59c60e5c7b53ae8de6ca518f08128',
    ):
        return 0xC306+34
    symbols=symbol_file.read_text()
    # kingdom.h, SDCC byte alignment. Read hero through fall, before optional fields.
    return int(re.search(r'DEF _s 0x([0-9a-fA-F]+)',symbols)[1],16)+34


def reach(index,mode):
    r=Run()
    r.choose(index%4,mode)
    for i in range(index):
        retries=0
        while not r.yard(i):
            retries+=1
            assert retries<=4,('approach',i)
            r.tap('a',15)
        if i in (2,5):r.bonus()
    r.wait(f'Y{index+1}',n=780)
    r.tick('',5)
    return r


def run(index,mode,length,seed,addr):
    rng=Random((seed<<4) | (mode<<3) | index)
    r=reach(index,mode)
    samples=Counter()
    last=deque(maxlen=12)
    decks=set()
    read=lambda:r.mem[addr:addr+25]
    goal=stages[index].goal
    state=read()
    assert state[:3]==[index%4,index,mode] and state[13]==stages[index].start,(
        'Check symbol file and the Yard prefix in kingdom.h',state)
    frozen=0
    inputs=0
    pause_at=90
    try:
        for t in range(length):
            if state[4]==0:
                assert mode
                r.wait('SO CLOSE',8,n=120)
                r.tap('a',20)
                r.wait(f'Y{index+1}',n=250)
                r.tick('',4)
                state=read()
                assert state[4]==3
                inputs=0
                samples['retries']+=1
            if t>=pause_at:
                r.tick('start',6)
                assert 'B EXIT' in r.text(),r.text()
                paused=read()[10:]
                pos=r.pos()
                for key in ('up left select','down right',''):
                    r.tick(key,5)
                    assert read()[10:]==paused and pos==r.pos(),('moved during pause',pos,r.pos())
                if samples['pause']%4 in (0,1):
                    r.tap('b',6)
                    assert 'QUIT?' in r.text() and read()[10:]==paused,r.text()
                    if samples['pause']%4==0:
                        r.tap('b',6)
                        assert 'B EXIT' in r.text() and read()[10:]==paused,r.text()
                    samples['quit_cancel']+=1
                r.tap('start' if samples['pause']%2 else 'a',4)
                assert 'B EXIT' not in r.text(),r.text()
                state=read()
                samples['pause']+=1
                pause_at=t+rng.randrange(125,270)
                inputs=0
                if not state[4]:continue
            if inputs==0:
                # Each minute includes quick direction reversals, jump spam,
                # extended holds, diagonal ladder approaches, and neutral rests.
                direction=rng.choice(('left','right','','left','right'))
                vertical=rng.choice(('','up','up','','down','',''))
                action=rng.choice(('','','a','b','a b',''))
                keys=' '.join(k for k in (direction,vertical,action) if k)
                inputs=rng.choice((1,1,1,2,2,4,8,12,18,25,34,46)) if t%600>=110 else 1
                if not keys:inputs=min(inputs,6)
                last.append((t,keys,inputs))
            x,y,f=state[13:16]
            # Do not walk into the high five. Preserve an uninterrupted soak.
            if (f==3 or (f==2 and state[23])) and abs(goal-x)<35:
                keys='left down' if goal>80 else 'right down'
                inputs=1
            inputs-=1
            if ' ' in keys:samples['combined']+=1
            if set(keys.split())!=r.held:samples['changes']+=1
            r.tick(keys)
            prev=state
            state=read()
            x,y,f=state[13:16]
            assert state[:3]==[index%4,index,mode] and state[4]<=3,state
            # CPU might still be clamping a step or resetting a timer at
            # VBlank. Validate actual rendered coordinates more strictly.
            assert 2<=x<=158 and 20<=y<=133 and f<4,(x,y,f)
            assert state[18]<=1 and state[19]<6 and state[20]<4 and state[21]<=32 and state[23]<=32,state
            px,py,pose=r.pos()
            assert 6<=px<=154 and 24<=py<=130 and pose<20,('actor',r.pos())
            decks.add(f)
            for field,name in ((18,'ladder'),(21,'jump'),(23,'spring'),(24,'fall')):
                if state[field] and not prev[field]:samples[name]+=1
            frozen=frozen+1 if state[10]==prev[10] else 0
            assert frozen<=4,('game clock stopped',r.text(),r.text(8))
        if not state[4]:
            r.wait('SO CLOSE',8,n=120);r.tap('a',20)
            r.wait(f'Y{index+1}',n=250);r.tick('',4)
        # Verify that pause, quit, fresh start and jump still work after stress.
        r.tick('start',6)
        assert 'B EXIT' in r.text(),r.text()
        r.tap('b',6)
        assert 'QUIT?' in r.text(),r.text()
        r.tap('a',40)
        assert 'PRESS START' in r.text(15)
        r.tap('start',25)
        assert ('ARCADE' if mode else 'FAMILY') in r.text(8)
        r.tap('start')
        r.wait('Y1',n=500)
        # A keyboard can report both sides of every axis at the same time.
        r.tick('left right up down',10)
        assert r.pos()[:2]==(16,128),('opposing directions',r.pos())
        r.tick('right b',10)
        assert r.pos()[0]>16 and r.pos()[1]<124,('restart',r.pos())
        print(('Family','Arcade')[mode],index+1,length,'frames, decks',sorted(decks),
              'peak',r.peak,dict(samples),flush=True)
        return samples,r.peak
    except Exception:
        print('Repro seed',seed,'mode',mode,'yard',index+1,'tick',t,'recent input',list(last),
              'state',state,'HUD',r.text(),flush=True)
        raise
    finally:
        r.stop()


def main():
    parser=ArgumentParser()
    parser.add_argument('--frames',type=int,default=4800,help='gameplay frames per mode per yard')
    parser.add_argument('--seed',type=int,default=721)
    parser.add_argument('--yard',type=int,choices=range(1,9))
    parser.add_argument('--mode',type=int,choices=(0,1))
    args=parser.parse_args()
    print('ROM',sha256(ROM).hexdigest(),'seed',args.seed,flush=True)
    addr=state_address()
    totals=Counter()
    peak=frames=0
    assert args.frames>0
    for mode in range(2) if args.mode is None else (args.mode,):
        for i in range(8) if args.yard is None else (args.yard-1,):
            samples,n=run(i,mode,args.frames,args.seed,addr)
            totals.update(samples)
            peak=max(n,peak)
            frames+=args.frames
    print('Passed',frames,'stress frames, peak sprites per line',peak,dict(totals))

if __name__=='__main__':main()

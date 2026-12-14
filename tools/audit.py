"""Repeat the slower, screen-led controller run, sound checks and battery recovery.

No saved states or gameplay edits. Corruption tests run only on throwaway
copies of an emulator save created by this test inside TemporaryDirectory.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import re
import numpy as np
import playtest
from playtest import Run, root, ROM

def amplitude_now(p):
    # PyBoy reserves one spare stereo pair on most frames. Only samples
    # before the current write head were generated during this frame.
    a=p.sound.ndarray[:p.sound.raw_buffer_head//2]
    return int(np.ptp(a.astype('int16'))) if len(a) else 0

def max_run():
    trace = (root/'tools/checks/max-route.txt').read_text().splitlines()
    buttons=dict(zip("rudlabsp","right up down left a b start select".split()))
    amplitude=[]
    def sample(p):
        amplitude.append(amplitude_now(p))
    r=Run(record=sample)
    try:
        titles=set()
        meter=0
        for row,seq in enumerate(trace):
            for keys,n in re.findall(r'([rudlabsp]*)([0-9]+)',seq):
                r.tick(" ".join(buttons[c] for c in keys),int(n))
                text=r.text()
                if text[-2]=='Y' and text[-1].isdigit() and max(amplitude[-int(n):])>0:
                    titles.add(int(text[-1]))
                if "CATCH STARS" in text:
                    meter=max(meter,list(r.mem[0x9c0d:0x9c13]).count(254))
                if text.strip()=='START PLAY   B SKIP' and int(n)>=55:
                    assert not max(amplitude[-15:])
            if row==1:assert "Y1" in r.text()
            if row==33:assert r.text()[15:17]=='00',r.text()
            if row==34:assert "GORILLA HUG" in r.text()
            if row==35:assert "INITIALS" in r.text(7)
        assert titles==set(range(1,9)),titles
        assert 'YOU WIN' in r.text(8) and 'MAX' in r.text(14),r.text(14)
        print('Max manual route, ending at frame',r.game.frame_count,'score',r.text(14)[-5:],
              'zero time, sound on all eight yards, bonus catch meter reached',meter,flush=True)
        assert meter>=5
    finally:r.stop()

def audio():
    samples=[]
    r=Run(record=lambda p:samples.append(amplitude_now(p)))
    try:
        r.choose()
        for i in range(8):
            r.wait('Y'+str(i+1),n=780)
            r.tick('',25)
            r.tap('start',110)
            assert 'B EXIT' in r.text() and max(samples[-40:])==0,i
            r.tap('start',90)
            assert max(samples[-85:])>0,i
            # Quit to title and take the regular route back to the next yard.
            r.tap('start');r.tap('b');r.tap('a',35)
            if i!=7:
                r.choose()
                for j in range(i+1):
                    assert r.yard(j)
                    if j in (2,5):r.bonus()
        print('All eight pauses silenced the output and all eight resumes restored sound',flush=True)
    finally:r.stop()

def persistence():
    with TemporaryDirectory() as temp:
        path=Path(temp)/'fresh.gbc'
        path.write_bytes(ROM)
        r=Run(cartridge=path)
        r.choose(0,0,1)
        r.finish(duo=True,custom=True)
        assert 'TIE!' in r.text(15)
        r.game.stop(save=True)
        save=path.with_suffix('.gbc.ram')
        data=save.read_bytes()
        assert len(data)==32768
        assert data[0x7800:0x7805]==b'BKA\x01\x02' and data[0x7900:0x7905]==b'BKA\x01\x01'
        for kind,expected in [('normal',2),('partial',1),('corrupt',1),('both bad',0)]:
            tmp=bytearray(data)
            if kind=='partial':tmp[0x7800]=0
            if kind in ('corrupt','both bad'):tmp[0x7807]^=8
            if kind=='both bad':tmp[0x7907]^=8
            save.write_bytes(tmp)
            probe=Run(cartridge=path)
            try:
                probe.tap('b',35)
                assert ('KAIA LZI' in probe.text(10))==(expected>=1)
                assert ('MAX  MAX' in probe.text(11))==(expected==2)
                probe.tap('right')
                assert 'ARCADE' in probe.text(7) and '-----' in probe.text(10)
            finally:probe.stop()
        print('Passed tie handling and clean, interrupted, corrupt and both-invalid score restores')

if __name__=='__main__':
    playtest.OUT=None
    print('ROM',sha256(ROM).hexdigest())
    max_run()
    persistence()
    audio()

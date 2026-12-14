"""Re-record the arcade demo with four fresh boots and normal button presses.

Run from the project root with Python, the packages in tools/requirements.txt
and FFmpeg on PATH. Optionally supply --ffmpeg /path/to/ffmpeg.
No emulator state is saved. The shot timings target the slower Family mode build.
"""
import argparse
from functools import lru_cache
from math import sin, cos, pi
from pathlib import Path
import random
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw
from playtest import Run
from lettering import letters, font

D = Path("design/previews")
video = Path("build/Backyard-Kingdom-Demo.mp4")
data, marks = [], []


def capture(folder, hero):
    samples, shots = [], {}
    path = folder / f"{hero}.rgb"
    with path.open("wb") as stream:
        def record(game):
            stream.write(game.screen.image.convert("RGB").tobytes())
            # The spare samples after the current write head belong to older frames.
            samples.append(game.sound.ndarray[:game.sound.raw_buffer_head // 2].copy())

        run = Run(record=record)
        run.snap = lambda name: shots.update({name: len(samples)})
        try:
            run.tick("", 260)
            run.tap("start", 54)
            for _ in range(hero or 4):
                run.tap("right", 38)
            run.tick("", 24)
            assert ("KAIA", "MAX", "MOM", "DAD")[hero] in run.text(14)
            run.hero, run.arcade = hero, 0
            run.tap("start")
            run.finish(other=hero == 2)
            run.tick("", 170)
        finally:
            run.stop()
    shots["audio"] = np.concatenate(samples)
    shots["idx"] = np.cumsum([0] + [len(block) for block in samples])
    marks.append(shots)
    data.append(np.memmap(path, dtype=np.uint8, mode="r").reshape(-1, 144, 160, 3))


def frame(hero, number):
    return Image.fromarray(data[hero][number])


def ix(hero, yard):
    return marks[hero][f"yard{yard-1}"] if yard else 0


GOLD='#ffcf60'
LIT='#fff4b6'
ICE='#fff6e2'
DEEP='#100f2b'
PINK='#ff8992'
sprites=Image.open('art/family.png').convert('RGBA')
glyphs=dict(zip(letters, font))
# Each cut is a contiguous burst of real play, except the four quick portraits.
# hero, yard (0 = menu), frame offset, duration, headline, subtitle, accent
scenes=[
    (0,0,0,112,'8 YARDS','1 GORILLA','1 OR 2 PLAYERS','#ff9161'),
    (0,0,0,128,'PICK YOUR','HERO','FAMILY OR ARCADE','#ffa2c4'),
    (0,1,5,220,'CLIMB TO','THE TOP!','BACKYARD','#ff94b1'),
    (1,2,35,150,'DODGE THE','ACORN','TREEHOUSE','#80efb7'),
    (3,3,20,130,'RIDE THE','LIFT','DRIVEWAY','#ffad78'),
    (0,0,280,126,'CATCH THE','STARS!','BONUS ROUND','#ffdd65'),
    (1,4,107,138,'JUMP THE','GAP','WINTER YARD','#82e6ff'),
    (2,5,1,138,'BOUNCE','HIGH!','PLAYGROUND','#e1a0ff'),
    (3,6,120,136,'DODGE THE','APPLES','CONSTRUCTION FORT','#ffa36b'),
    (1,7,5,158,'GRAB THE','LADDER','ROOFTOPS','#96bfff'),
    (0,8,114,226,'GET ALL','3 STARS','GORILLA KINGDOM','#ffda65'),
    (0,0,84,138,'GORILLA','HUG!','YOU WIN!','#ff98b3')]
assert sum(s[3] for s in scenes)==1800

def position(i,t):
    h,y,k,*_=scenes[i]
    if i == 1:
        return h, [276, 328, 370, 412][t//32] + t%32
    # Anchor the bonus and finale to actual clears, since the new pace
    # changes both travel time and jump timing in earlier yards.
    if i == 5:
        return h, marks[h]['clear2'] + k + t
    if i == 11:
        return h, marks[h]['clear7'] + k + t
    return h, ix(h,y) + k + t

def write(im,x,y,word,col,scale=1,sp=6,heavy=False):
    d=ImageDraw.Draw(im)
    for j,c in enumerate(word):
        for r,mask in enumerate(glyphs[c]):
            for b in range(5):
                if mask & (16>>b):
                    u=x+j*sp*scale+b*scale;v=y+r*scale
                    d.rectangle((u,v,u+scale-1+heavy,v+scale-1),col)

def star(d,x,y,size=1,c=GOLD):
    for a in range(-size,size+1):
        r=0 if abs(a)>size//2 else (size-2*abs(a))
        d.line((x-r,y+a,x+r,y+a),c)
    d.point((x,y),ICE)

def sky(im,i):
    d=ImageDraw.Draw(im)
    rng=random.Random(126)
    # The roofs meet the sky in the same palette as the current yard.
    grad=[('312052','a04c76'),('312052','a04c76'),('35224d','c76362'),('19344a','2d9183'),('382351','c5736c'),('272050','a55a92'),('202c56','4872a4'),('332251','a1548d'),('242242','945164'),('25234b','55579b'),('292054','9a4186'),('352053','b55885')][i]
    def rgb(c):return tuple(bytes.fromhex(c))
    for y in range(180):
        a,b,w=(rgb('100f2b'),rgb(grad[0]),(y//5*5)/105) if y<=105 else (rgb(grad[0]),rgb(grad[1]),min(1,((y-105)//3*3)/46))
        d.line((0,y,319,y),tuple(round(v+(w*(z-v))) for v,z in zip(a,b)))
    for _ in range(310):
        x=rng.randrange(320);y=rng.randrange(149)
        if 10<x<136 and 11<y<99:continue
        d.point((x,y),rng.choice(['#62518a','#6f578e','#51437a','#f6a181','#d6a6aa']))
    for x,y in [(5,40),(107,7),(133,64),(44,108),(317,87),(316,6),(10,105),(137,84),(238,6)]:
        star(d,x,y,2,'#df96ac')
    # Layered roofs, windows, eaves and backyard fence.
    for depth,(base,sh,lit,win) in enumerate([(144,'#463261','#80507b','#d48173'),(161,'#281f46','#583366','#ffb46c')]):
        x=-14
        while x<339:
            w=rng.randrange(18,37);p=x+w//2;y=base-rng.randrange(0,12);h=w//3
            d.rectangle((p+4,y-h+1,p+7,y),sh)
            d.polygon([(x,y),(p,y-h),(x+w,y),(x+w,163),(x,163)],sh)
            d.line((x-1,y,p,y-h,x+w+1,y),lit,2)
            d.line((x,y+2,p,y-h+2,x+w,y+2),sh)
            for a in range(x+5,x+w-3,8):
                if rng.random()>.36:
                    d.rectangle((a-1,y+2,a+4,y+8),lit)
                    d.rectangle((a,y+3,a+3,y+7),win)
                    d.line((a,y+5,a+3,y+5),sh)
                    d.line((a+2,y+3,a+2,y+7),sh)
            x+=w+3
    for x in range(-2,320,7):
        d.polygon([(x,158),(x+3,155),(x+6,158),(x+6,167),(x,167)],'#15162f')
        d.line((x,159,x+3,156,x+5,158),'#63507d')
    for x in range(0,320,16):
        d.rectangle((x,166,x+14,171),'#873451')
        d.rectangle((x,166,x+14,167),'#f17b48')
        d.line((x,166,x+14,166),LIT)
        d.point((x+2,169),'#f1a967')
    d.rectangle((0,172,319,179),DEEP)
    # Festoon lights.
    for x in range(0,146):
        y=98+round(14*sin(x*pi/145))
        d.point((x,y),'#a06481')
        if x%12==6:
            d.line((x,y+1,x,y+2),'#181531')
            d.rectangle((x-1,y+3,x+1,y+5),[GOLD,'#ff8a9b','#77e3e6'][(x//12)%3])
            d.point((x,y+3),ICE)

def border(im,x=146,y=18):
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((x-7,y-5,x+166,y+153),radius=7,fill='#0b0b23')
    d.rounded_rectangle((x-6,y-6,x+165,y+149),radius=5,fill='#8c3958',outline='#fb9652')
    d.rounded_rectangle((x-6,y-7,x+165,y+148),radius=5,fill='#382343',outline='#ffd87c')
    d.rounded_rectangle((x-4,y-5,x+163,y+147),radius=3,outline='#8f576c')
    d.rectangle((x-2,y-2,x+161,y+145),fill='#08091e')
    for u in (x-4,x+163):
        for v in (y-4,y+147):d.point((u,v),LIT)

def backdrop(i):
    h,y,k,dur,a,b,tag,accent=scenes[i]
    im=Image.new('RGB',(320,180),DEEP);d=ImageDraw.Draw(im)
    sky(im,i);border(im)
    # Game-native wordmark, two-line callout and nameplate.
    medal=sprites.crop((290,104,298,112)).resize((16,16),0)
    im.paste(medal,(11,12),medal)
    write(im,32,18,'BACKYARD KINGDOM','#6c3554',1)
    write(im,32,17,'BACKYARD KINGDOM',LIT,1)
    d.line((15,33,126,33),'#744367')
    for x in (14,127):d.rectangle((x-1,32,x+1,34),GOLD)
    for s,c,yy in [(a,ICE,43),(b,accent,63)]:
        write(im,16,yy+3,s,'#100e25',2,6)
        write(im,15,yy+2,s,'#89405b' if c==ICE else '#6a345a',2,6)
        write(im,15,yy,s,c,2,6)
    if y:
        d.rounded_rectangle((14,86,29,96),2,fill=accent)
        write(im,17,88,f'{y:02d}',DEEP)
        write(im,34,88,tag,LIT,1,6)
    else:
        write(im,15,88,tag,GOLD)
    return im

@lru_cache(None)
def piece(h,p,n):
    s=24 if h<4 else 32
    y=h*24
    return sprites.crop((s*p,y,s*(p+1),y+s)).resize((s*n,s*n),0)

def decorate(bg,i,t):
    im=bg.copy();d=ImageDraw.Draw(im)
    h,y,k,dur,a,b,tag,accent=scenes[i]
    # A small cast vignette using the game's original animation poses.
    if i==1:h=t//32
    if i==0 or i==11:
        for j,actor in enumerate((2,0,1,3)):
            tt=(t+j*18)%90
            pose=17 if tt<42 else (19 if tt>68 else 0)
            p=piece(actor,pose,1)
            if j>=2:p=p.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            im.paste(p,(5+j*26+(25 if j>=2 else 0),142-round(max(0,sin(tt*pi/42))*5)),p)
        ap=piece(4,1 if t%96<32 else 5 if t%96>72 else 0,1)
        im.paste(ap,(54,134),ap)
    else:
        ph=(t+15)%112
        pose=17 if ph<64 else (19 if ph>96 else 0)
        p=piece(h,pose,2);ap=piece(4,1 if ph<42 else (5 if ph>92 else 0),2)
        im.paste(p,(14,118-round(max(0,sin(ph*pi/64))*4)),p)
        im.paste(ap,(69,102),ap)
    for j,(x,v) in enumerate([(5,40),(107,7),(133,64),(44,108),(317,87),(316,6),(10,105),(137,84),(238,6)]):
        u=(t+33*j)%114
        if u<32:star(d,x,v,3 if 10<u<22 else 2,LIT)
    if i==11:
        for j,(x,y0) in enumerate([(101,132),(40,120),(81,113),(8,132)]):
            age=(t-26*j)%104
            if age<42:
                for angle in range(12):
                    r=age*.44
                    u=x+int(r*cos(angle*pi/6));v=y0+int(r*sin(angle*pi/6)+.003*age*age)
                    d.point((u,v),[LIT,PINK,'#83f1dc'][j%3])
    h,f=position(i,t)
    im.paste(frame(h,f),(146,18))
    return im

def gen():
    nm=0
    for i,s in enumerate(scenes):
        bg=backdrop(i)
        for t in range(s[3]):
            h,n=position(i,t)
            assert 25<data[h][n].mean()<155,(i,t,h,n)
            im=decorate(bg,i,t)
            yield im
            nm+=1
    assert nm==1800

def screenshots():
    for j,(i,t) in enumerate([(2,95),(3,46),(4,90),(6,69),(7,24),(8,61),(9,74),(10,54)]):
        h,n=position(i,t)
        frame(h,n).resize((480,432),0).save(D/f'Yard-{j+1:02}.png')
    for i,t,nm in [(5,53,"Bonus"),(11,16,"Finale"),(1,16,"Selection")]:
        h,n=position(i,t)
        frame(h,n).resize((480,432),0).save(D/(nm+'.png'))
    frames=[frame(0,t).resize((480,432),0) for t in range(0,256,4)]
    frames[0].save(D/'Backyard-Kingdom-Title.gif',save_all=True,append_images=frames[1:],duration=[70,60,70]*21+[70],loop=0,disposal=1,optimize=True)

def music(folder):
    parts=[]
    for i,s in enumerate(scenes):
        intervals=[(0,s[3])] if i!=1 else [(t,32) for t in range(0,128,32)]
        for t,frames in intervals:
            h,n=position(i,t)
            idx=marks[h]['idx']
            audio=marks[h]['audio'][idx[n]:idx[n+frames]].astype(np.float32)/32
            assert abs(len(audio)-frames*800)<5
            audio=np.pad(audio,((0,max(0,frames*800-len(audio))),(0,0)))[:frames*800]
            ramp=300 if i==1 else 620
            end=ramp if i!=11 else 8800
            audio[:ramp]*=np.linspace(0,1,ramp)[:,None]
            audio[-end:]*=np.linspace(1,0,end)[:,None]
            parts.append(audio)
    audio=np.concatenate(parts)
    assert audio.shape==(1440000,2)
    audio.tofile(folder/'raw.pcm')

def export(folder, ffmpeg):
    music(folder)
    raw = folder / "movie.rgb"
    images = []
    with raw.open("wb") as stream:
        for i, im in enumerate(gen()):
            stream.write(im.tobytes())
            if i % 5 == 0:
                images.append(im.resize((640, 360), 0))
    images[0].save(D / "Backyard-Kingdom-Demo.gif", save_all=True,
                   append_images=images[1:], duration=[80, 90, 80] * 120,
                   loop=0, disposal=1, optimize=True)
    subprocess.run([
        ffmpeg, "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "320x180", "-r", "60", "-i", str(raw),
        "-f", "f32le", "-ar", "48000", "-ac", "2", "-i", str(folder / "raw.pcm"),
        "-vf", "scale=1920:1080:flags=neighbor:out_color_matrix=bt709,format=yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-bf", "3", "-g", "120",
        "-af", "highpass=f=85,lowpass=f=8600,volume=3.25dB", "-c:a", "aac", "-b:a", "192k",
        "-ar", "48000", "-movflags", "+faststart",
        "-metadata", "title=Backyard Kingdom | All eight yards",
        "-metadata", "comment=Gameplay captured from the Game Boy Color ROM", str(video)
    ], check=True)


def verify(ffmpeg):
    def decode(*flags):
        return subprocess.check_output([ffmpeg, "-loglevel", "error", "-i", str(video), *flags, "-"])

    decoded = decode("-an", "-vf", "scale=320:180:flags=neighbor", "-pix_fmt", "rgb24", "-f", "rawvideo")
    pictures = np.frombuffer(decoded, dtype=np.uint8).reshape(1800, 180, 320, 3)
    for picture in pictures:
        # Test just the moving screen. The frame around it could mask a black recording.
        game = picture[18:162, 146:306]
        assert 35 < game.mean() < 130 and game.std() > 30
    pcm = decode("-vn", "-ar", "48000", "-ac", "2", "-f", "f32le")
    sound = np.frombuffer(pcm, dtype="<f4").reshape(-1, 2)
    assert 1440000 <= len(sound) < 1441024 and abs(sound).max() < 1
    assert np.min(sound[:1440000].reshape(30, 48000, 2).std(axis=(1, 2))) > 0.01
    print(f"{video} passed all 1,800 frames and 30 seconds of audio")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    options = parser.parse_args()
    D.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for hero in range(4):
            capture(folder, hero)
        screenshots()
        export(folder, options.ffmpeg)
        data.clear()
    verify(options.ffmpeg)

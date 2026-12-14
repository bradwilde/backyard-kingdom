"""Compare the opening apple in the two modes, in real time at 15 fps."""
from pathlib import Path
from PIL import Image, ImageDraw
from playtest import Run
from lettering import letters, font

preview = Path("design/previews")
def run(mode):
    r = Run()
    images = []
    try:
        r.tap('start', 30)
        if mode:
            r.tap('down')
        for t in range(30):
            images.append(r.game.screen.image.copy().convert('RGB'))
            r.tick('', 4)
        r.tap('start')
        r.wait('Y1')
        for t in range(276):
            # Arcade needs a later jump to clear the second apple on landing.
            jump = 98 if mode else 184
            r.tick('b' if jump <= t < jump+4 else '')
            if t % 4 == 0:
                images.append(r.game.screen.image.copy().convert('RGB'))
            if t==jump+38:
                assert int(r.text()[8:13]) >= 100, r.text()
                if mode:
                    assert list(r.mem[0x9c00:0x9c03]) == [250]*3
                print('Arcade' if mode else 'Family',r.text(),r.pos())
                assert r.pos()[:2] == (16,128)
    finally:
        r.stop()
    return images

def export():
    family, arcade = run(0), run(1)
    family[0].resize((480,432),0).save(preview/'Selection.png')
    frames = []
    for a,b in zip(family,arcade):
        image = Image.new('RGB',(336,171),'#100f2b')
        draw = ImageDraw.Draw(image)
        for x,screen,title,ink in [(5,a,'FAMILY','#81f8de'),(171,b,'ARCADE','#ffbf76')]:
            image.paste(screen,(x,22))
            draw.rectangle((x-1,21,x+160,166),outline=ink)
            for i,ch in enumerate(title):
                for j,mask in enumerate(font[letters.index(ch)]):
                    for k in range(5):
                        if mask & (16>>k):
                            u=x+45+12*i+2*k
                            draw.rectangle((u,4+2*j,u+1,5+2*j),fill=ink)
        frames.append(image.resize((672,342),0))
    frames[0].save(preview/'Game-modes.gif', save_all=True, append_images=frames[1:],
                   duration=[70,60,70]*(len(frames)//3), loop=0, disposal=1, optimize=True)

if __name__ == '__main__':
    export()

"""Compile the original pixel patterns and stage layouts as banked GBC art."""
from pathlib import Path
from PIL import Image,ImageDraw
from cast import sprite,gorilla,swatches
from lettering import letters,font

ROOT=Path(__file__).resolve().parents[1]
CORE=ROOT/"plugins/yard/engine/src/core"
ART=ROOT/"art"
def tile(im,x=0,y=0):
    data=[]
    for row in range(y,y+8):
        for plane in range(2):
            data.append(sum(((im.getpixel((x+i,row))>>plane)&1)<<(7-i) for i in range(8)))
    return bytes(data)

def pixels(line):
    im=Image.new("L",(8,8))
    for y,row in enumerate(line):
        for x in range(5):
            if row & (16>>x):im.putpixel((x+1,y),3)
    return im

def array(name,values,kind="uint8_t"):
    rows=[",".join(map(str,values[i:i+20])) for i in range(0,len(values),20)]
    return f"static const {kind} {name}[] = {{\n "+",\n ".join(rows)+"\n};\n"

def rgb(s):
    return tuple(bytes.fromhex(s))

def color(s):
    r,g,b=rgb(s)
    return (r>>3)|((g>>3)<<5)|((b>>3)<<10)

def palette(s):
    return [color(c) for c in s.split()]

# Sky, distant trees, rails, ladders, title highlights, pale type, ground, bunting.
palettes=[
"161835 303566 655995 fff0a4","161835 233457 255474 449187",
"241937 8a3950 e87142 ffd572","201937 86402c ffaa3e fff394",
"161835 a32c43 ff9840 ffe981","161835 485075 86e9e5 fff6d6",
"142036 185352 2a9660 a0e86c","161835 842750 e55865 fff2a2"]
from yards import stages
import platforms,action
platforms.geometry(CORE)

def scene(index):
    title=index==8
    pal=palettes.copy()
    im=Image.new("L",(160,144))
    d=ImageDraw.Draw(im)
    attr=Image.new("L",(20,18));a=ImageDraw.Draw(attr)
    def region(x,y,w,h,p):
        a.rectangle((x,y,x+w-1,y+h-1),fill=p)
    def stamp(x,y,rows):
        for v,line in enumerate(rows):
            for u,ch in enumerate(line):
                if ch!='.':d.point((x+u,y+v),int(ch))
    if not title:
        im=Image.new("L",(160,136));d=ImageDraw.Draw(im)
        attr=Image.new("L",(20,17));a=ImageDraw.Draw(attr)
        platforms.paint(index,im,attr,pal,stamp,region)
    else:
        region(0,1,20,6,4)
        d.rectangle((0,8,159,55),0)
        def logo(word,y,scale):
            x0=(160-(len(word)*6-1)*scale)//2
            for offset,shade in [(3,1),(1,2),(0,3)]:
                for j,ch in enumerate(word):
                    for r,mask in enumerate(font[letters.index(ch)]):
                        for col in range(5):
                            if mask & (16>>col):
                                x=x0+(6*j+col)*scale;yy=y+r*3+offset
                                d.rectangle((x,yy,x+scale-1,yy+2),2 if not offset and r>=5 else shade)
        logo("BACKYARD",8,3);logo("KINGDOM",34,3)
        for x in (7,146):stamp(x,41,["...3...","..232..","2233322","..232..","...3..."])
        region(0,8,20,2,5);d.rectangle((0,64,159,79),0)
        region(0,14,20,4,5);d.rectangle((0,112,159,143),0)
        # The player-specific portrait and its palettes are installed at runtime.
        d.rectangle((0,56,159,143),0)
        region(0,7,20,11,5)
        for x in (80,144):
            stamp(x,87,["...2...","..232..","2233322","..232..","...2..."])
        for x in range(88,144):
            d.point((x,104),2)
            d.point((x,105),1)
        d.rounded_rectangle((5,61,74,130),radius=4,outline=2)
        d.rounded_rectangle((6,62,73,129),radius=3,outline=1)
        region(1,8,8,8,0)
    if not title:
        gx=stages[index].goal//8-2
        ape,grid=gorilla(0)
        if not index%2:ape=ape.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        im.paste(ape,(gx*8,0))
        for j,p in enumerate(grid):
            attr.putpixel((gx+(j%4 if index%2 else 3-j%4),j//4),p)
    # Keep the HUD, labels and points readable over all themes.
    tiles=[tile(pixels(row)) for row in font]
    cells=[]
    for y in range(attr.height):
        for x in range(20):
            data=tile(im,x*8,y*8)
            if data not in tiles:tiles.append(data)
            cells.append(tiles.index(data))
    assert len(tiles)<=255,len(tiles)
    if title:
        assert len(tiles)<=190
        tiles.extend([tiles[0]]*(190-len(tiles)))
        chevron=action.pattern(["...33...","..3333..",".333333.","33.33.33","...33...","...33...","...33...","........"])
        tiles.extend([tile(chevron),tile(chevron.transpose(Image.Transpose.FLIP_TOP_BOTTOM))])
    if not title:
        print(index,"tiles",len(tiles))
        assert len(tiles)<=250
        tiles.extend([tiles[0]]*(250-len(tiles)))
        tiles.extend(tile(p) for p in action.hud_tiles())
    out='#pragma bank 255\n#include <gb/gb.h>\n#include <gb/cgb.h>\n'
    out+=array("colors",palette(" ".join(pal)),"palette_color_t")
    out+=array("pattern",b"".join(tiles))+array("cells",cells)+array("attrs",list(attr.tobytes()))
    out+=f"""void yard_scene_{index}(void) BANKED {{
    set_bkg_palette(0,8,colors);
    set_bkg_data(0,{len(tiles)%256},pattern);
    set_bkg_tiles(0,0,20,{attr.height},cells);
    VBK_REG=1;
    set_bkg_tiles(0,0,20,{attr.height},attrs);
    VBK_REG=0;
}}
"""
    (CORE/f"yard_scene_{index}.c").write_text(out)
    preview=Image.new("RGB",im.size)
    colors=[list(map(rgb,s.split())) for s in pal]
    for y in range(im.height):
        for x in range(160):preview.putpixel((x,y),colors[attr.getpixel((x//8,y//8))][im.getpixel((x,y))])
    preview.save(ART/f"board{index}.png")
for i in range(9):scene(i)
# Eight poses in CGB background bank 1, with the same palette assignment
# across poses. Index 0 in signed BG addressing is separate from OBJ tile 0.
poses=[];frames=[]
for flip in range(2):
    for pose in range(8):
        im,grid=gorilla(pose)
        assert grid==gorilla(0)[1]
        for t in range(16):
            if not flip:poses.extend(tile(im,t%4*8,t//4*8))
            frames.append(16*pose+(t//4)*4+(3-t%4 if flip else t%4))
(CORE/"yard_wave.c").write_text('#pragma bank 255\n#include <gb/gb.h>\n'+array("poses",poses)+array("frames",frames)+"""
void yard_gorilla(uint8_t stage) BANKED {
    VBK_REG=1;
    set_bkg_data(0,128,poses);
    uint8_t start=(stage&1)?1:15;
    for(uint8_t j=0;j<16;++j) {
        uint8_t x=start+(j&3),y=j>>2;
        set_bkg_tile_xy(x,y,get_bkg_tile_xy(x,y)|8|((stage&1)?0:32));
    }
    VBK_REG=0;
    set_bkg_tiles(start,0,4,4,frames+((stage&1)?0:128));
}
void yard_wave(uint8_t stage, uint8_t pose) BANKED {
    set_bkg_tiles(stage&1?1:15,0,4,4,frames+((stage&1)?0:128)+(pose<<4));
}
""")
pieces=[
["....113.","..11231.",".1222211","12332221","12322221","12222221",".122221.","..1111.."],
["..1111..",".122221.","12332221","12322221","12222211",".1222123",".112211.","..111..."],
["...33...","...33...","..3223..","33222233",".322223.","..3223..","..3..3..","........"],
[".22..22.","23322332","23333332","23333332",".233332.","..2332..","...22...","........"],
["...33...","..3333..",".333333.","33.33.33","...33...","...33...","...33...","........"]]

def compile_cast():
    preview=Image.new("RGBA",(24*20,4*24+32))
    out='#pragma bank 255\n#include <gb/gb.h>\n#include <gb/cgb.h>\n'
    colors=[]
    per_hero=[]
    grids=[]
    def add(im,grid,ox,oy):
        raw=[]
        for y in range(0,im.height,8):
            for x in range(0,im.width,8):
                raw.extend(tile(im,x,y))
        for y in range(im.height):
            for x in range(im.width):
                pixel=im.getpixel((x,y))
                attr=grid[y//8*(im.width//8)+x//8]
                if pixel:preview.putpixel((ox+x,oy+y),rgb(ramps[attr].split()[pixel])+(255,))
        return raw
    for i in range(4):
        ramps=swatches(i)
        colors.extend(palette(" ".join(ramps)))
        for j in range(20):
            im,grid=sprite(i,j)
            per_hero.extend(add(im,grid,j*24,i*24))
            grids.extend(grid)
    common=[]
    for i in range(8):
        im,grid=gorilla(i)
        add(im,grid,i*32,96)
    for item in action.rollers():common.extend(tile(item))
    for i,pattern in enumerate(pieces):
        im=Image.new('L',(8,8))
        for y,row in enumerate(pattern):
            for x,c in enumerate(row):
                if c!='.':im.putpixel((x,y),int(c))
        common.extend(add(im,[7 if i==2 else 6],270+10*i,104))
    for item in action.sprites():common.extend(tile(item))
    preview.save(ART/"family.png")
    assert len(common)<=74*16
    out+=array('colors',colors,'palette_color_t')+array('family',per_hero)+array('common',common)
    out+="""
void yard_sprites(uint8_t hero) BANKED {
    const uint8_t *pixels=family+((uint16_t)hero*2880);
    set_sprite_data(0,54,pixels);
    VBK_REG=1;
    set_sprite_data(0,126,pixels+864);
    VBK_REG=0;
    set_sprite_data(54,sizeof(common)/16,common);
    set_sprite_palette(0,8,colors+32*hero);
}
"""
    (CORE/'yard_sprites.c').write_text(out)
    (CORE/'yard_cast.h').write_text(array("costume",grids))

def compile_portraits():
    from PIL import ImageFilter
    source=Image.open(ART/"portraits.png").convert('RGB')
    side=source.width//2
    out='#pragma bank 255\n#include <gb/gb.h>\n#include <gb/cgb.h>\n'
    all_colors=[];portraits=[];attributes=[]
    for hero in range(4):
        start_x=side*(hero%2);start_y=side*(hero//2)
        portrait=source.crop((start_x,start_y,start_x+side,start_y+side))
        portrait=portrait.resize((64,64),Image.Resampling.LANCZOS).filter(ImageFilter.UnsharpMask(1,130,3))
        shirt=["ff5288","3757e5","c575df","478c50"][hero]
        low=["ae184f","1a256e","502969","194e3a"][hero]
        hair=["78352c","78352c","41374c","a13b15"][hero]
        palettes=[
            "14142a 30101b "+hair+" f89a72",
            "211120 "+hair+" ffb77e fffcec",
            "14142a "+low+" "+shirt+" ffe4c8",
            "1f1021 ab432a f88952 ffc688",
            "161835 a32c43 ff9840 ffe981","161835 485075 86e9e5 fff6d6",
            "28121c ec5c60 ffc589 fff9df","18152b "+hair+" "+shirt+" ffbe8e"]
        all_colors.extend(palette(" ".join(palettes)))
        ramps=[[rgb(c) for c in row.split()] for row in palettes]
        indexed=Image.new("L",(64,64))
        for y in range(0,64,8):
            for x in range(0,64,8):
                pixels=list(portrait.crop((x,y,x+8,y+8)).get_flattened_data())
                def fit(a):
                    error=0;indices=[]
                    for r,g,b in pixels:
                        costs=[2*(r-rr)**2+3*(g-gg)**2+(b-bb)**2 for rr,gg,bb in ramps[a]]
                        n=costs.index(min(costs))
                        error+=costs[n];indices.append(n)
                    return error,a,indices
                _,a,values=min(fit(i) for i in range(8) if i not in (4,5))
                attributes.append(a)
                for j,n in enumerate(values):indexed.putpixel((x+j%8,y+j//8),n)
                portraits.extend(tile(indexed,x,y))
    out+=array("photos",portraits)+array("attrs",attributes)+array("colors",all_colors,"palette_color_t")
    out+=array("cells",list(range(192,256)))
    out+="""
void yard_portrait(uint8_t hero) BANKED {
    set_bkg_palette(0,8,colors+32*hero);
    set_bkg_data(192,64,photos+((uint16_t)hero<<10));
    set_bkg_tiles(1,8,8,8,cells);
    VBK_REG=1;
    set_bkg_tiles(1,8,8,8,attrs+64*hero);
    VBK_REG=0;
}
"""
    (CORE/"yard_portraits.c").write_text(out)
compile_cast()
compile_portraits()

(CORE/'yard_extra.c').write_text('#pragma bank 255\n#include <gb/gb.h>\n'+array("icons",b''.join(map(tile,action.extra_tiles())))+"""
void yard_extras(void) BANKED {
    VBK_REG=1;
    set_sprite_data(128,sizeof(icons)/16,icons);
    VBK_REG=0;
}
""")

from splash import compile_card
compile_card(CORE,ART,font,letters,tile,pixels,palette,array,rgb)

from picker import compile_picker
compile_picker(CORE,tile,array,palette)

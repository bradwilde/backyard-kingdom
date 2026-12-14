"""Title card. A single fixed background and three animated characters."""
from PIL import Image, ImageDraw
from cast import sprite, gorilla, swatches
from action import pattern

def compile_card(core,art,font,letters,tile,pixels,palette,array,rgb):
    sky='13142f'
    bg=[sky+' 413166 9165a2 ffeaa3', sky+' 993b55 ff9951 fff28c']
    im=Image.new('L',(160,144))
    attrs=Image.new('L',(20,18))
    d=ImageDraw.Draw(im)
    a=ImageDraw.Draw(attrs)
    a.rectangle((0,0,19,6),1)
    # Bas-relief lettering with warm highlights, backed by a night sky.
    for word,y in [('BACKYARD',7),('KINGDOM',33)]:
        x0=(160-(6*len(word)-1)*3)//2
        for off,col in [(3,1),(1,2),(0,3)]:
            for j,ch in enumerate(word):
                for r,mask in enumerate(font[letters.index(ch)]):
                    for k in range(5):
                        if mask & (16>>k):
                            x=x0+j*18+k*3
                            yy=y+r*3+off
                            d.rectangle((x,yy,x+2,yy+2),2 if not off and r>=5 else col)
    for x,y in [(10,42),(149,42),(30,66),(130,66),(5,77),(154,77)]:
        d.line((x-3,y,x+3,y),2);d.line((x,y-3,x,y+3),2)
        d.rectangle((x-1,y-1,x+1,y+1),3)
    for x,y in [(4,17),(155,9),(79,3),(27,59),(37,63),(6,71),(121,57),(9,60),(48,67),(89,64),(125,74),(109,60),(139,58),(68,61),(146,70),(82,69)]:
        d.point((x,y),3)
    # Roofs and a string of porch lights, just above the garden rail.
    for x,h in [(0,12),(44,16),(56,13),(72,12),(93,16),(112,13),(156,14)]:
        d.polygon([(x-12,104),(x-12,104-h),(x,94-h),(x+12,104-h),(x+12,104)],1)
        d.line([(x-12,104-h),(x,94-h),(x+12,104-h)],2)
        for wx in (x-5,x+1):
            d.rectangle((wx,99-h//2,wx+2,102-h//2),2)
    for x in range(160):
        y=58+int(16*(1-abs(80-x)/80)**.5)
        d.point((x,y),1)
        if x%10==5:d.rectangle((x-1,y+1,x+1,y+3),3 if x%20==5 else 2)
    # Parents are part of the scenery so every moving actor still fits on a line.
    for hero,x in [(2,8),(3,128)]:
        im0,grid=sprite(hero,0)
        if hero==3:im0=im0.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        im.paste(im0,(x,80))
        for j in range(9):
            p=grid[j]
            if p==3:
                # The shine on Dad's head uses the lightest jacket highlight.
                p=0
                for v in range(8):
                    for u in range(8):
                        if im.getpixel((x+u+j%3*8,80+v))==3:im.putpixel((x+u+j%3*8,80+v),2)
            attrs.putpixel((x//8+j%3,10+j//3),len(bg)+p)
        bg.extend(sky+' '+p.partition(' ')[2] for p in swatches(hero)[:3])
    a.rectangle((0,13,19,13),1)
    d.line((0,104,159,104),3)
    d.line((0,105,159,105),2)
    d.rectangle((0,106,159,108),1)
    for x in range(0,160,16):
        d.line((x,105,x,108),0)
        d.point((x+2,107),2)
    for x in range(0,160,8):
        d.polygon([(x,139),(x+3,136),(x+7,139),(x+7,143),(x,143)],1)
        d.point((x+3,139),2)
    d.line((22,115,137,115),1);d.line((22,132,137,132),1)
    for x in (20,139):
        d.rectangle((x-1,114,x+1,116),2)
        d.rectangle((x-1,131,x+1,133),2)
    cells=[]
    tiles=[tile(pixels(row)) for row in font]
    for y in range(18):
        for x in range(20):
            t=tile(im,x*8,y*8)
            if t not in tiles:tiles.append(t)
            cells.append(tiles.index(t))
    assert len(tiles)<=256,len(tiles)
    # Four gorilla tiles plus three per kid exactly fill ten sprite slots.
    colors=swatches(0)
    colors[3]=swatches(1)[1]
    colors[6]=swatches(1)[2]
    shapes=[];looks=[]
    for group,poses in [(0,[0,17,19]),(1,[0,17,19]),(2,[0,1,5])]:
        for pose in poses:
            actor,indices=gorilla(pose) if group==2 else sprite(group,pose)
            if group==1:indices=[{1:3,2:6}.get(i,i) for i in indices]
            for j,p in enumerate(indices):
                w=actor.width//8
                shapes.append(tile(actor,j%w*8,j//w*8))
                looks.append(p)
    shapes.append(tile(pattern(['...33...','...33...','..2332..','33233233','33233233','..2332..','...33...','...33...'])))
    title='#pragma bank 255\n#include <gb/gb.h>\n#include <gb/cgb.h>\n'
    title+=array('colors',palette(' '.join(bg+colors)),'palette_color_t')
    title+=array('tiles',b''.join(tiles))+array('cells',cells)+array('attrs',attrs.tobytes())+array('actors',b''.join(shapes))+array('looks',looks)
    title+="""
void yard_title_load(void) BANKED {
    set_bkg_palette(0,8,colors);
    set_sprite_palette(0,8,colors+32);
    set_bkg_data(0,sizeof(tiles)/16,tiles);
    set_bkg_tiles(0,0,20,18,cells);
    VBK_REG=1;set_bkg_tiles(0,0,20,18,attrs);VBK_REG=0;
    set_sprite_data(0,sizeof(actors)/16,actors);
}
static uint8_t draw(uint8_t slot,uint8_t x,uint8_t y,uint8_t w,uint8_t first,uint8_t turn){
    for(uint8_t v=0;v<w;++v){
        for(uint8_t u=0;u<w;++u){
            set_sprite_tile(slot,first);
            set_sprite_prop(slot,looks[first++]|turn);
            move_sprite(slot++,x+8+(turn?w-1-u:u)*8,y+16+v*8);
        }
    }
    return slot;
}
void yard_title_animate(uint8_t t) BANKED {
    uint8_t k=t&127, m=(t+64)&127;
    draw(0,36,80-(k<24?3:0),3,k<24?9:(k>96?18:0),0);
    draw(9,100,80-(m<24?3:0),3,m<24?36:(m>96?45:27),S_FLIPX);
    draw(18,64,72,4,t<45?70:(t>193?86:54),0);
    static const uint8_t x[]={18,51,97,142,123,62};
    static const uint8_t y[]={6,29,5,50,29,53};
    for(uint8_t i=0;i<6;i++){
        set_sprite_tile(34+i,102);set_sprite_prop(34+i,7);
        move_sprite(34+i,x[i]+8,(uint8_t)(t+41*i)<16?y[i]+16:0);
    }
}
"""
    (core/'yard_title.c').write_text(title)
    print('Title background tiles',len(tiles),'sprite tiles',len(shapes))

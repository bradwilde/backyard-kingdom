"""Native 24px family animation and an eight-pose orchard gorilla."""
from PIL import Image, ImageDraw

ink="18132b"
skin="ffd29e"
shirt=["ff528c","4197ff","bb80fc","43bf75"]
light=["ffb9d8","91efff","f5d3ff","b2f897"]

def swatches(hero):
    return [
        f"10162f {ink} {skin} "+["784039","784039","4a3d60","b14e29"][hero],
        f"10162f {ink} {shirt[hero]} {light[hero]}",
        f"10162f {ink} {skin} {shirt[hero]}",
        f"10162f {ink} {skin} fffbed",
        f"10162f {ink} 85412a e58747",
        f"10162f {ink} c47742 ffd793",
        f"10162f {ink} ff5340 fffbd2",
        f"10162f {ink} ffb130 fffff0",
    ]

def sprite(hero,pose):
    if pose>=6:return action_sprite(hero,pose)
    im=Image.new("L",(24,24))
    d=ImageDraw.Draw(im)
    # Palette indices follow the screen columns, then the rows.
    grid=[0,0,0, 0,0,0, 2,1,2]
    bob=int(pose==1)
    def stamp(x,y,lines):
        for v,line in enumerate(lines):
            for u,c in enumerate(line):
                if c!='.':d.point((x+u,y+v),int(c))
    def ball(box,shade):
        d.ellipse(box,fill=shade,outline=1)
    def shape(points,shade):
        d.polygon(points,fill=shade,outline=1)
    # Shoes and legs behind the jacket. The climber faces the ladder.
    if pose in (0,5):
        stamp(7,19,[".11111111.",".13111131.",".131..131.","13331.1331","11111.1111"])
    elif pose==1:
        stamp(4,19,["....11111111....","11111311113311..","133331....11131.",".1111......13331","...........11111"])
    elif pose==2:
        stamp(6,19,["..11111111..","..11331331..","...111331...","....13331...","....11111..."])
    elif pose==3:
        stamp(5,18,[".....11111111..","...11131113331.","1113311...1111.","13311..........","1111..........."])
    else:
        stamp(6,18,["..111111111.",".1331111131.",".1111...131.","........131.",".......1331.",".......1111."])
    # Sleeves occupy the outer columns. Jacket highlights and zipper in the middle.
    ball((6,14+bob,17,21),2)
    d.rectangle((8,16+bob,15,19),2)
    d.line((8,20,15,20),1)
    d.line((10,16+bob,13,16+bob),3)
    if pose!=4:d.line((13,17,13,19),3)
    if pose==1:
        stamp(3,16,[".1111","12231","12211",".11.."])
        stamp(16,16,["13111","13221",".111."])
    elif pose in (3,4):
        ball((3,12,7,17),2);ball((16,11,20,16),2)
        d.line((6,16,7,17),3);d.line((16,16,17,16),3)
    else:
        stamp(5,16,[".11","133","132","122",".11"])
        stamp(16,16,["31.","331","221","11."])
    offset=bob+(1 if hero==1 else 0)
    if hero==0:
        ball((0,2+offset,7,10+offset),3)
        shape([(2,6+offset),(1,11+offset),(0,13+offset),(4,12+offset),(6,8+offset)],3)
        d.line((2,5+offset,4,3+offset),2)
    if hero==2:
        ball((3,1+offset,18,16+offset),3)
        shape([(4,7),(2,16),(0,18),(6,18),(10,14),(9,6)],3)
        d.line((5,9,4,14),1)
    if hero==3:
        # An uninterrupted light scalp and a ginger beard below the cheek line.
        grid[0:3]=[3,3,3]
        ball((5,offset,19,15+offset),2)
        d.line((9,2+offset,11,2+offset),3)
        d.point((8,3+offset),3)
    else:
        ball((5,1+offset,19,14+offset),3)
        d.ellipse((8,5+offset,19,14+offset),fill=2,outline=1)
        if hero==1:
            stamp(4,offset,["...1...11...1...","..131113311131..","111333333333311.",".133331333333331","..1331333331111.","..13133131122...","...1311131222..."])
        else:
            stamp(5,offset,["....1111111....","..11333333311..",".1333111133331.","133313333133331","133133331213331","131333112221331","113311222222111",".13122222222..."])
            if hero==0:
                grid[0]=2
                stamp(3,1+offset,[".111.","13331","1331.",".131.",".11.."])
        if hero==2:
            d.line((6,5+offset,5,13+offset),1)
            d.line((7,4+offset,10,2+offset),1)
    if pose==4:
        ball((5,1+offset,18,14+offset),2 if hero==3 else 3)
        if hero==3:d.line((9,3,12,3),3)
        else:d.line((8,4,11,3),1)
        d.line((9,15,14,15),1)
    else:
        ball((5,9+offset,9,12+offset),2)
        d.point((7,10+offset),3)
        eyes=9+offset
        if hero==3:
            stamp(8,7+offset,["...111..111.","..322223222.",".3222222222.",".3222222222.",".3322222223.",".3333111333.","..333222331.","...1333331..","....11111..."])
        else:
            d.line((13,12+offset,15,12+offset),1)
            d.point((16,11+offset),1)
            d.line((9,11+offset,10,11+offset),3)
        for ex in (12,17):
            d.line((ex,eyes,ex,eyes+1),1)
            if pose==5:d.line((ex-1,eyes,ex+1,eyes),1)
            if hero in (0,2):d.point((ex-1,eyes),1)
        if pose==5:
            d.line((12,eyes+1,17,eyes+1),2)
        if hero==3:
            d.line((10,13+offset,17,13+offset),3)
            d.line((11,14+offset,16,14+offset),3)
            d.line((13,12+offset,15,12+offset),1)
        if hero==1:
            d.point((5,3+offset),1)
        d.line((11,18,11,19),3)
        d.point((10,19),1)
    return im,grid

def gorilla(pose):
    # Deep chocolate coat, honey-coloured face and a pale heart-shaped muzzle.
    im=Image.new("L",(32,32))
    d=ImageDraw.Draw(im)
    def oval(box,shade):
        d.ellipse(box,fill=shade,outline=1)
    def mark(x,y,rows):
        for v,line in enumerate(rows):
            for u,n in enumerate(line):
                if n!='.':d.point((x+u,y+v),int(n))
    grid=[4,4,4,4, 4,5,5,4, 4,5,5,4, 5,4,4,5]
    oval((3,10,28,30),2)
    oval((5,20,14,31),2);oval((17,20,26,31),2)
    oval((8,12,23,27),3)
    # Forearms sit behind the ears in the raised poses.
    if pose in (0,1,6):
        oval((0,12,9,27),2);oval((22,12,31,27),2)
        d.line([(2,19),(3,16),(5,15)],3)
        d.line([(25,15),(28,17),(29,20)],3)
        oval((0,24,9,31),2);oval((22,24,31,31),2)
        for x in (2,5,25,28):d.line((x,27,x,30),1)
    else:
        for x in (0,22):
            raised=pose in (4,7) or (pose==2 and x)
            oval((x,8 if raised else 12,x+9,23 if raised else 26),2)
            if not raised:
                d.line((x+1,18,x+3,15),3)
            # Two feet remain planted except for the stomping foot.
            if pose!=4 or x==0:
                foot=5 if x==0 else 18
                oval((foot,27,foot+8,31),2)
                for toe in (2,5):d.point((foot+toe,29),1)
    oval((5,3,24,20),2)
    oval((3,10,8,15),3);oval((22,10,27,15),3)
    mark(8,0,["....111..11.....","...1333112311...","..133333233231..",".13322222222231.","1322222222222231","1222222222222221","1221112222111221","1113331111333111"])
    mark(7,8,["..13333311333331..",".1333333333333331.",".1321133333112331.",".1331133333113331.",".1333332222333331.","..13321122112331..","..12333333333321..","..13333333333331..","..13311111111331..","..13331111113331..","...133333333331...","....1122222211....","......111111......"])
    d.line((12,22,14,23),2);d.line((17,23,19,22),2)
    if pose==1:
        oval((25,10,31,21),2)
        oval((23,6,31,14),3)
        for x in (24,27,30):
            d.line((x,5,x,10),1,2)
            d.line((x,5,x,9),3)
        oval((22,24,29,30),2)
        d.line((24,27,27,27),1)
    elif pose==2:
        # Ball leaves an open palm. The far wrist follows through.
        d.polygon([(24,18),(24,11),(26,5),(30,6),(31,16),(28,20)],fill=2,outline=1)
        mark(23,0,['..11..11.','..1311311','.11313331','.13133311','..133331.','113333331','133333331','.1333331.','..12221..','..1111...'])
        oval((1,22,10,30),2)
        for x in (3,6):d.line((x,25,x,28),1)
        mark(9,8,['.113333333331.','..31133333113.','..31133333113.','..33333333333.'])
        mark(12,15,['..1111..','.122221.','..1111..'])
    elif pose==3:
        # Punch the chest. The knuckles cover the lower edge of the muzzle.
        for x in (5,16):
            oval((x,17,x+10,26),2)
            d.line((x+2,20,x+7,20),3)
            for n in (3,6):d.line((x+n,22,x+n,24),1)
        mark(9,8,['.111333333111.','...111331113..','..3113333113..','...33333333...'])
        mark(12,15,['.111111.','.133331.'])
        mark(14,26,['.11.','1331','....'])
    elif pose==4:
        # One fist in the air and one oversized foreshortened sole.
        oval((0,4,8,14),2)
        mark(1,6,['.33333.','33.....','..1..1.','..1..1.'])
        oval((22,18,31,26),2)
        oval((14,20,27,30),2)
        oval((16,24,23,28),3)
        for x in (16,19,22):d.line((x,22,x+1,22),1)
        mark(10,9,['123333333321','311133331113','333333333333'])
        mark(12,15,['..1111..','.111111.','..1111..'])
    elif pose==5:
        # Closed laughing eyes and a broad belly laugh.
        mark(9,9,['..11......11..','.1331....1331.','33333333333333'])
        mark(10,15,['111111111111','113333333311','.1111111111.','.1112222111.','..12222221..','...111111...'])
        for x in (3,18):
            oval((x,21,x+10,27),2)
            d.line((x+2,23,x+7,23),3)
            d.line((x+3,25,x+7,25),1)
    elif pose==6:
        mark(9,8,['..111....111..','.11111..11111.','.13111..13111.','.11111..11111.','..111....111..'])
        mark(13,15,['.1111.','111111','111111','.1111.'])
        mark(26,0,['.111.','13331','13331','13331','.131.','.111.','.....','.131.','.111.'])
    elif pose==7:
        # Upright palms, closed eyes and a grin at the finish.
        for x in (0,24):
            oval((x,6,x+7,14),3)
            for dx in (0,3,6):
                y=1 if dx==3 else 3
                d.line((x+dx,y,x+dx,8),1,2)
                d.line((x+dx,y+1,x+dx,8),3)
        mark(9,9,['..11......11..','.1331....1331.','33333333333333'])
        mark(10,15,['133333333331','.1111111111.','..13333331..','...111111...'])
    return im,grid

def action_sprite(hero,pose):
    """Stride, ascent recovery, braking, balance, cheering and idle gestures."""
    im=Image.new("L",(24,24))
    d=ImageDraw.Draw(im)
    run=pose-6 if 6<=pose<=11 else None
    climb=pose==18
    head,grid=sprite(hero,4 if climb else (5 if pose==14 else 0))
    bob=(0,1,0,0,1,0)[run] if run is not None else {13:2,14:3,15:1,18:1}.get(pose,0)
    lean=(1,1,2,1,1,2)[run] if run is not None else {12:-1,13:1,14:1,15:-2,16:3,17:0,18:0,19:-1}.get(pose,0)
    # Hands use skin tones in either the top or bottom band.
    def line(a,b,color=1,width=1):
        d.line((a,b),fill=color,width=width)
    def hand(x,y):
        d.ellipse((x-2,y-2,x+2,y+2),fill=2,outline=1)
    def arm(shoulder,elbow,fist):
        points=(shoulder,elbow,fist)
        for color,width in ((1,5),(3,3)):
            d.line(points,fill=color,width=width,joint='curve')
        hand(*fist)
    def foot(hip,knee,toe,front=True):
        d.line((hip,knee,toe),fill=1,width=4,joint="curve")
        hx,hy=knee; x,y=toe
        d.rounded_rectangle((x-2,y-1,x+2,y+1),radius=1,fill=1)
        if front:line((hx,hy),(x-1,y),3)
        line((x-1,y),(x+1,y),3)
        line((x-1,y+1),(x+2,y+1))
    def legs(a,b):
        foot((12,19),*a,False)
        foot((12,19),*b)
    def arms(a,b):
        arm((9,17+bob),*a);arm((15,17+bob),*b)
    if run is not None:
        # Heel strike, loading, toe off. The second three frames exchange
        # the near leg, the arm swing and the illuminated shoe.
        pace=(0,1,-1,-1)[hero]
        phase=run%3
        behind=[((9,21),(6-pace,21)),((9,20),(6-pace,18)),((11,21),(9,22))][phase]
        ahead=[((15,20),(18+pace,22)),((15,21),(14,22)),((16,19),(15+pace,21))][phase]
        legs(behind,ahead) if run<3 else legs(ahead,behind)
        back=[((5,18),(3,16)),((5,19),(5,18)),((6,19),(7,20))][phase]
        front=[((18,18),(21,15)),((18,19),(20,17)),((17,19),(18,18))][phase]
        if run<3:arms(back,front)
        else:arms(((6,18),(6+phase,20)),((19,18),(20-phase,20)))
    elif pose==12:
        legs(((10,20),(8,21)),((15,20),(16,22)))
        arms(((6,15),(3,11)),((19,15),(21,11)))
    elif pose in (13,14):
        legs(((7,20),(7,22)),((17,20),(17,22)))
        if pose==13:arms(((5,19),(3,17)),((17,18),(19,18)))
        else:arms(((6,20),(4,21)),((18,20),(20,21)))
    elif pose==15:
        legs(((12,20),(15,22)),((16,20),(20,21)))
        arms(((5,17),(3,14)),((18,18),(20,16)))
    elif pose==16:
        legs(((8,20),(5,17)),((14,20),(15,22)))
        arms(((6,15),(4,11)),((19,18),(21,17)))
    elif pose==17:
        # Kaia kicks back, Max punches the air, Mom waves, Dad flexes.
        if hero==0:
            legs(((8,20),(5,18)),((14,20),(14,22)))
            arms(((6,14),(3,12)),((19,12),(21,7)))
        elif hero==1:
            legs(((9,20),(8,22)),((16,19),(18,20)))
            arms(((5,19),(4,17)),((20,12),(21,4)))
        elif hero==2:
            legs(((10,20),(10,22)),((14,20),(15,22)))
            arms(((6,19),(7,18)),((20,13),(20,7)))
        else:
            legs(((9,21),(7,22)),((15,21),(17,22)))
            arms(((3,16),(4,11)),((21,16),(21,11)))
    elif climb:
        legs(((9,20),(8,22)),((16,18),(16,20)))
        arms(((5,15),(4,12)),((19,13),(20,9)))
    elif pose==19:
        legs(((10,21),(9,22)),((14,21),(16,22)))
        if hero==0:arms(((5,17),(5,14)),((18,18),(19,16)))
        if hero==1:arms(((5,17),(4,15)),((18,18),(19,16)))
        if hero==2:arms(((4,18),(8,19)),((20,18),(17,19)))
        if hero==3:arms(((5,18),(8,19)),((19,18),(17,14)))
    # Centre jacket. Bottom band palette 1 gives a light zipper and trim.
    d.rounded_rectangle((7,14+bob,16,20+min(bob,1)),radius=2,fill=2,outline=1)
    if not climb:
        line((12,17+min(bob,1)),(12,19+min(bob,1)),3)
        d.point((10,19+min(bob,1)),1)
    else:
        d.line([(8,17),(11,19),(14,17)],3)
    # Preserve the face and silhouette from the original family portraits.
    # The outer rear hair can swing without moving the eyes.
    top=head.crop((0,0,24,16))
    if run is not None and hero==0:
        tail=(1,2,0,-1,0,1)[run]
        fly=ImageDraw.Draw(top)
        fly.polygon([(0,6),(4,6),(0,15)],fill=0)
        fly.line([(4,6),(2,7),(0,9+tail)],1,4)
        fly.line([(4,6),(2,7),(0,9+tail)],3,2)
    if hero==2:
        draw=ImageDraw.Draw(top)
        draw.line([(5,9),(3,13),(0,13 if run is not None else 15)],1,5)
        draw.line([(5,9),(3,13),(0,13 if run is not None else 15)],3,3)
    if pose==17:
        face=ImageDraw.Draw(top)
        eyes=9+int(hero==1)
        for ex in (12,17):
            face.line((ex-1,eyes+1,ex+1,eyes+1),2)
            face.line((ex-1,eyes,ex,eyes-1,ex+1,eyes),1)
        face.line((12,eyes+3,16,eyes+3),1)
        face.line((13,eyes+4,15,eyes+4),1)
    if pose in (15,16):
        face=ImageDraw.Draw(top)
        face.rectangle((13,12,15,13),1)
        face.point((16,11),2)
    if climb:
        # Do not bake the original upward-reaching hands into this pose.
        ImageDraw.Draw(top).rectangle((0,11,4,15),0)
        ImageDraw.Draw(top).rectangle((19,10,23,15),0)
    if bob>0:
        # Keep jaw, beard and neck within their skin-palette tiles. The hatless
        # silhouette compresses most at the crown on hard landings.
        crop_y=3+int(hero==1)
        reduced=Image.new("L",(24,16-bob))
        reduced.paste(top.crop((0,0,24,crop_y)),(0,0))
        reduced.paste(top.crop((0,crop_y+bob,24,16)),(0,crop_y))
        top=reduced
    if hero==3:
        grid[0:3]=[3,3,3]
    im.paste(top,(lean,bob),top.point(lambda n:255 if n else 0))
    if pose==17 and hero==0:
        line((19,14),(21,7),1,4)
        line((19,14),(21,7),2,2)
        hand(21,7)
    if pose==17 and hero==3:
        for x in (3,21):hand(x,10)
    if pose in (15,16):
        line((12+lean,12+int(hero==1)),(15+lean,12+int(hero==1)),1)
    if pose in (13,14):
        for x in (6,15):
            line((x,22),(x+3,22),3)
            line((x,23),(x+3,23))
    if pose==19 and hero==1:
        # Max taps his toes.
        line((16,21),(19,21),1,3)
        line((16,21),(18,21),3)
    if climb:
        d.rectangle((5,14,6,15),1)
        d.line((6,21,10,21),1)
        d.line((7,22,9,22),3)

    if pose==17 and hero==2:
        hand(20,7)
        line((19,6),(19,3),1,2);line((22,6),(22,3),1,2)
        line((19,6),(19,4),2);line((22,6),(22,4),2)
    if pose==19:
        if hero==0:hand(5,14)
        elif hero==1:hand(4,15)
        elif hero==2:hand(7,19)
        else:hand(16,15)
    return im,grid

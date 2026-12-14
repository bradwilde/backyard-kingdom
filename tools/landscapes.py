"""Eight 160×136 backdrops. Keep 7:3 for bulbs and other moving highlights."""
from PIL import ImageDraw

# Layers share a shadow tone for seamless joins at the 8px palette boundary.
# Each row defines shadow, sky, horizon, foreground, illumination, rail surface.
SCHEMES = (
    ("201638","422859 80517c f7ab77","493057 915769 d78b67",
     "223450 246561 7a9a5b","64314e bb5944 ffb962","8b3651 e58140 ffe88a"),
    ("101e32","214157 31746f 82b579","284349 427459 809869",
     "362b3c 764344 b37d53","214046 42736a d4ee77","166057 45be79 dffa8e"),
    ("211d3d","453863 915d82 e59e77","352e53 694369 9d667c",
     "242d52 3f6285 90abc3","48314d 9a5155 ffa86f","733865 d8688e ffdfa0"),
    ("121c40","1f3863 355a87 87c4cf","1e355b 2d5881 668db1",
     "16284c 235276 6babc0","1f355c 34628e 7dd7df","2b5095 4ebed9 ecffff"),
    ("192041","383a6d 7368a0 e8abb4","35355b 734976 d27d94",
     "1b3d4e 2a6c68 74ac82","3b2b5a 8b4e7d f9bc85","9b405d ea6f52 ffe572"),
    ("171e36","343256 694c6d de806a","29304c 505173 867598",
     "202a44 354e6c 637c92","3b2b41 905053 f79e54","a54738 f49323 fff28e"),
    ("111634","302b5a 544e80 8588be","242342 48416c 776596",
     "19213c 2b4065 546788","2a2a55 524e8e adb2ed","3e448b 7497cb a6fbff"),
    ("16113b","302153 634680 b96c9b","34214e 70436b bf7892",
     "282352 414280 7975af","492459 9c3b7c ffb779","7d255b e5497f ffe071"),
)


def backdrop(index, im, attr, pal, stamp, region):
    shadow,sky,horizon,front,lights,surface=SCHEMES[index]
    for p,tones in ((0,sky),(1,horizon),(6,front),(7,lights)):
        pal[p]=shadow+' '+tones
    pal[2]='181332 '+surface
    pal[3]='201835 8b3936 ffa739 fff896'
    d=ImageDraw.Draw(im)

    def box(x,y,w,h,p):
        region(x,y,w,h,p)
        d.rectangle((8*x,8*y,8*(x+w)-1,8*(y+h)-1),0)

    def stars():
        for n in range(20):
            x=(n*23+11)%157
            y=(n*17+7)%29
            if n%6==0:stamp(x,y,['.1.','232','.1.'])
            else:d.point((x,y),2)

    def moon(x):
        a=x*8
        d.ellipse((a-13,3,a+13,29),1)
        d.ellipse((a-10,6,a+10,26),2)
        d.ellipse((a-9,7,a+8,24),3)
        d.ellipse((a-5,5,a+12,21),1)
        d.ellipse((a-4,5,a+12,20),0)
        d.line((a-14,23,a-5,23),2)
        d.line((a-11,25,a+1,25),1)

    def cloud(x,y,p=0):
        box(x,y,4,1,p)
        stamp(x*8,y*8,[
            '..........11111.................',
            '.........1221111................',
            '........121111111....1111.......',
            '....1111111111111111211111......',
            '..121111111111111111111111111...',
            '.11111111111111111111111111111..',
            '11111111111111111111111111111111',
            '.....111111111....11111.........'])

    def garland(x,y):
        region(x,y,8,2,7)
        a,b=x*8,y*8
        for n in range(64):
            h=b+((n*(63-n))>>7)
            d.point((a+n,h),1)
            if n%8==3:stamp(a+n-1,h+1,['.1.','232','.2.'])

    def houses(y,p):
        for n in range(10):
            k=8*(n%2)
            a,b=16*n,y*8
            box(2*n,y,2,3,p)
            d.polygon([(a,b+7+k),(a+7,b+k),(a+15,b+7+k)],1)
            d.line((a,b+7+k,a+7,b+k),2)
            d.rectangle((a,b+8+k,a+15,b+23),1)
            d.line((a,b+8+k,a+15,b+8+k),0)
            for dx in (3,10):
                stamp(a+dx,b+k+10,['222','212','111','212','212'])

    def fence(y):
        region(0,y,20,2,6)
        for x in range(0,160,8):
            stamp(x,y*8,['...21...','..2211..','..2111..','..2111..',
                         '22222222','11111111','..2111..','..2111..']+
                        ['..2111..']*4+['22222222','11111111','..2111..','..2111..'])

    def tree(x,y):
        box(x,y,4,3,6)
        u,v=x*8,y*8
        d.rectangle((u+14,v+11,u+17,v+23),1)
        for dx,dy,r in ((16,8,8),(9,9,6),(23,10,6),(5,12,4),(14,12,5),(21,13,4)):
            d.ellipse((u+dx-r,v+dy-r,u+dx+r,v+dy+r),1)
            d.arc((u+dx-r,v+dy-r,u+dx+r,v+dy+r),186,298,2,2)
        for dx,dy in ((6,9),(12,5),(17,9),(24,8),(11,12)):
            stamp(u+dx,v+dy,['.32','22.'])
        d.line((u+15,v+16,u+15,v+23),2)
        d.line((u+11,v+17,u+16,v+22),1,2)
        d.line((u+21,v+17,u+17,v+21),1,2)

    def shrubbery():
        region(0,15,20,1,6)
        for x in range(20):
            stamp(8*x,120,['...11...','..1211..','.121221.','12211221',
                           '11222212','22112111','11111111','11011011'])

    def lantern(x,y):
        box(x,y,1,2,7)
        stamp(x*8,y*8,['00011000']*3+[
            '00122100','01222210','12233221','12332321','12332321',
            '12332321','12332321','12233221','01222210',
            '00111100','00021000','00010000','00000000'])

    def orchard():
        stars()
        moon(4)
        garland(8,0)
        cloud(6,3)
        houses(5,1)
        for x in (1,6,12,18):lantern(x,5)
        for x in (0,4,8,12,16):tree(x,9)
        garland(2,9)
        garland(10,9)
        region(0,9,20,3,1)
        # Canvas awnings, shuttered stalls and the last lanterns of the fair.
        region(0,13,20,3,7)
        for x in range(20):
            stamp(x*8,104,['11112222']*4+['11112222','01100220','00000000','00000000'])
        for x in (1,5,9,13,17):
            a=x*8
            d.rounded_rectangle((a,112,a+15,127),4,1,2)
            d.rectangle((a+3,115,a+12,124),2)
            d.line((a+7,115,a+7,124),1)
            d.line((a+2,118,a+13,118),1)
            lantern(x+2,14)

    def canopy():
        stars()
        moon(14)
        # Blue leaves arch over the treehouse.
        for x in range(20):
            region(x,0,1,1,1)
            stamp(x*8,0,['11111111','11122111','12121121','21112211',
                         '11221112','01111110','00110100','00010000'])
        for x in (4,8,18):
            for j in range(4):
                stamp(x*8+(j%2),7+j*4,['.11.22','..1121','..21..','221...','11....'])
        for x in (0,4,13,17):tree(x,5)
        region(0,5,20,3,1)
        # Two forked trunks and their rope walkway.
        for a in (24,120):
            region(a//8-3,9,7,7,6)
            d.rectangle((a-6,72,a+7,127),1)
            d.line((a-3,74,a-3,127),2)
            d.line((a+3,79,a+3,110),0)
            for s in (-1,1):
                d.line((a,91,a+s*21,73),1,6)
                d.line((a+5*s,123,a+17*s,127),1,4)
                d.line((a,91,a+s*21,73),2)
        region(5,9,9,3,6)
        for x in range(72):
            y=74+2*min(x//8,(71-x)//8)
            d.line((x+40,y,x+40,y+1),2)
            d.line((x+40,y+10,x+40,y+11),1)
            if x%8==4:d.line((x+40,y,x+40,y+10),1)
        # A peaked loft and a tiny lit window.
        region(8,5,5,3,6)
        d.polygon([(56,53),(82,40),(108,53)],1)
        d.line((56,53,82,40),2,2)
        d.rectangle((61,53,102,63),1)
        for y in (55,59):d.line((61,y,102,y),2)
        box(9,6,2,2,7)
        d.rectangle((73,50,86,63),1,2)
        d.rectangle((75,52,84,61),3)
        d.line((79,52,79,61),1)
        d.line((75,56,84,56),1)
        for x in (0,6,10,18):lantern(x,13)
        region(0,15,20,1,1)
        shrubbery()
        region(0,15,20,1,1)

    def garage():
        stars()
        d.ellipse((34,9,62,37),2)
        d.ellipse((37,12,59,34),3)
        for x,y in ((0,2),(8,1),(14,3)):cloud(x,y)
        houses(5,0)
        # Broad gable, boards and a circular attic vent.
        region(4,5,12,3,1)
        d.polygon([(31,63),(79,40),(128,63)],1)
        d.line([(31,63),(79,40),(128,63)],2,3)
        d.ellipse((73,48,85,60),0,2)
        for y in (52,54,56):d.line((76,y,82,y),1)
        region(4,9,12,3,1)
        d.rectangle((32,72,127,95),1)
        for x in range(40,120,16):
            d.rectangle((x,74,x+14,80),2,0)
            d.rectangle((x+2,76,x+11,78),1)
            for y in (82,89):d.rectangle((x,y,x+14,y+5),2,1)
        for x in (0,16):tree(x,9)
        for x in (4,15):lantern(x,9)
        fence(14)
        box(6,13,8,3,6)
        d.polygon([(49,114),(58,112),(67,104),(89,104),(98,112),
                   (110,115),(110,123),(49,123)],2)
        d.polygon([(63,112),(69,106),(77,106),(77,112)],0)
        d.polygon([(80,112),(80,106),(88,106),(95,112)],0)
        d.line((78,114,78,121),1)
        d.line((50,119,109,119),1)
        for x in (61,98):
            d.ellipse((x-5,117,x+5,127),0,1)
            d.ellipse((x-2,120,x+2,124),2)
        region(13,14,1,1,7)
        stamp(106,115,['3333','2333','2222'])

    def winter():
        stars()
        moon(16)
        region(4,0,10,3,7)
        for x in range(32,112):
            v=(0,3,8,12,13,11,7,6,3,1)[x//8-4]
            d.line((x,0,x,v),1)
            if x%5:d.line((x,max(0,v-(x*7%8)),x,v),2)
            if x%7==1:d.point((x,v),3)
        region(0,5,20,3,1)
        for x in range(0,160,40):
            d.polygon([(x,63),(x+20,41),(x+40,63)],1)
            d.polygon([(x,63),(x+20,41),(x+16,54),(x+16,63)],2)
            stamp(x+14,41,['......3......','.....333.....','....33332....',
                           '...3333322...','..333332222..','.33.33322122.','3...332211112'])
        houses(9,1)
        for y,xs in ((9,(1,8,16)),(13,(0,3,7,10,14,17))):
            for x in xs:
                a,b=x*8+11,y*8
                region(x,y,3,3,6)
                rows = [
                    '...........3...........', '..........332..........',
                    '.........33221.........', '........3322121........',
                    '.......332112122.......', '.........21121.........',
                    '........2332212........', '.......332222211.......',
                    '......33221111222......', '.....3311112111112.....',
                    '.......211111111.......', '......23223222221......',
                    '.....3322321112221.....', '....332211111111121....',
                    '...22111111111111112...', '......11112212221......',
                    '.....3322332222221.....', '....332221112111221....',
                    '...33211111111111121...', '..2211111111111111121..',
                    '.21111..11111...111112.', '.......11111111........',
                    '..........111..........', '..........111..........']
                stamp(a-11,b,rows)
        for x in range(0,160,8):
            stamp(x,125,['.22.222.','22222222','11111111'])
        for n in range(18):
            d.point(((n*31)%157,43+((n*13)%80)),3)
        for x in (2,6,10,16,19):
            stamp(x*8,108,['.2.','232','.2.'])

    def playground():
        stars()
        for x in (0,7,14):cloud(x,2)
        for x in (4,11):
            a=x*8
            box(x,0,3,4,7)
            d.ellipse((a+1,1,a+21,19),2)
            d.polygon([(a+2,13),(a+8,22),(a+14,22),(a+20,13)],2)
            d.ellipse((a+4,1,a+18,19),1)
            d.ellipse((a+8,1,a+14,20),2)
            d.arc((a+3,2,a+14,14),175,245,3)
            stamp(a+8,20,['1222221','1111111','0100010','0100010','1222221','.12221.','.11111.'])
        for x in (0,5,10,15):tree(x,5)
        garland(1,5)
        garland(11,5)
        region(0,5,20,3,1)
        # Two swings and a slide in the distance, behind the climbable rails.
        region(0,9,20,3,1)
        d.line((14,73,77,73),2,2)
        for x in (15,76):
            d.line((x,73,x-8,95),2,2)
            d.line((x,73,x+8,95),1,2)
        for x in (25,51):
            for u in (x,x+13):d.line((u,74,u+2,89),1)
            d.line((x+1,89,x+15,89),3,2)
        d.polygon([(94,79),(107,71),(121,79)],2)
        d.rectangle((98,79,115,83),1)
        for x in (99,114):d.line((x,82,x,95),2,2)
        d.line([(114,81),(120,81),(136,93),(144,93)],2,3)
        fence(13)
        for x in (1,15):tree(x,13)
        garland(6,13)
        shrubbery()

    def city(y,p):
        region(0,y,20,3,p)
        for n in range(10):
            a,b=16*n,8*y+(n%2)*8
            d.rectangle((a,b+2,a+14,y*8+23),1)
            d.line((a,b+2,a+14,b+2),2)
            for u in (2,7,11):
                for v in range(b+5,y*8+21,6):
                    d.rectangle((a+u,v,a+u+1,v+2),2 if u!=7 else 0)

    def fort():
        stars()
        for x in (0,9,15):cloud(x,2)
        city(5,1)
        city(9,6)
        # Lattice tower, suspended hook and aircraft warning lamps.
        region(4,0,14,4,7)
        region(13,4,3,4,7)
        region(13,8,2,4,7)
        region(6,4,1,4,7)
        for y in range(16,96,8):
            stamp(104,y,['121..........121','1212........2121','121.2......2.121','121..2....2..121',
                         '121...2..2...121','121....22....121','121...2..2...121','1212222222222121'])
        d.line([(34,15),(111,2),(141,15)],2)
        d.line((111,2,111,15),2,2)
        d.rectangle((32,15,142,21),1,2)
        for x in range(34,140,12):
            d.line([(x,20),(x+5,16),(x+11,20)],2)
        d.rectangle((97,22,112,30),2)
        d.rectangle((99,23,109,27),0)
        d.line((53,22,53,51),2)
        d.arc((46,46,54,55),0,195,2,2)
        for x,y in ((32,12),(111,0),(141,12)):stamp(x-1,y,['.3.','232','.2.'])
        region(0,13,20,3,6)
        for x in range(0,160,16):
            d.rectangle((x,105,x+15,126),1,2)
            d.line((x,105,x+15,126),2)
            d.line((x+15,105,x,126),2)
        for x in (2,9,15):
            box(x,14,3,1,7)
            region(x+1,13,1,1,7)
            stamp(x*8+10,107,[".22.","2332","2222"])
            for n in range(3):
                stamp(x*8+8*n,112,['11111111','11222211','12222111','22221111',
                                  '22211112','22111122','21111222','11111111'])

    def storm():
        stars()
        for x,y in ((0,0),(4,1),(8,0),(13,1),(16,0)):cloud(x,y)
        region(3,0,4,4,7)
        d.polygon([(44,0),(37,12),(46,12),(30,31),(37,16),(30,16)],2)
        d.line([(43,1),(35,14),(42,14),(31,30)],3)
        region(8,0,3,4,7)
        d.line([(83,3),(79,11),(82,11),(76,24)],2)
        d.line([(80,15),(72,17),(68,23)],3)
        for x in range(7,156,16):d.line((x,22,x-4,28),1)
        houses(5,1)
        city(9,6)
        for n in range(14):
            x=n*11+4
            y=43+n*29%40
            d.line((x,y,x-4,y+7),2)
        for x in (3,12):
            a=x*8
            box(x,5,4,3,1)
            d.polygon([(a+2,46),(a+16,40),(a+30,46)],2)
            d.rectangle((a+5,47,a+26,58),1)
            for y in (49,56):d.line((a+5,y,a+26,y),2)
            for u in (7,22):d.line((a+u,56,a+u,63),2,2)
        for x in (16,72,133):
            d.line((x,72,x,84),2)
            for v in (74,77):d.line((x-5,v,x+6,v-1),2)
        houses(13,6)
        for x in (2,7,11,16):
            a=x*8
            region(x,13,1,3,7)
            d.rectangle((a+1,107,a+5,127),1)
            d.rectangle((a,105,a+6,107),2)
            stamp(a+2,102,['.2.','232','.2.'])

    def parade():
        stars()
        def burst(x,p):
            box(x-2,0,4,4,p)
            a=x*8
            for sx in (-1,1):
                for sy in (-1,1):
                    for dx,dy in ((14,3),(11,10),(5,14)):
                        u,v=a+dx*sx,16+dy*sy
                        d.line((a+sx*(dx>>1),16+sy*(dy>>1),u-sx,v-sy),1)
                        d.line((u-sx*(dx//4),v-sy*(dy//4),u-sx,v-sy),2)
                        d.point((u,v),3)
                    d.point((a+sx*5,16+sy*6),3)
            stamp(a-1,15,['.2.','232','.2.'])
        burst(7,7)
        burst(15,6)
        garland(0,5)
        garland(12,5)
        houses(9,1)
        region(6,5,8,7,6)
        for side in (-1,1):
            d.line((80,66,80+19*side,95),1,3)
            d.line((80,66,80+19*side,95),2)
        for r in (20,25):d.ellipse((80-r,66-r,80+r,66+r),outline=2)
        for sx in (-1,1):
            for sy in (-1,1):
                for u,v in ((10,23),(23,10)):
                    a,b=80+u*sx,66+v*sy
                    d.line((80,66,a,b),1,2)
                    stamp(a-3,b-1,['..131..','.11111.','1122211','1011101','1222221','.11211.'])
        d.ellipse((75,61,85,71),1,2)
        for x in (0,4,8,12,16):
            a=x*8
            region(x,13,4,3,7 if x%8 else 1)
            d.line((a+15,104,a+15,113),2)
            d.polygon([(a+16,104),(a+22,106),(a+16,108)],3)
            d.rectangle((a+3,120,a+28,127),1)
            d.polygon([(a+12,127),(a+16,121),(a+20,127)],0)
            for i in range(7):
                u=a+(i*31)//7
                v=a+((i+1)*31)//7
                d.polygon([(u,119),(a+15,109),(v,119)],1+(i%2))
                d.ellipse((u,118,v,121),1+(i%2))
            for u in range(3,30,6):d.point((a+u,120),3)

    (orchard,canopy,garage,winter,playground,fort,storm,parade)[index]()

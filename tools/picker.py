"""Two always-visible choices in the upper seven rows of the hero picker."""
from PIL import Image, ImageDraw
from lettering import letters, font

# Palette 4 highlights the chosen row. Palette 5 also draws the player panel.
ACTIVE = "161835 155364 66f7d0 fff19b"
QUIET = "161835 252d50 637899 e0e6ff"


def row(arcade, selected):
    image = Image.new("L", (160, 24))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((1, 0, 158, 23), 4, fill=1, outline=2)
    draw.rounded_rectangle((2, 1, 157, 22), 3, outline=2)
    if selected:
        draw.polygon([(6, 6), (12, 12), (6, 18)], 3)
    draw.line((62, 4, 62, 19), 2)

    def word(text, x, y, ink, bold=False):
        for char in text:
            for i, bits in enumerate(font[letters.index(char)]):
                for j in range(5):
                    if bits & (16 >> j):
                        draw.line((x+j, y+i, x+j+int(bold), y+i), ink)
            x += 7 if bold else 6

    word("ARCADE" if arcade else "FAMILY", 16, 4, 3, True)
    word("FASTER ROLLS" if arcade else "SLOWER ROLLS", 75, 4, 3)
    word("3 HEARTS" if arcade else "ENDLESS TRIES", 87 if arcade else 72, 13, 3)
    heart = (".22.22.", "2332332", "2333332", ".23332.", "..232..", "...2...")
    infinity = (".222...222.", "23332.23332", "32.23332.23",
                "32.23332.23", "23332.23332", ".222...222.")
    def icon(x, shape):
        for y, line in enumerate(shape):
            for col, p in enumerate(line):
                if p != ".":
                    draw.point((x+col, 14+y), int(p))

    if arcade:
        for x in (23, 33, 43):
            icon(x, heart)
    else:
        icon(26, heart)
        icon(36, infinity)
    return image


def compile_picker(core, tile, array, palette):
    # Bank 1 BG tiles 0..127 are separate from the character's sprite tiles.
    # Both choices share tiles. The arrow and palette mark the selection.
    tiles, maps, attrs = [], [], []
    for mode in range(2):
        image = Image.new("L", (160, 56))
        for i in (0, 1):
            image.paste(row(i, i == mode), (0, i * 32))
        for y in range(7):
            for x in range(20):
                data = tile(image, x*8, y*8)
                if data not in tiles:
                    tiles.append(data)
                maps.append(tiles.index(data))
                attrs.append(8 + (4 if 0 <= y-4*mode < 3 else 5))
    assert len(tiles) <= 128, len(tiles)
    print("Mode picker tiles", len(tiles))
    output = "#pragma bank 255\n#include <gb/gb.h>\n#include <gb/cgb.h>\n"
    output += array("panel", b"".join(tiles))
    output += array("cells", maps) + array("attrs", attrs)
    output += array("colors", palette(ACTIVE+" "+QUIET), "palette_color_t")
    output += """
void yard_picker(uint8_t mode, uint8_t load) BANKED {
    uint8_t start=mode?140:0;
    VBK_REG=1;
    if(load){
        set_bkg_palette(4,2,colors);
        set_bkg_data(0,sizeof(panel)/16,panel);
    }
    set_bkg_tiles(0,0,20,7,attrs+start);
    VBK_REG=0;
    set_bkg_tiles(0,0,20,7,cells+start);
}
"""
    (core/"yard_picker.c").write_text(output)

"""Create the boot logo (initlogo.rle, 320x480 RGB565 RLE). usage: mklogo.py OUT.rle [PREVIEW.png]"""
import struct, sys
from PIL import Image, ImageDraw, ImageFont
def font(s):
    for f in ('DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        try: return ImageFont.truetype(f, s)
        except OSError: pass
    return ImageFont.load_default(s)
im = Image.new('RGB', (320, 480)); d = ImageDraw.Draw(im)
d.text((160, 215), 'L-04C', font=font(56), fill=(255, 255, 255), anchor='mm')
d.rectangle((70, 256, 250, 259), fill=(0, 190, 210))
d.text((160, 285), 'Android 2.3.7 / Wi-Fi + SSH', font=font(14), fill=(170, 170, 170), anchor='mm')
px = [((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3) for r, g, b in im.getdata()]
out = bytearray(); i = 0
while i < len(px):
    j = i
    while j < len(px) and px[j] == px[i] and j - i < 65535: j += 1
    out += struct.pack('<HH', j - i, px[i]); i = j
open(sys.argv[1], 'wb').write(out)
if len(sys.argv) > 2: im.save(sys.argv[2])
print(len(out), 'bytes')

"""Theme slot simulation for pb-editorial-banner: desktop 21:9 uncropped; mobile 440 px tall,
object-fit: cover (328x440 at 360 px, 398x440 at 430 px, 701x440 at 749 px).  Draws the 12 %
safe margin inside each mobile crop.  usage: crops2.py desktop.png mobile.png out.png"""
import sys
from PIL import Image, ImageDraw


def cover(im, w, h):
    sw, sh = im.size
    s = max(w / sw, h / sh)
    cw, ch = w / s, h / s
    x0, y0 = (sw - cw) / 2, (sh - ch) / 2
    return im.resize((w, h), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))


D = Image.open(sys.argv[1]).convert('RGB')
M = Image.open(sys.argv[2]).convert('RGB')
H = 440
tiles = [('desktop 21:9 (1026x440)', cover(D, 1026, 440), False),
         ('mobile 328x440', cover(M, 328, 440), True),
         ('mobile 398x440', cover(M, 398, 440), True),
         ('mobile 701x440', cover(M, 701, 440), True)]
W = sum(t.width for _, t, _ in tiles[1:]) + 20 * 4
W = max(W, tiles[0][1].width + 40)
sheet = Image.new('RGB', (W, 2 * H + 90), (18, 18, 17))
dr = ImageDraw.Draw(sheet)
sheet.paste(tiles[0][1], (20, 25))
dr.text((20, 6), tiles[0][0], fill=(200, 190, 170))
for f in (1 / 3, 2 / 3):
    x = 20 + tiles[0][1].width * f
    dr.line([(x, 25), (x, 25 + H)], fill=(90, 90, 90))
x = 20
for name, t, safe in tiles[1:]:
    y = H + 70
    sheet.paste(t, (x, y))
    dr.text((x, y - 18), name, fill=(200, 190, 170))
    mx, my = t.width * 0.12, t.height * 0.12
    dr.rectangle([x + mx, y + my, x + t.width - mx, y + t.height - my], outline=(120, 90, 60))
    x += t.width + 20
sheet.save(sys.argv[3])
print(sys.argv[3])

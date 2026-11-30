"""Side-by-side sheet of the concept set (P1 consistency check). Usage: sheet.py out.jpg a.png b.png ..."""
import sys
from PIL import Image
out, ims = sys.argv[1], sys.argv[2:]
tw = 400
imgs = [Image.open(p).convert('RGB') for p in ims]
th = int(tw * imgs[0].height / imgs[0].width)
sheet = Image.new('RGB', (tw * len(imgs) + 8 * (len(imgs) - 1), th), (40, 40, 40))
for k, im in enumerate(imgs):
    sheet.paste(im.resize((tw, th), Image.LANCZOS), (k * (tw + 8), 0))
sheet.save(out, quality=92)
print(out, sheet.size)

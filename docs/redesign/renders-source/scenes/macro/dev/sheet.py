"""Contact sheet of test renders: sheet.py out.jpg a.png b.png ... (labels are NOT drawn into
the images themselves; the sheet is a dev aid only and never published)."""
import sys, math
from PIL import Image, ImageDraw
out, files = sys.argv[1], sys.argv[2:]
ims = [Image.open(f).convert('RGB') for f in files]
tw = 400
cols = min(3, len(ims))
rows = math.ceil(len(ims) / cols)
th = int(tw * ims[0].height / ims[0].width)
sheet = Image.new('RGB', (cols * tw, rows * (th + 16)), (40, 40, 40))
d = ImageDraw.Draw(sheet)
for k, (f, im) in enumerate(zip(files, ims)):
    x, y = (k % cols) * tw, (k // cols) * (th + 16)
    sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y + 16))
    d.text((x + 4, y + 2), f.split('/')[-1][-28:], fill=(220, 220, 220))
sheet.save(out, quality=90)
print(out)

"""Side-by-side contact sheet: sheet.py out.png a.png b.png ... (scaled to the same height)."""
import sys
from PIL import Image
ims = [Image.open(p).convert('RGB') for p in sys.argv[2:]]
h = max(i.height for i in ims)
ims = [i.resize((round(i.width * h / i.height), h)) for i in ims]
s = Image.new('RGB', (sum(i.width for i in ims) + 6 * (len(ims) - 1), h), (90, 90, 90))
x = 0
for i in ims:
    s.paste(i, (x, 0)); x += i.width + 6
s.save(sys.argv[1])

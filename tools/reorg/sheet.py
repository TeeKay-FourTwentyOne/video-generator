#!/usr/bin/env python3
"""Contact sheet of rendered frames. usage: sheet.py OUT.png COLS IMG..."""
import sys
from PIL import Image
out, cols, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
tw, th = 640, 360
rows = (len(files) + cols - 1) // cols
sheet = Image.new('RGB', (cols * tw, rows * th), (40, 40, 40))
for i, f in enumerate(files):
    sheet.paste(Image.open(f).convert('RGB').resize((tw - 4, th - 4), Image.LANCZOS), ((i % cols) * tw + 2, (i // cols) * th + 2))
sheet.save(out)

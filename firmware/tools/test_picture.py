"""Draws components/automask/web/test.png, the picture with the 16:9 and 2.39 lines. Needs Pillow.

Every line sits on whole pixels in both 4K and HD. The outer edge of a line is the edge of that picture.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, LINE = 3840, 2160, 6
SCOPE = 1608                      # height of the 2.39 box. calibration.h uses the same number
BLACK, WHITE, YELLOW, BAND, GREY = range(5)
COLORS = [(0, 0, 0), (255, 255, 255), (255, 208, 0), (38, 70, 120), (150, 150, 150)]

img = Image.new("P", (W, H), BAND)
img.putpalette([v for c in COLORS for v in c])
d = ImageDraw.Draw(img)
d.fontmode = "1"                  # no in-between colors, keeps the file small


def box(side, top, color):
    d.rectangle([side, top, W - 1 - side, H - 1 - top], outline=color, width=LINE)


def text(y, s, size, color):
    d.text((W / 2, y), s, font=ImageFont.truetype("DejaVuSans.ttf", size), fill=color, anchor="mm")


top = (H - SCOPE) // 2
d.rectangle([0, top, W - 1, H - 1 - top], fill=BLACK)
box(0, 0, WHITE)
box(LINE, top, YELLOW)      # inside the white line, so that stays whole
for y in (top // 2, H - top // 2):
    text(y, "16:9 is the white line at the edge", 72, WHITE)
text(top + 110, "2.39 is the yellow line", 72, YELLOW)
text(H - top - 110, "2.39 is the yellow line", 72, YELLOW)
text(H / 2 - 190, "Move each mask until it just touches the line,", 84, WHITE)
text(H / 2 - 80, "without covering it", 84, WHITE)
text(H / 2 + 60, "Look from where you sit to watch", 66, GREY)
text(H / 2 + 170, "The white line has to show on all four sides.", 66, GREY)
text(H / 2 + 260, "If it does not, turn off overscan and zoom.", 66, GREY)
r = 330                            # a true circle shows that nothing is stretched
for x in (440, W - 440):
    d.ellipse([x - r, H / 2 - r, x + r, H / 2 + r], outline=GREY, width=LINE)
    d.line([x - r, H / 2, x + r, H / 2], fill=GREY, width=2)
    d.line([x, H / 2 - r, x, H / 2 + r], fill=GREY, width=2)

out = Path(__file__).parents[1] / "components/automask/web/test.png"
img.save(out, bits=4, optimize=True)
print(out, out.stat().st_size, "bytes")

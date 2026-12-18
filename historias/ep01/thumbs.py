"""Thumbnail proposals (3840×2160 master + 1280×720 upload size). Vector only — no case photos are licensed."""
import cv2, numpy as np
from render import *
OUT = f'{ROOT}/out/deliver'; os.makedirs(OUT, exist_ok=True)
def save(s, name):
    a = bgr(to_np(s)); cv2.imwrite(f'{OUT}/{name}_3840x2160.png', a)
    cv2.imwrite(f'{OUT}/{name}_1280x720.jpg', cv2.resize(a, (1280, 720), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 92])
# A — the two times
s, c = new_surface(); fill_bg(c)
for i, t in enumerate(['5:48 PM', '5:57 PM']):
    x = 240 + i * 1780; y = 380
    doc_box(c, x, y, 1600, 1060)
    text(c, ('¶7 · FUNDRAISER #1' if i == 0 else '¶8 · FUNDRAISER #2'), x + 90, y + 160, MONO, 70, GREY, track=2)
    c.set_source_rgba(*LIME, .25); c.rectangle(x + 60, y + 290, 1480, 520); c.fill()
    text(c, t, x + 800, y + 720, BARLOW, 470, WHITE, True, align='c')
x1, x2, yb = 1040, 2820, 1580
c.set_source_rgb(*LIME); c.set_line_width(22); c.move_to(x1, yb - 110); c.line_to(x1, yb); c.line_to(x2, yb); c.line_to(x2, yb - 110); c.stroke()
text(c, '9 MINUTES APART', W / 2, 1960, BARLOW, 330, LIME, True, align='c')
save(s, 'EP01_thumbnail_A_nine_minutes')
# B — $0 vs $400K+
s, c = new_surface(); fill_bg(c)
text(c, '$0', 1000, 1330, BARLOW, 760, RED, True, align='c')
text(c, '$400K+', 2760, 1330, BARLOW, 640, LIME, True, align='c')
c.set_source_rgba(*GREY, .6); c.rectangle(1640, 520, 12, 1120); c.fill()
save(s, 'EP01_thumbnail_B_zero_vs_400k')
print('ok')

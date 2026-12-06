"""Sunday 13 Dec club carousel, bold poster look. One huge word per slide, colour changes each slide."""
from style_kit import *
from lib import logo_rgba
from lib import XB, BOLD, SEMI
from PIL import Image, ImageDraw

import sys
TALL = len(sys.argv) > 1
W, H = 1080, (1920 if TALL else 1350)
Y0 = 285 if TALL else 0
OUT = '/home/claude/social/out/'
LIME, BLACK, OFF = (181, 242, 42), (16, 18, 17), (243, 241, 234)
BLUE, CORAL = (40, 84, 255), (255, 92, 58)


def fit(d, text, path, maxw, start):
    s = start
    while d.textlength(text, font=F(path, s)) > maxw:
        s -= 4
    return F(path, s)


def slide(bg, fg, word, line, n=None, sub_top=None, ghost=None):
    im = Image.new('RGBA', (W, H), bg + (255,))
    d = ImageDraw.Draw(im)
    if ghost:
        fg_ghost = tuple(int(c * 0.88 + f * 0.12) for c, f in zip(bg, fg))
        fgh = F(ANTON, 1100)
        d.text((W - 40, H + 120), ghost, font=fgh, fill=fg_ghost, anchor='rs')
    d.text((70, 70 + Y0), 'FOR CLUBS' if n is None else f'FOR CLUBS  /  {n} OF 4', font=F(XB, 30), fill=fg)
    if sub_top:
        d.text((70, 330 + Y0), sub_top, font=F(XB, 44), fill=fg)
    f = fit(d, word, ANTON, W - 140, 420)
    bb = d.textbbox((0, 0), word, font=f)
    d.text((70 - bb[0], 640 + Y0 - (bb[3] + bb[1]) // 2), word, font=f, fill=fg)
    y = 640 + Y0 + (bb[3] - bb[1]) // 2 + 70
    fl = F(BOLD, 46)
    words, cur, lines = line.split(), '', []
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=fl) <= W - 140:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    for ln in lines:
        d.text((70, y), ln, font=fl, fill=fg); y += 60
    d.text((70, H - 90), 'Example only', font=F(SEMI, 24), fill=fg)
    lg = logo_on_light(200, ink=fg, keep_green=False) if fg != OFF else logo_rgba(200)
    im.alpha_composite(lg, (W - 70 - lg.width, H - 100))
    return im


slides = [
    slide(CORAL, BLACK, 'CLUBS.', 'Your page is your shop window. Here is what players look at before they message you.', sub_top='Swipe. 4 things.'),
    slide(LIME, BLACK, 'BADGE.', 'Add your badge and a proper description: your level, how you play, what the dressing room is like.', n=1, ghost='1'),
    slide(BLUE, OFF, 'GROUND.', 'League and level, home ground and postcode, training nights and match day. No guessing.', n=2, ghost='2'),
    slide(OFF, BLACK, 'PHOTOS.', 'Your ground, your team, your training pitch. Players want to see where they would be playing.', n=3, ghost='3'),
    slide(BLACK, LIME, 'FEES.', 'Match subs and monthly fees, or set it to "free" or "ask us". Being upfront gets more replies.', n=4, ghost='4'),
    slide(LIME, BLACK, 'FINISH IT.', 'Fill in every section of your club profile on BallFindr. Free to join. Link in bio.'),
]
for i, s in enumerate(slides, 1):
    save_jpg(s, f'{OUT}club-posters-{"tiktok-" if TALL else ""}{i}.jpg')
print('ok')

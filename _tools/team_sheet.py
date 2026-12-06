"""Sunday 13 Dec club carousel, 'team sheet' on a pitch. Example data only.
Usage: python3 team_sheet.py [tall]"""
import sys
from PIL import Image, ImageDraw, ImageFilter
from player_card import M
from lib import logo_rgba
from style_kit import save_jpg

TALL = len(sys.argv) > 1
W, H = 1080, (1920 if TALL else 1350)
Y0 = 285 if TALL else 0
OUT = '/home/claude/social/out/'
GOLD = (250, 210, 60)
DARK = (12, 20, 30)
MINT = (120, 230, 160)
LINE = (235, 245, 235)

SPOTS = [  # key, label, x, y
    ('badge', 'BADGE', 330, 455), ('desc', 'DESCRIPTION', 750, 455),
    ('ground', 'GROUND', 330, 690), ('train', 'TRAINING', 750, 690),
    ('photos', 'PHOTOS', 330, 925), ('fees', 'FEES', 750, 925),
]


def pitch():
    im = Image.new('RGBA', (W, H), (30, 120, 60, 255))
    d = ImageDraw.Draw(im)
    for i in range(0, H, 120):
        if (i // 120) % 2:
            d.rectangle([0, i, W, i + 120], fill=(36, 132, 66))
    d.rectangle([50, 50, W - 50, H - 50], outline=LINE, width=6)
    cy = Y0 + 690
    d.line([50, cy, W - 50, cy], fill=LINE, width=6)
    d.ellipse([W / 2 - 140, cy - 140, W / 2 + 140, cy + 140], outline=LINE, width=6)
    d.ellipse([W / 2 - 10, cy - 10, W / 2 + 10, cy + 10], fill=LINE)
    d.rectangle([W / 2 - 240, H - 230, W / 2 + 240, H - 50], outline=LINE, width=6)
    return im


def tick(d, x, y, s=1.0, col=(20, 20, 20)):
    d.line([x - 28 * s, y + 2 * s, x - 6 * s, y + 26 * s], fill=col, width=int(12 * s))
    d.line([x - 6 * s, y + 26 * s, x + 32 * s, y - 24 * s], fill=col, width=int(12 * s))


def slide(filled, new, panel_title, panel_lines, cover=False, final=False):
    im = pitch()
    d = ImageDraw.Draw(im)
    # header
    d.rounded_rectangle([110, 110 + Y0, W - 110, 330 + Y0], radius=26, fill=DARK)
    d.text((W / 2, 140 + Y0), 'CLUB PROFILE', font=M(46, 'ExtraBold'), fill=MINT, anchor='mt')
    d.text((W / 2, 196 + Y0), 'TEAM COMPLETE' if final else 'TEAM SHEET', font=M(80 if final else 96, 'Black Italic'), fill=GOLD if final else 'white', anchor='mt')
    # glow for new spots
    if new:
        gl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(gl)
        for k, _, x, y in SPOTS:
            if k in new:
                gd.ellipse([x - 120, y + Y0 - 120, x + 120, y + Y0 + 120], fill=GOLD + (170,))
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
        d = ImageDraw.Draw(im)
    for i, (k, lab, x, y) in enumerate(SPOTS):
        y += Y0
        on = k in filled
        d.ellipse([x - 68, y - 68, x + 68, y + 68], fill=GOLD if on else (24, 90, 46), outline='white', width=6)
        if on:
            tick(d, x, y)
        else:
            d.text((x, y), str(i + 1), font=M(64, 'Black Italic'), fill='white', anchor='mm')
        f = M(32, 'ExtraBold')
        tw = d.textlength(lab, font=f)
        d.rounded_rectangle([x - tw / 2 - 22, y + 80, x + tw / 2 + 22, y + 130], radius=14, fill=DARK)
        d.text((x, y + 105), lab, font=f, fill=GOLD if k in (new or ()) else 'white', anchor='mm')
    # info panel
    py = 1100 + Y0
    d.rounded_rectangle([90, py, W - 90, py + 220], radius=26, fill=DARK)
    d.text((130, py + 30), panel_title, font=M(44, 'Black Italic'), fill=GOLD)
    yy = py + 96
    for ln in panel_lines:
        d.text((130, yy), ln, font=M(34, 'SemiBold'), fill='white'); yy += 46
    n = len(filled)
    d.text((W - 130, py + 34), f'{n}/6', font=M(40, 'Black Italic'), fill=MINT, anchor='ra')
    d.text((80, 64 + Y0), 'Example only', font=M(24, 'SemiBold'), fill=LINE)
    lg = logo_rgba(170)
    im.alpha_composite(lg, (W - 80 - lg.width, 58 + Y0))
    return im


ALL = {'badge', 'desc', 'ground', 'train', 'photos', 'fees'}
slides = [
    slide(set(), None, 'PICK YOUR STARTING SIX', ['Players check your club page before they', 'message. Fill every spot. Swipe  →'], cover=True),
    slide({'badge', 'desc'}, {'badge', 'desc'}, 'BADGE + DESCRIPTION', ['Add your badge so players know you.', 'Say your level, style and the vibe.']),
    slide({'badge', 'desc', 'ground', 'train'}, {'ground', 'train'}, 'GROUND + TRAINING', ['League, home ground and postcode,', 'training nights and match day.']),
    slide({'badge', 'desc', 'ground', 'train', 'photos'}, {'photos'}, 'PHOTOS', ['Your ground, team and training pitch.', 'Show players where they would play.']),
    slide(ALL, {'fees'}, 'FEES', ['Subs and monthly fees, or "free"', 'or "ask us". Upfront gets replies.']),
    slide(ALL, None, 'READY FOR KICK-OFF', ['Finish your club profile on BallFindr.', 'Free to join. Link in bio.'], final=True),
]
for i, s in enumerate(slides, 1):
    save_jpg(s, f'{OUT}team-sheet-{"tiktok-" if TALL else ""}{i}.jpg')
print('ok')

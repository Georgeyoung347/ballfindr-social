"""Monday 7 Dec player carousel, 'scouting report' look. Example data only."""
from style_kit import *
from PIL import Image, ImageDraw

W, H = 1080, 1350
OUT = '/home/claude/social/out/'
INK = (28, 36, 30)
SOFT = (96, 100, 92)
RED = (190, 48, 38)
LINE = (200, 190, 170)
GRN = (58, 110, 20)


def base(page=None):
    im = paper(W, H, seed=page or 0)
    d = ImageDraw.Draw(im)
    # header strip like a printed form
    d.text((80, 70), 'BALLFINDR  /  SCOUTING DEPT.', font=F(MONO, 26), fill=SOFT)
    if page:
        t = f'PAGE {page} OF 4'
        f = F(MONO, 26)
        d.text((W - 80 - d.textlength(t, font=f), 70), t, font=f, fill=SOFT)
    d.line([80, 118, W - 80, 118], fill=INK, width=3)
    d.line([80, 126, W - 80, 126], fill=INK, width=1)
    # footer
    d.line([80, H - 120, W - 80, H - 120], fill=LINE, width=2)
    d.text((80, H - 92), 'Example only', font=F(MONO_R, 22), fill=SOFT)
    lg = logo_on_light(190)
    im.alpha_composite(lg, (W - 80 - lg.width, H - 100))
    return im, d


def wrap(d, text, f, maxw):
    out, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            out.append(cur); cur = w
    return out + ([cur] if cur else [])


def checkbox(d, x, y, s=34, ticked=True):
    d.rectangle([x, y, x + s, y + s], outline=INK, width=3)
    if ticked:
        d.line([x + 6, y + s * 0.55, x + s * 0.42, y + s - 6], fill=GRN, width=6)
        d.line([x + s * 0.42, y + s - 6, x + s + 8, y - 8], fill=GRN, width=6)


def cover():
    im, d = base()
    d.text((80, 190), 'SCOUTING', font=F(SERIF_B, 190), fill=INK)
    d.text((80, 370), 'REPORT', font=F(SERIF_B, 190), fill=INK)
    d.text((84, 590), 'What clubs check before they message you.', font=F(SERIF_I, 46), fill=SOFT)
    # form block
    y = 720
    for k, v in (('PLAYER', 'YOUR NAME'), ('PROFILE', '35% complete'), ('VERDICT', 'Not ready yet')):
        d.text((80, y), k, font=F(MONO, 30), fill=SOFT)
        d.text((330, y - 6), v, font=F(SERIF_BI, 44), fill=INK if k != 'VERDICT' else RED)
        d.line([330, y + 48, W - 80, y + 48], fill=LINE, width=2)
        y += 88
    st = stamp('4 THINGS CLUBS CHECK', F(MONO, 40), angle=-8)
    im.alpha_composite(st, (W - st.width - 70, 1035 - st.height // 2))
    d.text((80, H - 190), 'Swipe for the full report  →', font=F(MONO, 30), fill=INK)
    return im


def page(n, title, checks, note, stamp_txt):
    im, d = base(n)
    d.text((80, 170), f'{n:02d}.', font=F(SERIF_B, 150), fill=RED)
    ft = F(SERIF_B, 82)
    y = 190
    for ln in wrap(d, title, ft, W - 380):
        d.text((300, y), ln, font=ft, fill=INK); y += 86
    y = max(y + 80, 460)
    d.text((80, y), 'WHAT WE CHECK', font=F(MONO, 28), fill=SOFT)
    y += 66
    fc = F(SERIF_B, 54)
    for c in checks:
        checkbox(d, 84, y + 12, s=38)
        for i, ln in enumerate(wrap(d, c, fc, W - 260)):
            d.text((150, y), ln, font=fc, fill=INK); y += 66
        y += 34
    y += 30
    d.line([80, y, W - 80, y], fill=LINE, width=2)
    y += 50
    d.text((80, y), "SCOUT'S NOTE", font=F(MONO, 28), fill=SOFT)
    y += 60
    fn = F(SERIF_I, 54)
    for ln in wrap(d, note, fn, W - 160):
        d.text((80, y), ln, font=fn, fill=(40, 60, 120)); y += 66
    st = stamp(stamp_txt, F(MONO, 42), angle=-10)
    im.alpha_composite(st, (W - st.width - 70, max(y + 40, H - 170 - st.height) if y + 40 < H - 170 - st.height else y + 10))
    return im


def verdict():
    im, d = base()
    d.text((80, 190), 'VERDICT', font=F(SERIF_B, 190), fill=INK)
    fi = F(SERIF_I, 52)
    y = 420
    for ln in ('A full profile gets seen.', 'A half-empty one gets scrolled past.'):
        d.text((84, y), ln, font=fi, fill=SOFT); y += 70
    y += 50
    for k in ('Photo and football details', 'Area and availability', 'Bio and what you want', 'Photos and clips'):
        checkbox(d, 84, y + 6)
        d.text((150, y), k, font=F(SERIF_B, 46), fill=INK)
        y += 74
    st = stamp('READY TO SIGN', F(MONO, 54), color=GRN, angle=-9)
    im.alpha_composite(st, (W - st.width - 70, y - 40))
    d.text((80, H - 230), 'Finish yours on BallFindr.', font=F(SERIF_B, 54), fill=INK)
    d.text((80, H - 168), 'FREE TO JOIN  ·  LINK IN BIO', font=F(MONO, 30), fill=RED)
    return im


slides = [
    cover(),
    page(1, 'Clear photo, football details',
         ['A recent photo, ideally in kit', 'Position, level and height', 'Any second positions'],
         'First thing I look at. No photo and I scroll on.', 'MUST HAVE'),
    page(2, 'Where you are and when you can play',
         ['Your postcode area', 'Availability and training nights', '"Open to trials" switched on'],
         'If I cannot see you are local and free on our nights, I will not ask.', 'CHECKED'),
    page(3, 'A short bio and what you are after',
         ['Two or three lines on how you play', 'Saturday, Sunday or a step up'],
         'Tell me what you bring. Keep it short.', 'CHECKED'),
    page(4, 'Photos and clips of you playing',
         ['Up to 4 photos and clips', 'Clips up to 20 seconds', 'Best one first'],
         'A 10-second clip tells me more than any bio.', 'STRONG'),
    verdict(),
]
for i, s in enumerate(slides, 1):
    save_jpg(s, f'{OUT}scout-report-{i}.jpg')
print('ok')

"""Thursday carousel: single-club spotlight (collaboration post). Usage: python3 spotlight_solo.py [badge.png]"""
import sys, os
from lib import *

W, H = 1080, 1350
BG = background(W, H, cy=0.38)
OUT = '/home/claude/social/out/'
BADGE = sys.argv[1] if len(sys.argv) > 1 and os.path.exists(sys.argv[1]) else None

CLUB = dict(
    name='LONDON ACADEMICS FC', short='LONDON ACADEMICS', area='East London', founded='2020',
    story=['Founded in 2020 by university', 'graduates to bring together', 'players studying in London.', '',
           'Teamwork, and playing for', 'the love of the game.'],
    leagues=[('Saturday', 'Essex Alliance League, Div. 3'), ('Sunday', 'Inner London League, Premier')],
    when=[('Training', 'Wednesday'), ('Saturday home', 'Enfield College Sports Centre'), ('Sunday home', 'Victoria Park')],
    wanted='All positions',
    colours=dict(name=[(243, 245, 241), (223, 5, 8)], glow=(223, 5, 8), stripe=[(30, 84, 160), (243, 245, 241), (223, 5, 8)]),
)
slug = 'london-academics'


def save(frame, path):
    cv2.imwrite(path, cv2.cvtColor((np.clip(frame, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])


def small_logo(img, y=70):
    lg = logo_rgba(300)
    img.alpha_composite(lg, ((W - lg.width) // 2, y))


def fit(d, txt, name, size, maxw):
    while d.textlength(txt, font=font(name, size)) > maxw and size > 28:
        size -= 2
    return font(name, size)


def header(L, step, total=3):
    small_logo(L)
    chip(L, W / 2, 250, f'CLUB SPOTLIGHT  ·  {step}/{total}', font(XB, 28), (10, 12, 10), GREEN, pad=(24, 12), anchor='m')


def finish(L, G=None, gcol=GREEN):
    f = BG.copy()
    if G is not None:
        g = to_pm(G); f = comp(f, glow(g, 22, 0.45, gcol)); f = comp(f, g)
    return comp(f, to_pm(L))


def cover():
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); G = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    small_logo(L)
    chip(L, W / 2, 260, 'CLUB SPOTLIGHT', font(XB, 30), (10, 12, 10), GREEN, pad=(26, 12), anchor='m')
    y = 360 if BADGE else 470
    if BADGE:
        b = Image.open(BADGE).convert('RGBA'); s = 300 / max(b.size)
        b = b.resize((int(b.width * s), int(b.height * s)), Image.LANCZOS)
        L.alpha_composite(b, ((W - b.width) // 2, y)); y += 340
    words = CLUB['short'].split()
    col = CLUB.get('colours')
    for i, wd in enumerate(words):
        last = i == len(words) - 1
        tgt = G if last else L
        c = (col['name'][min(i, len(col['name']) - 1)] if col else (GREEN if last else WHITE))
        f = fit(d, wd, H1, 200 if not BADGE else 150, W - 140)
        _, ch = draw_text(tgt, wd, f, c, W / 2, y)
        y += ch + 36
    if col and col.get('stripe'):
        sw, sh = 90, 10
        x0 = W / 2 - sw * len(col['stripe']) / 2
        for j, sc in enumerate(col['stripe']):
            d.rounded_rectangle([x0 + j * sw + 3, y - 6, x0 + (j + 1) * sw - 3, y - 6 + sh], radius=5, fill=tuple(sc) + (255,))
        y += 30
    draw_text(L, f"{CLUB['area']}  ·  Est. {CLUB['founded']}", font(SEMI, 40), (190, 196, 190), W / 2, y + 30)
    draw_text(L, 'Swipe to meet the club  →', font(BOLD, 38), (205, 208, 204), W / 2, 1200)
    return finish(L, G, CLUB['colours']['glow'] if CLUB.get('colours') else GREEN)


def story():
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    header(L, 1)
    rounded(L, [80, 340, W - 80, 1180], 44, CARD + (245,), CARD_LINE, 3)
    draw_text(L, 'THE CLUB', font(XB, 30), GREEN, W / 2, 400, tracking=4)
    y = 470
    for ln in CLUB['story']:
        if ln:
            draw_text(L, ln, font(BOLD, 46), WHITE, W / 2, y)
        y += 70
    y += 90
    for k, v in CLUB['leagues']:
        d.line([150, y - 26, W - 150, y - 26], fill=CARD_LINE, width=2)
        d.text((150, y - font(SEMI, 32).getbbox('H')[1]), k, font=font(SEMI, 32), fill=(150, 156, 150))
        fv = fit(d, v, BOLD, 32, 560); tw = d.textlength(v, font=fv)
        d.text((W - 150 - tw, y - fv.getbbox('H')[1]), v, font=fv, fill=WHITE)
        y += 100
    return finish(L)


def when():
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    header(L, 2)
    rounded(L, [80, 340, W - 80, 1180], 44, CARD + (245,), CARD_LINE, 3)
    draw_text(L, 'WHERE & WHEN', font(XB, 30), GREEN, W / 2, 400, tracking=4)
    draw_text(L, 'Saturdays and Sundays', font(H1, 64), WHITE, W / 2, 500)
    draw_text(L, CLUB['area'], font(SEMI, 40), (170, 176, 170), W / 2, 600)
    y = 760
    for k, v in CLUB['when']:
        d.line([150, y - 40, W - 150, y - 40], fill=CARD_LINE, width=2)
        d.text((150, y - font(SEMI, 34).getbbox('H')[1]), k, font=font(SEMI, 34), fill=(150, 156, 150))
        fv = fit(d, v, BOLD, 34, 520); tw = d.textlength(v, font=fv)
        d.text((W - 150 - tw, y - fv.getbbox('H')[1]), v, font=fv, fill=WHITE)
        y += 140
    return finish(L)


def recruiting():
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); G = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    header(L, 3)
    draw_text(L, 'NOW RECRUITING', font(XB, 34), GREEN, W / 2, 420, tracking=4)
    _, ch = draw_text(L, 'ALL', font(H1, 200), WHITE, W / 2, 500)
    draw_text(G, 'POSITIONS', font(H1, 170), GREEN, W / 2, 500 + ch + 40)
    draw_text(L, 'Apply to London Academics FC', font(BOLD, 44), WHITE, W / 2, 940)
    draw_text(L, 'on BallFindr. Free to join.', font(BOLD, 44), WHITE, W / 2, 1006)
    draw_text(L, 'Link in bio', font(SEMI, 38), (190, 196, 190), W / 2, 1110)
    return finish(L, G)


def cta():
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); G = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lg = logo_rgba(760); L.alpha_composite(lg, ((W - lg.width) // 2, 300))
    draw_text(L, 'Your next club is', font(H1, 80), WHITE, W / 2, 560)
    draw_text(G, 'ALREADY LOOKING.', font(H1, 84), GREEN, W / 2, 670)
    draw_text(L, 'Search clubs, trials & vacancies near you.', font(SEMI, 38), (190, 196, 190), W / 2, 820)
    as_ = Image.open(ASSETS + 'as.png').convert('RGBA'); gp = Image.open(ASSETS + 'gp.png').convert('RGBA')
    gap = 24; bx = (W - (as_.width + gap + gp.width)) // 2
    L.alpha_composite(as_, (bx, 920)); L.alpha_composite(gp, (bx + as_.width + gap, 920))
    draw_text(L, 'FREE TO JOIN  ·  LINK IN BIO', font(BOLD, 36), (205, 208, 204), W / 2, 1110, tracking=2)
    return finish(L, G)


for i, s in enumerate([cover(), story(), when(), recruiting(), cta()], 1):
    save(s, f'{OUT}{slug}-{i}.jpg')
print('ok')

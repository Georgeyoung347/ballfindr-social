"""Thu carousel: clubs holding trials now (real public vacancies on ballfindr.co.uk)."""
from lib import *

W, H = 1080, 1350
BG = background(W, H, cy=0.38)

CLUBS_OLD = [
    dict(name='SPORTING MAIDSTONE', area='Maidstone, Kent', team="Men's", wanted='All positions welcome',
         rows=[('Training', 'Monday'), ('Matches', 'Sunday'), ('Experience', 'Welcome, not required')]),
    dict(name='THAMESIDE WFC', area='Maidenhead', team="Women's  ·  16+", wanted='All positions',
         rows=[('League', "Thames Valley County Women's"), ('Training', 'Wednesday'), ('Matches', 'Sunday')]),
    dict(name='SANDBACH TOWN', area='Sandbach, Cheshire', team='Step 8', wanted='All positions considered',
         rows=[('League', 'Cheshire League Div. 3'), ('Training', 'Wednesday'), ('Matches', 'Saturday')]),
    dict(name='EAST LONDON BALLERS', area='East London', team='Sunday football', wanted='All positions',
         rows=[('Training', 'Thursday'), ('Matches', 'Sunday')]),
]


CLUBS = [
    dict(name='CHINGFORD HARRIERS', area='Chingford, East London', team="Essex Alliance League",
         rows=[('League', 'Essex Alliance League'), ('Division', 'Division Two'), ('Area', 'Chingford')]),
    dict(name='WANDSWORTH BOROUGH WOMEN', area='Wandsworth, South West London', team="Women's football",
         rows=[('League', "Greater London Women's"), ('Division', 'Div. Two South & Central'), ('Area', 'Wandsworth')]),
]


def save(frame, path):
    cv2.imwrite(path, cv2.cvtColor((np.clip(frame, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])


def small_logo(img, y=70):
    lg = logo_rgba(300)
    img.alpha_composite(lg, ((W - lg.width) // 2, y))


def fit_font(d, txt, name, size, maxw):
    while d.textlength(txt, font=font(name, size)) > maxw and size > 30:
        size -= 2
    return font(name, size)


def cover():
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    small_logo(L)
    chip(L, W / 2, 330, 'ON BALLFINDR', font(XB, 30), (10, 12, 10), GREEN, pad=(26, 12), anchor='m')
    G = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    y = 440
    for t, col, s in (('CLUB', WHITE, 220), ('SPOTLIGHT', GREEN, 170)):
        _, ch = draw_text(G if col == GREEN else L, t, font(H1, s), col, W / 2, y)
        y += ch + 40
    draw_text(L, 'Two clubs to know this week  →', font(BOLD, 40), (205, 208, 204), W / 2, 1180)
    f = BG.copy()
    g = to_pm(G)
    f = comp(f, glow(g, 22, 0.5, GREEN))
    f = comp(f, g)
    f = comp(f, to_pm(L))
    return f


def club_slide(c, idx):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    small_logo(L)
    chip(L, W / 2, 250, f'CLUB SPOTLIGHT  ·  {idx}/2', font(XB, 28), (10, 12, 10), GREEN, pad=(24, 12), anchor='m')
    rounded(L, [80, 340, W - 80, 1180], 44, CARD + (245,), CARD_LINE, 3)
    fn = fit_font(d, c['name'], H1, 92, W - 240)
    draw_text(L, c['name'], fn, WHITE, W / 2, 410)
    draw_text(L, c['area'], font(SEMI, 40), (170, 176, 170), W / 2, 540)
    draw_text(L, c['team'], font(BOLD, 34), GREEN, W / 2, 606)
    # wanted
    rounded(L, [140, 680, W - 140, 790], 28, (32, 38, 34, 255), GREEN, 3)
    draw_text(L, 'FIND THEM ON', font(XB, 26), GREEN, W / 2, 698, tracking=3)
    draw_text(L, 'BallFindr', font(XB, 44), WHITE, W / 2, 738)
    y = 840
    for k, v in c['rows']:
        d.text((150, y - font(SEMI, 34).getbbox('H')[1]), k, font=font(SEMI, 34), fill=(150, 156, 150))
        fv = fit_font(d, v, BOLD, 34, 520)
        tw = d.textlength(v, font=fv)
        d.text((W - 150 - tw, y - fv.getbbox('H')[1]), v, font=fv, fill=WHITE)
        y += 86
        if y < 1120:
            d.line([150, y - 36, W - 150, y - 36], fill=CARD_LINE, width=2)
    draw_text(L, 'Search clubs near you  ·  link in bio', font(BOLD, 36), (205, 208, 204), W / 2, 1240)
    return comp(BG.copy(), to_pm(L))


def cta():
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    G = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lg = logo_rgba(760)
    L.alpha_composite(lg, ((W - lg.width) // 2, 300))
    draw_text(L, 'Your next club is', font(H1, 80), WHITE, W / 2, 560)
    draw_text(G, 'ALREADY LOOKING.', font(H1, 84), GREEN, W / 2, 670)
    draw_text(L, 'Search clubs, trials & vacancies near you.', font(SEMI, 38), (190, 196, 190), W / 2, 820)
    as_ = Image.open(ASSETS + 'as.png').convert('RGBA'); gp = Image.open(ASSETS + 'gp.png').convert('RGBA')
    gap = 24; bx = (W - (as_.width + gap + gp.width)) // 2
    L.alpha_composite(as_, (bx, 920)); L.alpha_composite(gp, (bx + as_.width + gap, 920))
    draw_text(L, 'FREE TO JOIN  ·  LINK IN BIO', font(BOLD, 36), (205, 208, 204), W / 2, 1110, tracking=2)
    f = BG.copy(); g = to_pm(G)
    f = comp(f, glow(g, 20, 0.5, GREEN)); f = comp(f, g); f = comp(f, to_pm(L))
    return f


slides = [cover()] + [club_slide(c, i + 1) for i, c in enumerate(CLUBS)] + [cta()]
for i, s in enumerate(slides, 1):
    save(s, f'/home/claude/social/out/club-spotlight-{i}.jpg')
print('ok')

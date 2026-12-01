"""Video: max out your profile (players and clubs). Example data only."""
import sys
from phone import *

OUT = sys.argv[1]
PREVIEW = [int(x) for x in sys.argv[2:]]
FPS, N = 30, 660
BG = background(W, H)
BODY = to_pm(phone_body())
MASK = screen_mask()
END = end_card('FINISH YOUR PROFILE TODAY  ·  LINK IN BIO')
CX0, CW = SX + 30, SW - 60


def headline(l1, l2, s1=110, s2=150, y=760):
    a = Image.new('RGBA', (W, H), (0, 0, 0, 0)); b = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(a)
    f1 = font(H1, s1)
    while d.textlength(l1, font=f1) > W - 120: f1 = font(H1, f1.size - 4)
    f2 = font(H1, s2)
    while d.textlength(l2, font=f2) > W - 120: f2 = font(H1, f2.size - 4)
    _, c1 = draw_text(a, l1, f1, WHITE, W / 2, y)
    draw_text(b, l2, f2, GREEN, W / 2, y + c1 + 46)
    return to_pm(a), to_pm(b)


HL1 = headline('IS YOUR PROFILE', 'HALF EMPTY?')
HL2 = headline('A FULL PROFILE', 'GETS NOTICED.')


def label(txt, sub):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    chip(im, W / 2, 300, txt, font(XB, 30), (10, 12, 10), GREEN, pad=(26, 12), anchor='m')
    draw_text(im, sub, font(H1, 60), WHITE, W / 2, 400)
    return to_pm(im)


LAB_P = label('FOR PLAYERS', 'Tick off every section')
LAB_C = label('FOR CLUBS', 'Same goes for your club')

PLAYER = dict(title='YOUR NAME', line='Striker  ·  Step 7  ·  Your area', initials='YN',
              items=['Profile photo', 'Position and level', 'Your area', 'Availability and training', 'Bio and what you want', 'Photos and clips'], start=40)
CLUB = dict(title='EXAMPLE FC', line='Example League  ·  Saturday', initials=None,
            items=['Club badge', 'Club description', 'Ground and postcode', 'Training and match day', 'Photos', 'Fees'], start=35)


def screen(p, ticks, pct):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y = SY + 170
    d.text((CX0, y), 'MY PROFILE', font=font(XB, 22), fill=(130, 138, 130))
    y += 44
    rounded(im, [CX0, y, CX0 + CW, y + 130], 26, CARD + (255,), CARD_LINE, 2)
    if p['initials']:
        d.ellipse([CX0 + 24, y + 28, CX0 + 98, y + 102], fill=(40, 46, 42), outline=GREEN, width=3)
        d.text((CX0 + 40, y + 50), p['initials'], font=font(XB, 26), fill=GREEN)
    else:
        sx, sy = CX0 + 34, y + 30
        d.polygon([(sx, sy + 7), (sx + 28, sy), (sx + 56, sy + 7), (sx + 54, sy + 38), (sx + 28, sy + 66), (sx + 2, sy + 38)], outline=GREEN, width=4)
    d.text((CX0 + 120, y + 30), p['title'], font=font(XB, 32), fill=WHITE)
    d.text((CX0 + 120, y + 78), p['line'], font=font(MED, 22), fill=(160, 166, 160))
    y += 160
    d.text((CX0, y), 'Profile', font=font(BOLD, 26), fill=WHITE)
    t = f'{int(round(pct))}%'; ft = font(H1, 34); tw = d.textlength(t, font=ft)
    d.text((CX0 + CW - tw, y - 6), t, font=ft, fill=GREEN)
    y += 46
    d.rounded_rectangle([CX0, y, CX0 + CW, y + 18], radius=9, fill=(40, 46, 42))
    d.rounded_rectangle([CX0, y, CX0 + max(18, CW * pct / 100), y + 18], radius=9, fill=GREEN)
    y += 50
    for i, it in enumerate(p['items']):
        done = i < ticks
        rounded(im, [CX0, y, CX0 + CW, y + 84], 20, (26, 30, 28, 255), GREEN if done else CARD_LINE, 2)
        d.text((CX0 + 24, y + 26), it, font=font(SEMI, 26), fill=WHITE if done else (150, 156, 150))
        cx = CX0 + CW - 50
        if done:
            d.ellipse([cx - 18, y + 24, cx + 18, y + 60], fill=GREEN)
            d.line([cx - 9, y + 42, cx - 2, y + 50], fill=(10, 12, 10), width=5)
            d.line([cx - 2, y + 50, cx + 10, y + 34], fill=(10, 12, 10), width=5)
        else:
            d.ellipse([cx - 18, y + 24, cx + 18, y + 60], outline=(90, 96, 90), width=3)
        y += 98
    if pct >= 99.5:
        chip(im, CX0 + CW / 2, y + 10, 'Profile complete', font(XB, 26), (10, 12, 10), GREEN, pad=(24, 12), anchor='m')
    return to_pm(im)


CACHE = {}


def scr(p, ticks, pct):
    k = (p['title'], ticks, round(pct))
    if k not in CACHE:
        CACHE[k] = screen(p, ticks, round(pct))
    return CACHE[k]


def phone_seg(f, n, t0, t1, p, lab):
    ep = ease((n - t0) / 14); eo = ease((n - (t1 - 14)) / 14) if n >= t1 - 14 else 0
    dy = (1 - ep) * 500 + eo * 300
    k = max(0, n - t0 - 24)
    ticks = min(6, k // 26)
    frac = min(1, (k % 26) / 10) if ticks < 6 else 1
    pct_from = p['start'] + (100 - p['start']) * ticks / 6
    pct_to = p['start'] + (100 - p['start']) * min(6, ticks + 1) / 6
    pct = pct_from if ticks >= 6 else pct_from + (pct_to - pct_from) * 0
    pct = p['start'] + (100 - p['start']) * ticks / 6
    s = scr(p, ticks, pct) * MASK
    ph = s + BODY * (1 - s[..., 3:4])
    f = comp(f, ph, 1 - eo, eo * 10, dy)
    el = ease((n - t0 - 6) / 10)
    f = comp(f, lab, el * (1 - eo), (1 - el) * 12, (1 - el) * 20)
    return f


def frame(n):
    f = BG.copy()
    for (a, b), t0, t1 in ((HL1, 0, 68), (HL2, 70, 138)):
        if t0 <= n < t1 + 8:
            ea = ease((n - t0) / 9); eb = ease((n - t0 - 5) / 9)
            eo = ease((n - t1) / 8) if n >= t1 else 0
            if ea > 0:
                f = comp(f, a, ea * (1 - eo), (1 - ea) * 18 + eo * 18)
            if eb > 0:
                f = comp(f, glow(b, 20, 0.5, GREEN), eb * (1 - eo), (1 - eb) * 18 + eo * 18)
                f = comp(f, b, eb * (1 - eo), (1 - eb) * 18 + eo * 18)
    if 140 <= n < 360:
        f = phone_seg(f, n, 140, 360, PLAYER, LAB_P)
    if 360 <= n < 572:
        f = phone_seg(f, n, 360, 572, CLUB, LAB_C)
    if n >= 566:
        f = draw_end(f, END, 566, n)
    return f


if PREVIEW:
    for n in PREVIEW:
        cv2.imwrite(f'/home/claude/social/out/v3_{n}.png', cv2.cvtColor((np.clip(frame(n), 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
else:
    w = Writer(OUT, W, H, FPS)
    for n in range(N):
        w.write(frame(n))
    w.close()

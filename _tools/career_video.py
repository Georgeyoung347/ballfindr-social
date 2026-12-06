"""Thursday 10 Dec video: career mode / manager mode game menus. Example data only.
Usage: python3 career_video.py out.mp4 | python3 career_video.py x <frame> ..."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from player_card import M
from lib import ease, Writer, logo_rgba, ASSETS

W, H, FPS = 1080, 1920, 30
S = lambda s: int(s * FPS)
N = S(23)
TEAL = (120, 230, 220)
GOLD = (250, 210, 60)
ROW = (28, 66, 84)
ROW_DONE = (24, 54, 66)
INK = (10, 20, 30)


def bg_img(c1, c2):
    y = np.linspace(0, 1, H)[:, None, None]
    a = np.array(c1, np.float32) * (1 - y) + np.array(c2, np.float32) * y
    a = np.broadcast_to(a, (H, W, 3)).copy()
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    for off, wd, k in ((0.2, 90, 10), (0.65, 160, 7)):
        dist = np.abs((xx - yy * 0.5) - W * off * 1.8 + 400) / wd
        a += np.exp(-dist ** 2)[..., None] * k
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')


BG_P = bg_img((6, 60, 70), (10, 14, 40))
BG_C = bg_img((50, 22, 70), (12, 12, 36))

MODES = {
    'player': dict(bg=BG_P, tag='CAREER MODE', title='SEASON 26/27', save='YOUR NAME  ·  STRIKER',
                   items=['Find a club', 'Complete profile', 'Get a trial', 'Sign for a club'],
                   steps=['Photo added', 'Area and availability set', 'Bio written', 'Clips uploaded'],
                   start=35, notify='Example FC invited you to a trial', unlock=2),
    'club': dict(bg=BG_C, tag='MANAGER MODE', title='EXAMPLE FC', save='SATURDAY  ·  EXAMPLE LEAGUE',
                 items=['Post a vacancy', 'Club profile', 'Get applications', 'Sign players'],
                 steps=['Badge uploaded', 'Ground and training set', 'Photos added', 'Fees listed'],
                 start=40, notify='3 players are interested in your vacancy', unlock=2),
}
# timeline (seconds)
P0, P1 = 0.0, 11.0   # player section
C0, C1 = 11.0, 19.6  # club section
E0 = 19.6            # end card


def key_is_club(m):
    return m['tag'] == 'MANAGER MODE'


def menu(m, k_steps, pct, unlocked, sel_done, accent):
    """Draw static menu state."""
    im = m['bg'].copy()
    d = ImageDraw.Draw(im)
    d.text((70, 340), m['tag'], font=M(38, 'ExtraBold'), fill=accent)
    d.text((70, 390), m['title'], font=M(96, 'Black Italic'), fill='white')
    d.text((72, 510), m['save'], font=M(34, 'Bold'), fill=(170, 200, 210))
    y = 620
    for i, t in enumerate(m['items']):
        if i == 0:
            state, fill, tc = 'DONE', ROW_DONE, (150, 190, 200)
        elif i == 1:
            state = 'COMPLETE' if sel_done else 'OBJECTIVE'
            fill, tc = accent, INK
        elif i == m['unlock'] and unlocked:
            state, fill, tc = 'UNLOCKED', GOLD, INK
        else:
            state, fill, tc = 'LOCKED', ROW, (150, 190, 200)
        d.rounded_rectangle([70, y, W - 70, y + 140], radius=22, fill=fill)
        d.text((110, y + 70), t.upper(), font=M(50, 'Black Italic'), fill=tc if i in (1,) or (i == m['unlock'] and unlocked) else 'white', anchor='lm')
        d.text((W - 110, y + 70), state, font=M(32, 'ExtraBold'), fill=tc, anchor='rm')
        if state == 'LOCKED':
            lx, ly = W - 300, y + 70
            d.rounded_rectangle([lx - 18, ly - 6, lx + 18, ly + 24], radius=5, fill=(150, 190, 200))
            d.arc([lx - 13, ly - 26, lx + 13, ly + 4], 180, 360, fill=(150, 190, 200), width=6)
        y += 172
    # objective panel
    y += 20
    d.rounded_rectangle([70, y, W - 70, y + 330], radius=26, outline=(255, 255, 255), width=3)
    d.text((110, y + 40), 'OBJECTIVE', font=M(30, 'ExtraBold'), fill=accent)
    d.text((110, y + 84), 'Complete ' + m['items'][1].lower() if key_is_club(m) else m['items'][1], font=M(50, 'Black Italic'), fill='white')
    d.rounded_rectangle([110, y + 180, W - 110, y + 220], radius=20, fill=(255, 255, 255, 60) if False else (40, 70, 90))
    d.rounded_rectangle([110, y + 180, 110 + max(40, (W - 220) * pct / 100), y + 220], radius=20, fill=accent)
    d.text((W - 110, y + 250), f'{int(round(pct))}%', font=M(60, 'Black Italic'), fill='white', anchor='ra')
    d.text((110, y + 262), f'{k_steps}/4 done', font=M(34, 'Bold'), fill=(170, 200, 210))
    d.text((70, H - 150), 'Example only', font=M(26, 'SemiBold'), fill=(150, 170, 180))
    lg = logo_rgba(190)
    im.alpha_composite(lg, (W - 70 - lg.width, H - 160))
    return im


def popup(text, accent):
    f = M(46, 'ExtraBold Italic')
    d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    w = int(d0.textlength('+250 XP  ' + text, font=f) + 80)
    im = Image.new('RGBA', (w, 100), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, 99], radius=50, fill=(12, 16, 26, 235), outline=GOLD, width=4)
    d.text((40, 50), '+250 XP', font=f, fill=GOLD, anchor='lm')
    d.text((40 + d.textlength('+250 XP  ', font=f), 50), text, font=f, fill='white', anchor='lm')
    return im


def banner(text, color):
    im = Image.new('RGBA', (W, 220), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 30), (W, 0), (W, 190), (0, 220)], fill=color)
    d.text((W / 2, 110), text, font=M(84, 'Black Italic'), fill=INK, anchor='mm')
    return im


def notif(text):
    w, h = W - 100, 160
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=36, fill=(250, 250, 248, 250))
    d.rounded_rectangle([28, 30, 128, 130], radius=24, fill=(18, 22, 20))
    d.text((78, 80), 'B', font=M(60, 'Black'), fill=(181, 242, 42), anchor='mm')
    d.text((156, 34), 'BALLFINDR  ·  now', font=M(26, 'Bold'), fill=(110, 110, 110))
    d.text((156, 76), text, font=M(36, 'Bold'), fill=(20, 20, 20))
    return im


def hook(text):
    f = M(50, 'ExtraBold')
    d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    w = int(d0.textlength(text, font=f) + 80)
    im = Image.new('RGBA', (w, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, 109], radius=26, fill=(255, 255, 255))
    d.text((40, 55), text, font=f, fill=INK, anchor='lm')
    return im


def fade(img, a):
    if a >= 1:
        return img
    arr = np.asarray(img).copy()
    arr[..., 3] = (arr[..., 3] * max(a, 0)).astype(np.uint8)
    return Image.fromarray(arr)


CACHE = {}


def section(n, key, t0, t1, accent, hook_txt):
    m = MODES[key]
    k = n - S(t0)
    step_t = [S(2.0) + i * S(1.4) for i in range(4)]     # when each step lands, relative
    done = sum(1 for st in step_t if k >= st)
    # animate pct towards target
    prev = m['start'] + (100 - m['start']) * max(done - 1, 0) / 4 if done else m['start']
    tgt = m['start'] + (100 - m['start']) * done / 4
    since = k - (step_t[done - 1] if done else 0)
    pct = prev + (tgt - prev) * ease(since / 10) if done else m['start']
    complete_t = step_t[-1] + S(0.8)
    sel_done = k >= complete_t
    unlocked = k >= complete_t + S(0.9)
    key2 = (key, done, round(pct), sel_done, unlocked)
    if key2 not in CACHE:
        CACHE[key2] = menu(m, done, pct, unlocked, sel_done, accent)
    im = CACHE[key2].copy()
    # intro: slide menu in
    if k < 12:
        e = ease(k / 12)
        base = m['bg'].copy()
        base.alpha_composite(fade(im, e), (0, 0))
        im = base
    # XP popup for the latest step
    if done and since < S(1.3):
        p = popup(m['steps'][done - 1], accent)
        e = ease(since / 6)
        out = 1 - ease((since - S(1.0)) / 8)
        im.alpha_composite(fade(p, e * out), ((W - p.width) // 2, int(190 + 30 * (1 - e))))
    # objective complete banner
    if complete_t <= k < complete_t + S(1.3):
        kk = k - complete_t
        e = ease(kk / 6) * (1 - ease((kk - S(1.0)) / 8))
        b = banner('OBJECTIVE COMPLETE', accent)
        im.alpha_composite(fade(b, e), (0, int(820 + (1 - e) * 60)))
    # notification after unlock
    nt = complete_t + S(1.4)
    if nt <= k:
        kk = k - nt
        e = ease(kk / 8)
        nb = notif(m['notify'])
        im.alpha_composite(nb, (50, int(70 - (1 - e) * 240)))
    # hook pill at start
    if k < S(1.95):
        e = ease(k / 8) * (1 - ease((k - S(1.7)) / 6))
        hk = hook(hook_txt)
        im.alpha_composite(fade(hk, e), ((W - hk.width) // 2, 190))
    return im


def end(n):
    k = n - S(E0)
    im = BG_P.copy()
    d = ImageDraw.Draw(im)
    e = ease(k / 12)
    lg = logo_rgba(620)
    im.alpha_composite(fade(lg, e), ((W - lg.width) // 2, 520))
    d.text((W / 2, 800), 'YOUR CAREER', font=M(110, 'Black Italic'), fill='white', anchor='mt')
    d.text((W / 2, 930), 'STARTS HERE.', font=M(110, 'Black Italic'), fill=TEAL, anchor='mt')
    d.text((W / 2, 1100), 'Players and clubs. Free to join.', font=M(44, 'SemiBold'), fill=(200, 220, 225), anchor='mt')
    a = Image.open(ASSETS + 'as.png').convert('RGBA'); g = Image.open(ASSETS + 'gp.png').convert('RGBA')
    bx = (W - (a.width + 24 + g.width)) // 2
    im.alpha_composite(a, (bx, 1220)); im.alpha_composite(g, (bx + a.width + 24, 1220))
    d.text((W / 2, 1400), 'LINK IN BIO', font=M(40, 'ExtraBold'), fill='white', anchor='mt')
    if e < 1:
        base = BG_P.copy(); base.alpha_composite(fade(im, e)); im = base
    return im


def frame(n):
    t = n / FPS
    if t >= E0:
        return end(n)
    if t < C0:
        im = section(n, 'player', P0, P1, TEAL, 'Your football career, but real')
    else:
        im = section(n, 'club', C0, C1, (255, 150, 200), 'Now the manager side')
    # whip transition into club section
    if S(C0) - 8 <= n < S(C0):
        e = ease((n - (S(C0) - 8)) / 8)
        nxt = section(S(C0), 'club', C0, C1, (255, 150, 200), 'Now the manager side')
        out = Image.new('RGBA', (W, H))
        out.alpha_composite(im, (int(-W * e), 0))
        out.alpha_composite(nxt, (int(W * (1 - e)), 0))
        im = out
    return im


if __name__ == '__main__':
    if sys.argv[1] == 'x':
        for n in map(int, sys.argv[2:]):
            frame(n).convert('RGB').save(f'/home/claude/social/out/career_{n}.png')
    else:
        w = Writer(sys.argv[1], W, H, FPS)
        for n in range(N):
            w.write(np.asarray(frame(n).convert('RGB')).astype(np.float32) / 255)
        w.close()

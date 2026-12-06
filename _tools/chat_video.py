"""Thursday 10 Dec video: group-chat style, light theme. Example data only.
Usage: python3 chat_video.py out.mp4 | python3 chat_video.py x <frame> <frame> ..."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from lib import font, H1, XB, BOLD, SEMI, MED, ease, ASSETS, Writer
from style_kit import logo_on_light

W, H, FPS = 1080, 1920, 30
N = 24 * FPS
BG = (236, 236, 231)
INK = (20, 22, 21)
GREY = (120, 124, 120)
LIME = (181, 242, 42)
WHITE = (255, 255, 255)
TOP, BOTTOM = 400, 1470  # message area (keeps clear of TikTok/IG overlays)
MAXW = 680
NAMES = {'Dan': (214, 80, 60), 'Kev': (40, 110, 220), 'Chairman': (150, 70, 200), 'Coach': (20, 140, 110)}


def wrap(d, text, f, maxw):
    out, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            out.append(cur); cur = w
    return out + ([cur] if cur else [])


def shadowed(im, r=26, alpha=40):
    pad = 30
    out = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0))
    m = im.split()[3].point(lambda v: alpha if v > 0 else 0)
    sh.paste((0, 0, 0, 255), (pad, pad + 8), m)
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    out.alpha_composite(sh)
    out.alpha_composite(im, (pad, pad))
    return out, pad


def text_bubble(text, me, who=None):
    f = font(MED, 42)
    d0 = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    lines = wrap(d0, text, f, MAXW - 64)
    tw = max(d0.textlength(l, font=f) for l in lines)
    nh = 44 if who else 0
    w = int(max(tw, d0.textlength(who or '', font=font(BOLD, 30))) + 64)
    h = int(len(lines) * 54 + 40 + nh)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=34, fill=(LIME if me else WHITE) + (255,))
    y = 20
    if who:
        d.text((32, 16), who, font=font(BOLD, 30), fill=NAMES.get(who, GREY))
        y += nh
    for l in lines:
        d.text((32, y), l, font=f, fill=INK); y += 54
    return im


def typing_bubble(phase):
    im = Image.new('RGBA', (170, 92), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 169, 91], radius=34, fill=WHITE)
    for i in range(3):
        a = 0.5 + 0.5 * np.sin(phase * 2 * np.pi - i * 1.1)
        c = int(200 - 90 * a)
        d.ellipse([38 + i * 34, 36 - a * 6, 58 + i * 34, 56 - a * 6], fill=(c, c, c))
    return im


def profile_card(kind, pct):
    w, h = 620, 330
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=34, fill=LIME)
    d.rounded_rectangle([14, 14, w - 15, h - 15], radius=26, fill=(22, 26, 24))
    full = pct >= 100
    cx, cy = 90, 100
    if kind == 'player':
        if full:
            d.ellipse([cx - 46, cy - 46, cx + 46, cy + 46], fill=(52, 62, 46), outline=LIME, width=4)
            d.text((cx, cy), 'YN', font=font(XB, 32), fill=LIME, anchor='mm')
        else:
            d.ellipse([cx - 46, cy - 46, cx + 46, cy + 46], outline=(90, 96, 90), width=4)
            d.text((cx, cy), '?', font=font(XB, 40), fill=(120, 126, 120), anchor='mm')
        title, sub = 'YOUR NAME', ('Striker  ·  Step 7  ·  Your area' if full else 'Striker')
    else:
        pts = [(cx - 36, cy - 38), (cx, cy - 46), (cx + 36, cy - 38), (cx + 34, cy + 10), (cx, cy + 46), (cx - 34, cy + 10)]
        if full:
            d.polygon(pts, fill=(52, 62, 46), outline=LIME, width=4)
            d.text((cx, cy), 'EX', font=font(XB, 26), fill=LIME, anchor='mm')
        else:
            d.polygon(pts, outline=(90, 96, 90), width=4)
            d.text((cx, cy), '?', font=font(XB, 40), fill=(120, 126, 120), anchor='mm')
        title, sub = 'EXAMPLE FC', ('Example League  ·  Saturday' if full else 'No league added')
    d.text((160, 62), title, font=font(XB, 36), fill=WHITE)
    d.text((160, 112), sub, font=font(MED, 26), fill=(170, 176, 170))
    d.text((40, 180), 'Profile', font=font(BOLD, 28), fill=WHITE)
    t = f'{pct}%'
    d.text((w - 40, 176), t, font=font(H1, 36), fill=LIME if full else (255, 150, 90), anchor='ra')
    d.rounded_rectangle([40, 228, w - 40, 246], radius=9, fill=(48, 54, 50))
    d.rounded_rectangle([40, 228, 40 + (w - 80) * pct / 100, 246], radius=9, fill=LIME if full else (255, 150, 90))
    if full:
        msg = 'Profile complete'
    else:
        msg = 'Missing: photo, area, clips' if kind == 'player' else 'Missing: badge, ground, fees'
    d.text((40, 270), msg, font=font(SEMI, 26), fill=LIME if full else (255, 150, 90))
    return im


def header(title, sub, initials):
    im = Image.new('RGBA', (W, 330), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 330], fill=(250, 250, 247))
    d.line([0, 329, W, 329], fill=(215, 215, 210), width=2)
    d.text((60, 70), '9:41', font=font(BOLD, 34), fill=INK)
    d.line([60, 230, 84, 206], fill=(40, 110, 220), width=6); d.line([60, 230, 84, 254], fill=(40, 110, 220), width=6)
    d.ellipse([130, 180, 230, 280], fill=(220, 224, 216))
    d.text((180, 230), initials, font=font(XB, 34), fill=INK, anchor='mm')
    d.text((260, 190), title, font=font(XB, 42), fill=INK)
    d.text((260, 246), sub, font=font(MED, 30), fill=GREY)
    return im


def input_bar():
    im = Image.new('RGBA', (W, H - BOTTOM - 40), (250, 250, 247, 255))
    d = ImageDraw.Draw(im)
    d.line([0, 0, W, 0], fill=(215, 215, 210), width=2)
    d.rounded_rectangle([60, 34, W - 170, 116], radius=41, outline=(205, 205, 200), width=3, fill=WHITE)
    d.text((100, 57), 'Message', font=font(MED, 34), fill=(160, 160, 156))
    d.ellipse([W - 140, 34, W - 58, 116], fill=LIME)
    d.polygon([(W - 112, 56), (W - 112, 94), (W - 76, 75)], fill=INK)
    return im


def banner(text):
    w, h = W - 80, 170
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=40, fill=(28, 31, 29, 250))
    d.rounded_rectangle([30, 35, 130, 135], radius=24, fill=LIME)
    d.text((80, 85), 'B', font=font(H1, 62), fill=INK, anchor='mm')
    d.text((160, 40), 'BALLFINDR  ·  now', font=font(BOLD, 26), fill=(170, 176, 170))
    d.text((160, 82), text, font=font(SEMI, 36), fill=WHITE)
    return shadowed(im, alpha=70)


def hook(text):
    f = font(XB, 50)
    d0 = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    tw = d0.textlength(text, font=f)
    im = Image.new('RGBA', (int(tw + 80), 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, 109], radius=24, fill=INK)
    d.text((40, 55), text, font=f, fill=WHITE, anchor='lm')
    return im


S = lambda s: int(s * FPS)
CHATS = [
    dict(t0=0, t1=S(11), header=header('Sunday lads', 'Dan, Kev, You', 'SL'), hook=hook('POV: no club has messaged you'),
         msgs=[(0.5, 'me', 'how has no club messaged me yet', None), (1.7, 'them', 'send us your profile', 'Dan'),
               (2.8, 'card', ('player', 35), None), (4.2, 'them', 'no photo?? no clips??', 'Kev'),
               (5.3, 'them', "you haven't even put your area in", 'Dan'), (6.5, 'them', 'fill it in properly', 'Kev'),
               (7.6, 'card', ('player', 100), None), (9.6, 'them', 'told you', 'Dan')],
         banner=(8.6, 'Example FC invited you to a trial')),
    dict(t0=S(11), t1=S(20.2), header=header('Example FC committee', 'Chairman, Coach, You', 'EX'), hook=hook('POV: your club page is half empty'),
         msgs=[(11.4, 'them', 'why is nobody applying for our vacancy', 'Chairman'), (12.6, 'card', ('club', 40), None),
               (14.0, 'them', 'no badge, no ground, no fees', 'Coach'), (15.1, 'them', "who's signing for that", 'Chairman'),
               (16.3, 'card', ('club', 100), None), (18.4, 'them', 'sorted', 'Coach')],
         banner=(17.4, '3 players are interested in your vacancy')),
]
for c in CHATS:
    c['imgs'] = []
    for (ts, kind, payload, who) in c['msgs']:
        if kind == 'card':
            im = profile_card(*payload)
        else:
            im = text_bubble(payload, kind == 'me', who if kind == 'them' else None)
        c['imgs'].append((S(ts), kind, shadowed(im, alpha=28)))
    c['ban'] = (S(c['banner'][0]), banner(c['banner'][1]))
INPUT = input_bar()


def end_card(n, t0):
    im = Image.new('RGBA', (W, H), BG + (255,))
    e = ease((n - t0) / 12)
    lg = logo_on_light(640)
    im.alpha_composite(lg, ((W - lg.width) // 2, int(560 - 30 * (1 - e))))
    d = ImageDraw.Draw(im)
    d.text((W / 2, 860), 'Max out your profile.', font=font(H1, 92), fill=INK, anchor='mt')
    d.text((W / 2, 990), 'Players and clubs. Free to join.', font=font(SEMI, 46), fill=GREY, anchor='mt')
    a = Image.open(ASSETS + 'as.png').convert('RGBA'); g = Image.open(ASSETS + 'gp.png').convert('RGBA')
    bx = (W - (a.width + 24 + g.width)) // 2
    im.alpha_composite(a, (bx, 1110)); im.alpha_composite(g, (bx + a.width + 24, 1110))
    d.text((W / 2, 1290), 'LINK IN BIO', font=font(XB, 38), fill=INK, anchor='mt')
    if e < 1:
        im = Image.blend(Image.new('RGBA', (W, H), BG + (255,)), im, e)
    return im


def chat_frame(c, n):
    im = Image.new('RGBA', (W, H), BG + (255,))
    shown = [(ts, k, img) for ts, k, img in c['imgs'] if n >= ts]
    # typing indicator before 'them' messages
    typing = None
    for ts, k, img in c['imgs']:
        if k == 'them' and ts - 14 <= n < ts:
            typing = (ts - 14, n)
    gap = 18
    heights = [img[0].height - 2 * img[1] + gap for _, _, img in shown]
    if typing:
        heights.append(92 + gap)
    total = sum(heights)
    avail = BOTTOM - TOP
    target = max(0, total - avail)
    # smooth scroll: approximate previous target
    prev = max(0, sum(heights[:-1]) - avail) if heights else 0
    last_t = (shown[-1][0] if shown else 0) if not typing else typing[0]
    off = prev + (target - prev) * ease((n - last_t) / 8)
    y = TOP - off
    for i, (ts, k, (img, pad)) in enumerate(shown):
        e = ease((n - ts) / 7)
        x = W - 50 - (img.width - 2 * pad) if k in ('me', 'card') else 50
        b = img
        if e < 1:
            s = 0.85 + 0.15 * e
            b = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.BILINEAR)
            a = np.asarray(b).copy(); a[..., 3] = (a[..., 3] * e).astype(np.uint8); b = Image.fromarray(a)
            if k in ('me', 'card'):
                x += int((img.width - b.width))
        im.alpha_composite(b, (int(x - pad), int(y - pad + (1 - e) * 30)))
        y += img.height - 2 * pad + gap
    if typing:
        tb = typing_bubble((n % 18) / 18)
        im.alpha_composite(tb, (50, int(y)))
    im.alpha_composite(INPUT, (0, BOTTOM + 40))
    im.alpha_composite(c['header'], (0, 0))
    # notification banner
    bt, (bimg, bpad) = c['ban']
    if bt <= n < bt + S(2.2):
        k = n - bt
        e = ease(k / 9) if k < S(1.9) else 1 - ease((k - S(1.9)) / 8)
        im.alpha_composite(bimg, (40 - bpad, int(60 - bpad - (1 - e) * 260)))
    # hook pill for first 2.6s of each chat
    k = n - c['t0']
    if k < S(2.6):
        e = ease(k / 8) * (1 - ease((k - S(2.3)) / 8))
        hk = c['hook']
        a = np.asarray(hk).copy(); a[..., 3] = (a[..., 3] * e).astype(np.uint8)
        im.alpha_composite(Image.fromarray(a), ((W - hk.width) // 2, 1240))
    return im


def frame(n):
    if n >= S(20.2):
        return end_card(n, S(20.2))
    c = CHATS[0] if n < CHATS[1]['t0'] else CHATS[1]
    im = chat_frame(c, n)
    # swipe transition into chat 2
    t = CHATS[1]['t0']
    if t - 8 <= n < t:
        e = ease((n - (t - 8)) / 8)
        nxt = chat_frame(CHATS[1], t)
        im2 = Image.new('RGBA', (W, H), BG + (255,))
        im2.alpha_composite(im, (int(-W * e), 0))
        im2.alpha_composite(nxt, (int(W * (1 - e)), 0))
        im = im2
    return im


if __name__ == '__main__':
    if sys.argv[1] == 'x':
        for n in map(int, sys.argv[2:]):
            frame(n).convert('RGB').save(f'/home/claude/social/out/chat_{n}.png')
    else:
        w = Writer(sys.argv[1], W, H, FPS)
        for n in range(N):
            w.write(np.asarray(frame(n).convert('RGB')).astype(np.float32) / 255)
        w.close()

"""Tue video: find a club in seconds (player-facing app demo)."""
import sys
from phone import *

OUT = sys.argv[1]
PREVIEW = [int(x) for x in sys.argv[2:]]
FPS = 30
N = 600
BG = background(W, H)
BODY = to_pm(phone_body())
MASK = screen_mask()
END = end_card()


def headline(l1, l2, y=760, s1=120, s2=170):
    a = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    b = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    f1 = font(H1, s1); f2 = font(H1, s2)
    _, c1 = draw_text(a, l1, f1, WHITE, W / 2, y)
    draw_text(b, l2, f2, GREEN, W / 2, y + c1 + 46)
    return to_pm(a), to_pm(b)


HL1 = headline('NEED A NEW', 'CLUB?', s2=230)
HL2 = headline('FIND ONE', 'IN SECONDS.', s2=150)


def label(txt, step):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    chip(im, W / 2, 300, f'STEP {step}', font(XB, 26), (10, 12, 10), GREEN, pad=(20, 10), anchor='m')
    f = font(H1, 64)
    words = txt.split('\n')
    y = 380
    for wl in words:
        _, ch = draw_text(im, wl, f, WHITE, W / 2, y)
        y += ch + 22
    return to_pm(im)


LABELS = [label('Search your position\n& area', 1), label('See clubs near you,\nmatched to you', 2), label("Tap I'm interested.\nClubs come to you.", 3)]

# ---------- screen content ----------
CX0 = SX + 30
CW = SW - 60


def search_bar(typed):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = SY + 170
    d.text((CX0, y), 'FIND A CLUB', font=font(XB, 22), fill=(130, 138, 130))
    rounded(im, [CX0, y + 44, CX0 + CW, y + 128], 22, (26, 30, 28, 255), CARD_LINE, 2)
    d.ellipse([CX0 + 26, y + 70, CX0 + 52, y + 96], outline=GREEN, width=4)
    d.line([CX0 + 48, y + 92, CX0 + 60, y + 104], fill=GREEN, width=4)
    d.text((CX0 + 78, y + 70), typed if typed else 'Position, level, area…', font=font(SEMI, 30), fill=WHITE if typed else (110, 116, 110))
    return im


def filters(n):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    x = CX0
    y = SY + 330
    items = ['Striker', 'Step 7', 'Sunday', '10 mi']
    for i, t in enumerate(items[:n]):
        bw, _ = chip(im, x, y, t, font(BOLD, 24), (10, 12, 10), GREEN, pad=(18, 10))
        x += bw + 12
    return im


CLUBS = [('EXAMPLE FC', 'Striker wanted', 'Step 7', '2.1 mi', '94% match'),
         ('EXAMPLE TOWN', 'Striker wanted', 'Step 7', '4.8 mi', '88% match'),
         ('EXAMPLE ATHLETIC', 'Forwards wanted', 'Step 7', '7.5 mi', '81% match')]


def card(i, pressed=0.0, invited=False):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    name, role, lvl, dist, match = CLUBS[i]
    y = SY + 410 + i * 232
    h = 210
    rounded(im, [CX0, y, CX0 + CW, y + h], 26, CARD + (255,), CARD_LINE, 2)
    # shield
    sx, sy = CX0 + 26, y + 30
    d.polygon([(sx, sy + 6), (sx + 26, sy), (sx + 52, sy + 6), (sx + 50, sy + 34), (sx + 26, sy + 56), (sx + 2, sy + 34)], outline=GREEN, width=4)
    d.text((CX0 + 100, y + 26), name, font=font(XB, 32), fill=WHITE)
    d.text((CX0 + 100, y + 72), f'{role}  ·  {lvl}  ·  {dist}', font=font(MED, 22), fill=(160, 166, 160))
    chip(im, CX0 + 100, y + 122, match, font(BOLD, 21), (10, 12, 10), GREEN, pad=(14, 8))
    if i == 0:
        bx0, by0 = CX0 + CW - 214, y + 116
        bw, bh = 190, 56
        s = 1 - 0.08 * pressed
        cxm, cym = bx0 + bw / 2, by0 + bh / 2
        box = [cxm - bw / 2 * s, cym - bh / 2 * s, cxm + bw / 2 * s, cym + bh / 2 * s]
        if invited:
            rounded(im, box, 28, (40, 46, 42, 255), GREEN, 2)
            f = font(BOLD, 22); tw = d.textlength('Sent ✓', font=f)
            d.text((cxm - tw / 2, cym - 14), 'Sent ✓', font=f, fill=GREEN)
        else:
            rounded(im, box, 28, GREEN + (255,))
            f = font(XB, 21); t = "I'm interested"; tw = d.textlength(t, font=f)
            d.text((cxm - tw / 2, cym - 13), t, font=f, fill=(10, 12, 10))
    return im


def toast():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = SY + 80
    rounded(im, [CX0 - 8, y, CX0 + CW + 8, y + 118], 28, (36, 40, 38, 250), (70, 78, 72, 255), 2)
    d.rounded_rectangle([CX0 + 16, y + 26, CX0 + 82, y + 92], radius=16, fill=GREEN)
    d.text((CX0 + 36, y + 34), 'B', font=font(H1, 44), fill=(10, 12, 10))
    d.text((CX0 + 100, y + 22), 'BALLFINDR  ·  now', font=font(BOLD, 19), fill=(150, 156, 150))
    d.text((CX0 + 100, y + 50), 'Example FC invited you to a trial', font=font(BOLD, 25), fill=WHITE)
    d.text((CX0 + 100, y + 82), 'Tap to see the details', font=font(MED, 21), fill=(160, 166, 160))
    return to_pm(im)


TYPED = 'Striker · Step 7 · 10 mi'
TOAST = toast()
CARD_CACHE = {}


def card_pm(i, pressed, invited):
    k = (i, round(pressed, 2), invited)
    if k not in CARD_CACHE:
        CARD_CACHE[k] = to_pm(card(i, pressed, invited))
    return CARD_CACHE[k]


def frame(n):
    f = BG.copy()
    # S1 / S2 headlines
    for (a, b), t0, t1 in ((HL1, 0, 70), (HL2, 72, 150)):
        if t0 <= n < t1 + 8:
            ea = ease((n - t0) / 9); eb = ease((n - t0 - 5) / 9)
            eo = ease((n - t1) / 8) if n >= t1 else 0
            if ea > 0:
                f = comp(f, a, ea * (1 - eo), (1 - ea) * 18 + eo * 18)
            if eb > 0:
                f = comp(f, glow(b, 20, 0.5, GREEN), eb * (1 - eo), (1 - eb) * 18 + eo * 18)
                f = comp(f, b, eb * (1 - eo), (1 - eb) * 18 + eo * 18)
    # S3 phone demo 150-480
    if 150 <= n < 492:
        ep = ease((n - 150) / 16)
        eo = ease((n - 474) / 14) if n >= 474 else 0
        dy = (1 - ep) * 500 + eo * 300
        op = 1 - eo
        scr = np.zeros((H, W, 4), np.float32)

        def put(L):
            nonlocal scr
            scr = L + scr * (1 - L[..., 3:4])

        nt = int(np.clip((n - 176) / 2.2, 0, len(TYPED)))
        put(to_pm(search_bar(TYPED[:nt])))
        nf = int(np.clip((n - 232) / 6, 0, 4))
        if nf:
            put(to_pm(filters(nf)))
        for i in range(3):
            e = ease((n - 262 - i * 10) / 12)
            if e > 0:
                pressed = 0.0
                invited = False
                if i == 0 and n >= 392:
                    pressed = max(0, 1 - abs(n - 398) / 6)
                    invited = n >= 400
                L = card_pm(i, pressed, invited)
                L = cv2.warpAffine(L, np.float32([[1, 0, 0], [0, 1, (1 - e) * 60]]), (W, H)) * e
                put(L)
        if n >= 404:
            e = ease((n - 404) / 10)
            L = cv2.warpAffine(TOAST, np.float32([[1, 0, 0], [0, 1, -(1 - e) * 160]]), (W, H)) * e
            put(L)
        scr = scr * MASK
        ph = BODY.copy()
        ph = scr + ph * (1 - scr[..., 3:4])
        f = comp(f, ph, op, eo * 10, dy)
        # tap ring
        if 392 <= n < 410:
            p = (n - 392) / 18
            ring = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            cxr, cyr = CX0 + CW - 119, SY + 410 + 144
            r = 20 + 50 * p
            ImageDraw.Draw(ring).ellipse([cxr - r, cyr - r + dy, cxr + r, cyr + r + dy], outline=WHITE + (int(220 * (1 - p)),), width=5)
            f = comp(f, to_pm(ring))
        # step labels
        for L, t0, t1 in ((LABELS[0], 168, 256), (LABELS[1], 258, 380), (LABELS[2], 382, 474)):
            if t0 <= n < t1 + 8:
                e = ease((n - t0) / 9); eo2 = ease((n - t1) / 8) if n >= t1 else 0
                f = comp(f, L, e * (1 - eo2), (1 - e) * 12 + eo2 * 12, (1 - e) * 20)
    if n >= 486:
        f = draw_end(f, END, 486, n)
    return f


if PREVIEW:
    for n in PREVIEW:
        cv2.imwrite(f'/home/claude/social/out/v1_{n}.png', cv2.cvtColor((np.clip(frame(n), 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
else:
    w = Writer(OUT, W, H, FPS)
    for n in range(N):
        w.write(frame(n))
    w.close()

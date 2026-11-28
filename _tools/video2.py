"""Sun video: for clubs - post a vacancy, get matched players."""
import sys
from phone import *

OUT = sys.argv[1]
PREVIEW = [int(x) for x in sys.argv[2:]]
FPS = 30
N = 600
BG = background(W, H)
BODY = to_pm(phone_body())
MASK = screen_mask()
END = end_card('FREE TO JOIN FOR CLUBS  ·  LINK IN BIO')


def headline(l1, l2, y=760, s1=120, s2=170):
    a = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    b = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    f1 = font(H1, s1); f2 = font(H1, s2)
    _, c1 = draw_text(a, l1, f1, WHITE, W / 2, y)
    draw_text(b, l2, f2, GREEN, W / 2, y + c1 + 46)
    return to_pm(a), to_pm(b)


HL1 = headline('SHORT A STRIKER', 'FOR SUNDAY?', s1=100, s2=128)
HL2 = headline('POST IT ON', 'BALLFINDR.', s2=170)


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


LABELS = [label('Post what you need', 1), label('Players matched on\nposition, level & area', 2), label('Invite them\nto a trial', 3)]

# ---------- screen content ----------
CX0 = SX + 30
CW = SW - 60


def form(step):
    """Vacancy form; step 0..5 reveals fields, 6 = button pressed."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = SY + 170
    d.text((CX0, y), 'POST A VACANCY', font=font(XB, 22), fill=(130, 138, 130))
    rows = [('Position', 'Striker'), ('Level', 'Step 7'), ('Match day', 'Sunday'), ('Area', 'Your area'), ('Trials', 'Available')]
    for i, (k, v) in enumerate(rows):
        yy = y + 48 + i * 96
        rounded(im, [CX0, yy, CX0 + CW, yy + 80], 20, (26, 30, 28, 255), CARD_LINE, 2)
        d.text((CX0 + 26, yy + 26), k, font=font(SEMI, 26), fill=(150, 156, 150))
        if step > i:
            if k == 'Trials':
                tx = CX0 + CW - 100
                d.rounded_rectangle([tx, yy + 22, tx + 72, yy + 58], radius=18, fill=GREEN)
                d.ellipse([tx + 40, yy + 25, tx + 70, yy + 55], fill=(10, 12, 10))
            else:
                chip(im, CX0 + CW - 24 - d.textlength(v, font=font(BOLD, 24)) - 36, yy + 20, v, font(BOLD, 24), (10, 12, 10), GREEN, pad=(18, 9))
    yy = y + 48 + 5 * 96 + 20
    s = 0.94 if step == 6 else 1.0
    bw, bh = CW * s, 84 * s
    cx, cy = CX0 + CW / 2, yy + 42
    col = GREEN if step >= 5 else (60, 66, 62)
    rounded(im, [cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], 26, col + (255,))
    f = font(XB, 30); t = 'Post vacancy'; tw = d.textlength(t, font=f)
    d.text((cx - tw / 2, cy - 18), t, font=f, fill=(10, 12, 10))
    return im


PLAYERS = [('EXAMPLE PLAYER', 'Striker', 'Step 7', '1.8 mi', '96% match'),
           ('EXAMPLE PLAYER', 'Striker / RW', 'Step 7', '3.4 mi', '91% match'),
           ('EXAMPLE PLAYER', 'Striker', 'Step 8', '5.2 mi', '84% match')]


def card(i, pressed=0.0, invited=False):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    name, role, lvl, dist, match = PLAYERS[i]
    y = SY + 300 + i * 232
    h = 210
    rounded(im, [CX0, y, CX0 + CW, y + h], 26, CARD + (255,), CARD_LINE, 2)
    d.ellipse([CX0 + 24, y + 26, CX0 + 82, y + 84], fill=(40, 46, 42), outline=GREEN, width=3)
    d.text((CX0 + 37, y + 40), 'YN', font=font(XB, 24), fill=GREEN)
    d.text((CX0 + 100, y + 26), name, font=font(XB, 30), fill=WHITE)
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
            f = font(BOLD, 22); tw = d.textlength('Invited ✓', font=f)
            d.text((cxm - tw / 2, cym - 14), 'Invited ✓', font=f, fill=GREEN)
        else:
            rounded(im, box, 28, GREEN + (255,))
            f = font(XB, 21); t = 'Invite to trial'; tw = d.textlength(t, font=f)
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
    d.text((CX0 + 100, y + 50), '3 players are interested', font=font(BOLD, 25), fill=WHITE)
    d.text((CX0 + 100, y + 82), 'In your Striker vacancy', font=font(MED, 21), fill=(160, 166, 160))
    return to_pm(im)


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

        if n < 262:
            st = int(np.clip((n - 176) / 12, 0, 5))
            if 246 <= n < 256:
                st = 6
            put(to_pm(form(st)))
        else:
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
        if 300 <= n < 380:
            e = ease((n - 300) / 10) * (1 - ease((n - 370) / 8))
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
            cxr, cyr = CX0 + CW - 119, SY + 300 + 144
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
        cv2.imwrite(f'/home/claude/social/out/v2_{n}.png', cv2.cvtColor((np.clip(frame(n), 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
else:
    w = Writer(OUT, W, H, FPS)
    for n in range(N):
        w.write(frame(n))
    w.close()

"""Monday 7 Dec player carousel, 'level up your player card' look. Navy and gold, generic trading card.
Usage: python3 player_card.py [tall]"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from style_kit import save_jpg
from lib import logo_rgba, ASSETS

TALL = len(sys.argv) > 1 and __name__ == '__main__'
W, H = 1080, (1920 if TALL else 1350)
Y0 = 285 if TALL else 0
OUT = '/home/claude/social/out/'
MS = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/'
NAVY, NAVY2 = (12, 20, 46), (34, 22, 78)
GOLD, GOLD2 = (240, 198, 96), (178, 128, 40)
CREAM = (250, 244, 228)
MUTED = (170, 176, 205)


def M(size, style='Black Italic'):
    italic = 'Italic' in style
    f = ImageFont.truetype(MS + ('Montserrat-Italic[wght].ttf' if italic else 'Montserrat[wght].ttf'), size)
    f.set_variation_by_name(style)
    return f


def bg():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    t = (x / W * 0.4 + y / H * 0.6)
    img = np.array(NAVY, np.float32) * (1 - t[..., None]) + np.array(NAVY2, np.float32) * t[..., None]
    # diagonal light streaks
    for k, (off, wdt, a) in enumerate(((0.15, 60, 14), (0.45, 140, 9), (0.8, 40, 12))):
        dist = np.abs((x - y * 0.55) - W * off * 1.6 + 300) / wdt
        img += np.exp(-dist ** 2)[..., None] * np.array([a, a * 0.9, a * 1.6])
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')


def card(rating, filled, highlight=None, scale=1.0):
    """Generic rounded trading card. filled = set of stat keys completed."""
    w, h = int(460 * scale), int(640 * scale)
    s = scale
    im = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([30, 40, 30 + w, 40 + h], radius=int(36 * s), fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    # gold gradient body
    yy = np.linspace(0, 1, h)[:, None]
    grad = (np.array(GOLD, np.float32) * (1 - yy[..., None] * 0.55) + np.array(GOLD2, np.float32) * (yy[..., None] * 0.55))
    grad = np.repeat(grad, w, axis=1)
    xx = np.linspace(0, 1, w)[None, :]
    shine = np.exp(-((xx - yy * 0.6 - 0.15) / 0.08) ** 2) * 55
    grad = np.clip(grad + shine[..., None], 0, 255)
    body = Image.fromarray(grad.astype(np.uint8)).convert('RGBA')
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=int(36 * s), fill=255)
    im.paste(body, (30, 30), mask)
    d = ImageDraw.Draw(im)
    ox, oy = 30, 30
    d.rounded_rectangle([ox + 14 * s, oy + 14 * s, ox + w - 14 * s, oy + h - 14 * s], radius=int(28 * s), outline=(255, 236, 180), width=max(2, int(3 * s)))
    ink = (40, 28, 8)
    d.text((ox + 40 * s, oy + 34 * s), str(rating), font=M(int(92 * s)), fill=ink)
    d.text((ox + 46 * s, oy + 140 * s), 'ST', font=M(int(40 * s)), fill=ink)
    # photo slot
    px0, py0, px1, py1 = ox + 205 * s, oy + 46 * s, ox + w - 40 * s, oy + 290 * s
    if 'photo' in filled:
        d.rounded_rectangle([px0, py0, px1, py1], radius=int(20 * s), fill=(52, 40, 18))
        cx, cy = (px0 + px1) / 2, py0 + 95 * s
        d.ellipse([cx - 52 * s, cy - 52 * s, cx + 52 * s, cy + 52 * s], fill=(240, 198, 96))
        d.pieslice([cx - 100 * s, py1 - 80 * s, cx + 100 * s, py1 + 120 * s], 180, 360, fill=(240, 198, 96))
    else:
        d.rounded_rectangle([px0, py0, px1, py1], radius=int(20 * s), outline=ink, width=max(2, int(4 * s)))
        d.text(((px0 + px1) / 2, (py0 + py1) / 2), '?', font=M(int(90 * s)), fill=ink, anchor='mm')
    d.text((ox + w / 2, oy + 330 * s), 'YOUR NAME', font=M(int(44 * s)), fill=ink, anchor='mt')
    d.line([ox + 50 * s, oy + 392 * s, ox + w - 50 * s, oy + 392 * s], fill=ink, width=max(1, int(2 * s)))
    stats = [('photo', 'PHO'), ('area', 'ARE'), ('avail', 'AVL'), ('bio', 'BIO'), ('clips', 'CLP'), ('trial', 'TRL')]
    for i, (k, lab) in enumerate(stats):
        col, row = i % 2, i // 2
        x = ox + (70 + col * 190) * s
        y = oy + (416 + row * 62) * s
        done = k in filled
        val = '✓' if done else '–'
        c = ink if done else (120, 96, 50)
        f = M(int(38 * s))
        d.text((x, y), ('99' if done else '--'), font=f, fill=c)
        d.text((x + 70 * s, y + 4 * s), lab, font=M(int(30 * s), 'Bold'), fill=c)
        if highlight and k in highlight:
            d.rounded_rectangle([x - 10 * s, y - 6 * s, x + 160 * s, y + 52 * s], radius=int(12 * s), outline=(255, 255, 255), width=max(2, int(4 * s)))
    return im


def frame_common(label=None, n=None):
    im = bg()
    d = ImageDraw.Draw(im)
    lg = logo_rgba(210)
    im.alpha_composite(lg, (70, 64 + Y0))
    if label:
        t = label if n is None else f'{label}  {n}/4'
        f = M(30, 'ExtraBold')
        tw = d.textlength(t, font=f)
        d.rounded_rectangle([W - 70 - tw - 44, 58 + Y0, W - 70, 118 + Y0], radius=30, fill=GOLD)
        d.text((W - 70 - tw - 22, 72 + Y0), t, font=f, fill=NAVY)
    d.text((70, H - 80), 'Example only', font=M(24, 'SemiBold'), fill=MUTED)
    return im, d


def wrap(d, text, f, maxw):
    out, cur = [], ''
    for w_ in text.split():
        t = (cur + ' ' + w_).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            out.append(cur); cur = w_
    return out + ([cur] if cur else [])


def cover():
    im, d = frame_common('FOR PLAYERS')
    d.text((70, 190 + Y0), 'LEVEL UP', font=M(150), fill=CREAM)
    d.text((70, 350 + Y0), 'YOUR CARD', font=M(150), fill=GOLD)
    d.text((74, 540 + Y0), 'Your BallFindr profile is your player card.', font=M(36, 'SemiBold'), fill=MUTED)
    d.text((74, 590 + Y0), 'Clubs judge it in seconds.', font=M(36, 'SemiBold'), fill=MUTED)
    c = card(61, set(), scale=0.95).rotate(-6, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(c, (W - c.width + 10, 650 + Y0))
    d.text((74, 760 + Y0), 'Rating now', font=M(34, 'Bold'), fill=MUTED)
    d.text((70, 800 + Y0), '61', font=M(170), fill=CREAM)
    d.text((74, 1010 + Y0), 'Swipe to upgrade  →', font=M(40, 'ExtraBold Italic'), fill=GOLD)
    return im


def upgrade(n, title, bullets, rating, filled, new):
    im, d = frame_common('UPGRADE', n)
    ft = M(76)
    y = 170 + Y0
    for ln in wrap(d, title.upper(), ft, W - 140):
        d.text((70, y), ln, font=ft, fill=CREAM); y += 84
    y += 30
    c = card(rating, filled, highlight=new, scale=0.9).rotate(-4, expand=True, resample=Image.BICUBIC)
    cx = W - c.width + 10
    im.alpha_composite(c, (cx, y - 20))
    d.text((70, y + 30), f'+{[0, 9, 8, 8, 8][n]}', font=M(150), fill=GOLD)
    d.text((74, y + 210), 'Rating now', font=M(34, 'Bold'), fill=MUTED)
    d.text((70, y + 252), str(rating), font=M(110), fill=CREAM)
    by = y - 20 + c.height + 10
    fb = M(40, 'SemiBold')
    for b in bullets:
        lines = wrap(d, b, fb, W - 180)
        d.ellipse([72, by + 14, 92, by + 34], fill=GOLD)
        for ln in lines:
            d.text((112, by), ln, font=fb, fill=CREAM); by += 52
        by += 20
    return im


def final():
    im, d = frame_common('FULL PROFILE')
    d.text((70, 170 + Y0), 'MAXED OUT.', font=M(140), fill=GOLD)
    d.text((74, 340 + Y0), 'Clubs see the full picture.', font=M(40, 'SemiBold'), fill=CREAM)
    d.text((74, 394 + Y0), 'Free to join. Link in bio.', font=M(40, 'SemiBold'), fill=MUTED)
    c = card(94, {'photo', 'area', 'avail', 'bio', 'clips', 'trial'}, scale=1.05).rotate(4, expand=True, resample=Image.BICUBIC)
    glow = Image.new('RGBA', im.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gx, gy = W // 2, 470 + Y0 + c.height // 2
    gd.ellipse([gx - 420, gy - 420, gx + 420, gy + 420], fill=GOLD + (60,))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
    im.alpha_composite(c, ((W - c.width) // 2, 470 + Y0))
    return im


if __name__ == '__main__':
    slides = [
        cover(),
        upgrade(1, 'Add a clear photo', ['A recent photo of you, ideally in kit', 'Clubs scroll past a blank profile'], 70, {'photo'}, {'photo'}),
        upgrade(2, 'Area and availability', ['Postcode area, availability and training nights', 'Clubs near you can find you'], 78, {'photo', 'area', 'avail'}, {'area', 'avail'}),
        upgrade(3, 'A short bio, open to trials', ['Two or three lines on how you play', 'Switch on "Open to trials"'], 86, {'photo', 'area', 'avail', 'bio', 'trial'}, {'bio', 'trial'}),
        upgrade(4, 'Photos and clips', ['Up to 4 photos and clips, clips up to 20 seconds', 'Put your best one first'], 94, {'photo', 'area', 'avail', 'bio', 'clips', 'trial'}, {'clips'}),
        final(),
    ]
    for i, s in enumerate(slides, 1):
        save_jpg(s, f'{OUT}player-card-{"tiktok-" if TALL else ""}{i}.jpg')
    print('ok')

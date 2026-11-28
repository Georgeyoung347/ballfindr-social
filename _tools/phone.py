"""Phone mockup + end card shared by the videos."""
import numpy as np
from PIL import Image, ImageDraw
from lib import *

W, H = 1080, 1920
PX, PY, PW, PH = 230, 560, 620, 1200          # phone body
SX, SY, SW, SH = PX + 22, PY + 22, PW - 44, PH - 44   # screen


def phone_body():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([PX, PY, PX + PW, PY + PH], radius=86, fill=(30, 33, 31, 255), outline=(70, 76, 72, 255), width=3)
    d.rounded_rectangle([SX, SY, SX + SW, SY + SH], radius=66, fill=(12, 14, 13, 255))
    # dynamic island
    d.rounded_rectangle([W / 2 - 70, SY + 18, W / 2 + 70, SY + 58], radius=20, fill=(0, 0, 0, 255))
    f = font(SEMI, 24)
    d.text((SX + 50, SY + 24), '9:41', font=f, fill=WHITE)
    # signal / battery
    for i in range(4):
        d.rounded_rectangle([SX + SW - 150 + i * 11, SY + 44 - 6 - i * 5, SX + SW - 142 + i * 11, SY + 44], radius=2, fill=WHITE)
    d.rounded_rectangle([SX + SW - 92, SY + 26, SX + SW - 50, SY + 46], radius=6, outline=WHITE, width=2)
    d.rounded_rectangle([SX + SW - 88, SY + 30, SX + SW - 60, SY + 42], radius=3, fill=WHITE)
    # app header
    logo = logo_rgba(190)
    im.alpha_composite(logo, (int(SX + 34), int(SY + 84)))
    return im


def screen_mask():
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle([SX, SY, SX + SW, SY + SH], radius=66, fill=255)
    return np.asarray(m).astype(np.float32)[..., None] / 255


def clip_to_screen(layer_pm, mask):
    return layer_pm * mask


def end_card(sub='FREE TO JOIN  ·  LINK IN BIO'):
    """Static layers for the end card: logo, tagline, official badges, subline."""
    L1 = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    logo = logo_rgba(820)
    L1.alpha_composite(logo, ((W - logo.width) // 2, 640))
    L2 = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L2)
    f = font(XB, 50)
    a = 'STOP SEARCHING. '
    b = 'START FINDING.'
    wa = d.textlength(a, font=f); wb = d.textlength(b, font=f)
    x = (W - wa - wb) / 2
    off = f.getbbox('H')[1]
    d.text((x, 905 - off), a, font=f, fill=WHITE)
    d.text((x + wa, 905 - off), b, font=f, fill=GREEN)
    L3 = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    as_ = Image.open(ASSETS + 'as.png').convert('RGBA')
    gp = Image.open(ASSETS + 'gp.png').convert('RGBA')
    gap = 24
    bx = (W - (as_.width + gap + gp.width)) // 2
    L3.alpha_composite(as_, (bx, 1020)); L3.alpha_composite(gp, (bx + as_.width + gap, 1020))
    L4 = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw_text(L4, sub, font(BOLD, 34), (205, 208, 204), W / 2, 1210, tracking=2)
    return [to_pm(L1), to_pm(L2), to_pm(L3), to_pm(L4)]


def draw_end(frame, layers, t0, n):
    """Animate the end card starting at frame t0 (current frame n)."""
    starts = [0, 6, 12, 20]
    for L, s in zip(layers, starts):
        e = ease((n - t0 - s) / 10)
        if e <= 0.003:
            continue
        if s == 0:
            frame = comp(frame, glow(L, 26, 0.35, GREEN), e, (1 - e) * 14)
        frame = comp(frame, L, e, (1 - e) * 14, (1 - e) * 24)
    return frame

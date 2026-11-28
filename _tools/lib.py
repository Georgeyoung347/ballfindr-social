"""Small rendering kit for BallFindr social media videos and images."""
import subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

FD = '/usr/share/fonts/opentype/inter/'
GREEN = (181, 242, 42)
WHITE = (243, 245, 241)
GREY = (150, 156, 150)
CARD = (22, 26, 24)
CARD_LINE = (44, 50, 46)
ASSETS = '/home/claude/social/assets/'


def font(name, size):
    return ImageFont.truetype(FD + name, size)


H1 = 'InterDisplay-Black.otf'
BOLD = 'Inter-Bold.otf'
XB = 'Inter-ExtraBold.otf'
SEMI = 'Inter-SemiBold.otf'
MED = 'Inter-Medium.otf'
REG = 'Inter-Regular.otf'


def ease(p):
    p = min(max(p, 0.0), 1.0)
    return 1 - (1 - p) ** 3


def background(W, H, cy=0.42, strength=1.0, seed=0):
    """Near-black background with a soft green glow and a faint teal floor glow."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    cx = W / 2
    r = np.sqrt(((x - cx) / (W * 0.62)) ** 2 + ((y - H * cy) / (H * 0.34)) ** 2)
    g = np.exp(-r ** 2 * 1.6) * strength
    base = np.zeros((H, W, 3), np.float32)
    base[..., 0] = 7 + 28 * g
    base[..., 1] = 9 + 44 * g
    base[..., 2] = 9 + 14 * g
    r2 = np.sqrt(((x - cx) / (W * 0.7)) ** 2 + ((y - H * 1.02) / (H * 0.18)) ** 2)
    t = np.exp(-r2 ** 2 * 2) * 0.8
    base[..., 1] += 10 * t
    base[..., 2] += 9 * t
    vig = 1 - 0.35 * np.clip(np.sqrt(((x - cx) / W) ** 2 + ((y - H / 2) / H) ** 2) * 1.6 - 0.3, 0, 1)
    base *= vig[..., None]
    return base / 255.0


def logo_rgba(width):
    """BallFindr logo with transparency, from the ad's end card."""
    im = np.asarray(Image.open(ASSETS + 'logo_crop.png').convert('RGB')).astype(np.float32)
    mx = im.max(axis=2)
    a = np.clip((mx - 55) / 150.0, 0, 1)
    rgb = np.where(a[..., None] > 0, im, 0)
    out = np.dstack([rgb, a * 255]).astype(np.uint8)
    L = Image.fromarray(out, 'RGBA')
    h = int(L.height * width / L.width)
    return L.resize((width, h), Image.LANCZOS)


class Canvas:
    """Draw RGBA layers with PIL then composite on a float background."""

    def __init__(self, W, H):
        self.W, self.H = W, H

    def layer(self):
        return Image.new('RGBA', (self.W, self.H), (0, 0, 0, 0))


def text_size(d, txt, f, tracking=0):
    w = d.textlength(txt, font=f) + tracking * max(len(txt) - 1, 0)
    bb = f.getbbox('H')
    return w, bb[3] - bb[1], bb[1]


def draw_text(img, txt, f, color, x, y, anchor='mt', tracking=0, alpha=255):
    """Draw text whose cap top is at y. anchor: l/m/r + t."""
    d = ImageDraw.Draw(img)
    w, ch, off = text_size(d, txt, f, tracking)
    if anchor[0] == 'm':
        x = x - w / 2
    elif anchor[0] == 'r':
        x = x - w
    col = tuple(color[:3]) + (alpha,)
    if tracking:
        for c in txt:
            d.text((x, y - off), c, font=f, fill=col)
            x += d.textlength(c, font=f) + tracking
    else:
        d.text((x, y - off), txt, font=f, fill=col)
    return w, ch


def to_pm(img):
    a = np.asarray(img).astype(np.float32) / 255
    a[..., :3] *= a[..., 3:4]
    return a


def comp(base, layer_pm, opacity=1.0, blur=0.0, dy=0.0, scale=1.0, cx=None, cy=None):
    L = layer_pm
    if scale != 1.0:
        H, W = L.shape[:2]
        cx = W / 2 if cx is None else cx
        cy = H / 2 if cy is None else cy
        M = np.float32([[scale, 0, cx * (1 - scale)], [0, scale, cy * (1 - scale)]])
        L = cv2.warpAffine(L, M, (W, H), flags=cv2.INTER_LINEAR)
    if dy:
        M = np.float32([[1, 0, 0], [0, 1, dy]])
        L = cv2.warpAffine(L, M, (L.shape[1], L.shape[0]), flags=cv2.INTER_LINEAR)
    if blur > 0.3:
        L = cv2.GaussianBlur(L, (0, 0), blur)
    if opacity < 1:
        L = L * opacity
    return L[..., :3] + base * (1 - L[..., 3:4])


def glow(layer_pm, sigma, strength, color):
    al = cv2.GaussianBlur(layer_pm[..., 3], (0, 0), sigma) * strength
    g = np.zeros_like(layer_pm)
    g[..., 3] = al
    for i in range(3):
        g[..., i] = al * color[i] / 255
    return g


def rounded(img, box, r, fill, outline=None, width=2):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def chip(img, x, y, txt, f, fg, bg, pad=(18, 10), outline=None, anchor='l'):
    d = ImageDraw.Draw(img)
    w, ch, off = text_size(d, txt, f)
    bw, bh = w + pad[0] * 2, ch + pad[1] * 2
    if anchor == 'm':
        x = x - bw / 2
    d.rounded_rectangle([x, y, x + bw, y + bh], radius=bh / 2, fill=bg, outline=outline, width=2)
    d.text((x + pad[0], y + pad[1] - off), txt, font=f, fill=fg)
    return bw, bh


class Writer:
    def __init__(self, path, W, H, fps=30):
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                                   '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-shortest',
                                   '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
                                   '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', path], stdin=subprocess.PIPE)

    def write(self, f):
        self.p.stdin.write(np.clip(f * 255 + 0.5, 0, 255).astype(np.uint8).tobytes())

    def close(self):
        self.p.stdin.close()
        self.p.wait()

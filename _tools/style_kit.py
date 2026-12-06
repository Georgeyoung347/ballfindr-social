"""Extra looks beyond the dark-and-lime house style: paper, posters, light chat."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from lib import logo_rgba, ASSETS, FD

GF = '/usr/share/fonts/truetype/google-fonts/ofl/'
SERIF_B = GF + 'crimsontext/CrimsonText-Bold.ttf'
SERIF_I = GF + 'crimsontext/CrimsonText-Italic.ttf'
SERIF_BI = GF + 'crimsontext/CrimsonText-BoldItalic.ttf'
ANTON = GF + 'anton/Anton-Regular.ttf'
MONO = '/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf'
MONO_R = '/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf'


def F(path, size):
    if not path.startswith('/'):
        path = FD + path
    return ImageFont.truetype(path, size)


def logo_on_light(width, ink=(20, 24, 22), keep_green=True, green=(70, 120, 10)):
    """Logo recoloured for light backgrounds: white parts become ink, lime becomes a darker green."""
    L = logo_rgba(width)
    a = np.asarray(L).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3:]
    sat = rgb.max(2) - rgb.min(2)
    is_green = (sat > 60)[..., None]
    out = np.where(is_green, np.array(green if keep_green else ink, np.float32), np.array(ink, np.float32))
    return Image.fromarray(np.dstack([out, al]).astype(np.uint8), 'RGBA')


def paper(W, H, base=(242, 235, 221), seed=1):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (H // 4, W // 4)).astype(np.float32)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC)
    fine = rng.normal(0, 1, (H, W)).astype(np.float32)
    img = np.array(base, np.float32)[None, None, :] + n[..., None] * 3.5 + fine[..., None] * 2.2
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = 1 - 0.10 * np.clip(np.sqrt(((x - W / 2) / W) ** 2 + ((y - H / 2) / H) ** 2) * 2 - 0.4, 0, 1)
    img *= vig[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')


def stamp(text, f, color=(196, 52, 40), angle=-12, pad=(28, 14), border=6):
    d0 = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    bb = d0.textbbox((0, 0), text, font=f)
    w, h = bb[2] - bb[0] + pad[0] * 2, bb[3] - bb[1] + pad[1] * 2
    im = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 10 + w, 10 + h], radius=10, outline=color + (235,), width=border)
    d.text((10 + pad[0] - bb[0], 10 + pad[1] - bb[1]), text, font=f, fill=color + (235,))
    # ink wear
    a = np.asarray(im).copy()
    rng = np.random.default_rng(len(text))
    mask = rng.random(a.shape[:2]) < 0.10
    a[..., 3][mask] = (a[..., 3][mask] * 0.35).astype(np.uint8)
    return Image.fromarray(a).rotate(angle, expand=True, resample=Image.BICUBIC)


def save_jpg(img, path):
    img.convert('RGB').save(path, quality=92)

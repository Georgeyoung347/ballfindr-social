"""Quick style previews for George to pick from (Thu video, Sun club carousel)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from player_card import card, M
from lib import logo_rgba
from style_kit import F, ANTON, MONO, logo_on_light

OUT = '/home/claude/social/out/'


def grad(W, H, c1, c2, vertical=True):
    t = np.linspace(0, 1, H if vertical else W)
    t = t[:, None] if vertical else t[None, :]
    a = np.array(c1, np.float32)[None, None] * (1 - t[..., None]) + np.array(c2, np.float32)[None, None] * t[..., None]
    a = np.broadcast_to(a, (H, W, 3))
    return Image.fromarray(a.astype(np.uint8)).convert('RGBA')


# ---------- Thursday video options (9:16 frames) ----------
def video_a():  # Transfer news
    W, H = 1080, 1920
    im = grad(W, H, (24, 24, 28), (8, 8, 10))
    d = ImageDraw.Draw(im)
    for k in range(3):
        d.polygon([(-200 + k * 260, 0), (60 + k * 260, 0), (-400 + k * 260, H), (-660 + k * 260, H)], fill=(40, 14, 18))
    d.rectangle([60, 150, 470, 230], fill=(210, 30, 40))
    d.text((85, 165), 'TRANSFER NEWS', font=M(40, 'Black Italic'), fill='white')
    d.rectangle([480, 150, 600, 230], fill='white')
    d.text((500, 165), 'LIVE', font=M(40, 'Black Italic'), fill=(210, 30, 40))
    c = card(94, {'photo', 'area', 'avail', 'bio', 'clips', 'trial'}, scale=1.05).rotate(-5, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(c, ((W - c.width) // 2, 340))
    d.rectangle([0, 1150, W, 1250], fill=(210, 30, 40))
    d.text((60, 1165), 'HERE WE GO!', font=M(70, 'Black Italic'), fill='white')
    d.rectangle([0, 1250, W, 1440], fill='white')
    d.text((60, 1270), 'Striker completes profile,', font=M(54, 'ExtraBold'), fill=(20, 20, 24))
    d.text((60, 1340), 'Example FC send trial invite', font=M(54, 'ExtraBold'), fill=(20, 20, 24))
    d.rectangle([0, 1460, W, 1520], fill=(250, 210, 40))
    d.text((40, 1470), 'BALLFINDR  ·  FREE TO JOIN  ·  EXAMPLE ONLY  ·  LINK IN BIO  ·  BALLFINDR', font=M(32, 'ExtraBold'), fill=(20, 20, 24))
    return im


def video_b():  # Career-mode menu
    W, H = 1080, 1920
    im = grad(W, H, (6, 60, 70), (10, 14, 40))
    d = ImageDraw.Draw(im)
    d.text((60, 140), 'CAREER MODE', font=M(36, 'ExtraBold'), fill=(120, 230, 220))
    d.text((60, 190), 'SEASON 26/27', font=M(80, 'Black Italic'), fill='white')
    items = [('Find a club', True), ('Complete profile', False), ('Get a trial', False), ('Sign', False)]
    y = 380
    for t, done in items:
        sel = t == 'Complete profile'
        d.rounded_rectangle([60, y, W - 60, y + 130], radius=20, fill=(28, 66, 84) if not sel else (120, 230, 220), outline=None)
        d.text((100, y + 38), t.upper(), font=M(48, 'Black Italic'), fill=(10, 20, 30) if sel else 'white')
        d.text((W - 100, y + 40), 'OBJECTIVE' if sel else ('DONE' if t == 'Find a club' else 'LOCKED'), font=M(32, 'ExtraBold'), fill=(10, 20, 30) if sel else (160, 200, 210), anchor='ra')
        y += 160
    d.text((60, 1050), 'Objective: hit 100% profile', font=M(46, 'Bold'), fill='white')
    d.rounded_rectangle([60, 1130, W - 60, 1170], radius=20, fill=(40, 70, 90))
    d.rounded_rectangle([60, 1130, 60 + (W - 120) * 0.62, 1170], radius=20, fill=(120, 230, 220))
    d.text((W - 60, 1190), '62%', font=M(60, 'Black Italic'), fill='white', anchor='ra')
    d.text((60, 1300), 'XP +250  Photo added', font=M(44, 'ExtraBold Italic'), fill=(250, 210, 60))
    return im


def video_c():  # 60-second countdown
    W, H = 1080, 1920
    im = Image.new('RGBA', (W, H), (255, 80, 40, 255))
    d = ImageDraw.Draw(im)
    d.text((W / 2, 220), 'CAN YOU MAX OUT', font=F(ANTON, 110), fill=(20, 20, 20), anchor='mt')
    d.text((W / 2, 350), 'YOUR PROFILE IN', font=F(ANTON, 110), fill=(20, 20, 20), anchor='mt')
    d.ellipse([190, 560, 890, 1260], outline=(20, 20, 20), width=30)
    d.arc([190, 560, 890, 1260], -90, 140, fill='white', width=30)
    d.text((W / 2, 910), '0:42', font=F(ANTON, 260), fill='white', anchor='mm')
    d.text((W / 2, 1340), 'SECONDS?', font=F(ANTON, 140), fill='white', anchor='mt')
    d.rounded_rectangle([140, 1560, W - 140, 1660], radius=50, fill=(20, 20, 20))
    d.text((W / 2, 1610), 'Photo: done   Area: done   Clips...', font=M(42, 'ExtraBold'), fill='white', anchor='mm')
    return im


# ---------- Sunday carousel options (4:5 covers) ----------
def pitch(W, H):
    im = Image.new('RGBA', (W, H), (30, 120, 60, 255))
    d = ImageDraw.Draw(im)
    for i in range(0, H, 110):
        if (i // 110) % 2:
            d.rectangle([0, i, W, i + 110], fill=(36, 132, 66))
    L = (235, 245, 235)
    d.rectangle([60, 60, W - 60, H - 60], outline=L, width=6)
    d.line([60, H / 2, W - 60, H / 2], fill=L, width=6)
    d.ellipse([W / 2 - 130, H / 2 - 130, W / 2 + 130, H / 2 + 130], outline=L, width=6)
    d.rectangle([W / 2 - 230, H - 60 - 190, W / 2 + 230, H - 60], outline=L, width=6)
    return im, d


def sun_a():  # Team sheet on a pitch
    W, H = 1080, 1350
    im, d = pitch(W, H)
    d.rounded_rectangle([110, 110, W - 110, 330], radius=24, fill=(12, 20, 30, 235))
    d.text((W / 2, 140), 'CLUB PROFILE', font=M(48, 'ExtraBold'), fill=(120, 230, 160), anchor='mt')
    d.text((W / 2, 200), 'TEAM SHEET', font=M(100, 'Black Italic'), fill='white', anchor='mt')
    spots = [(W / 2, 520, 'BADGE'), (300, 760, 'GROUND'), (780, 760, 'TRAINING'), (300, 1000, 'PHOTOS'), (780, 1000, 'FEES'), (W / 2, 1150, 'BIO')]
    for i, (x, y, t) in enumerate(spots):
        filled = i < 2
        d.ellipse([x - 70, y - 70, x + 70, y + 70], fill=(250, 210, 60) if filled else (24, 90, 46), outline='white', width=5)
        if filled:
            d.line([x - 28, y + 2, x - 6, y + 26], fill=(20, 20, 20), width=12); d.line([x - 6, y + 26, x + 32, y - 24], fill=(20, 20, 20), width=12)
        else:
            d.text((x, y), str(i + 1), font=M(60, 'Black Italic'), fill='white', anchor='mm')
        d.rounded_rectangle([x - 110, y + 80, x + 110, y + 130], radius=12, fill=(12, 20, 30, 230))
        d.text((x, y + 105), t, font=M(30, 'ExtraBold'), fill='white', anchor='mm')
    return im


def sun_b():  # LED scoreboard
    W, H = 1080, 1350
    im = Image.new('RGBA', (W, H), (8, 8, 8, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, H, 14):
        for x in range(0, W, 14):
            d.ellipse([x + 3, y + 3, x + 9, y + 9], fill=(26, 22, 12))
    amber = (255, 176, 40)
    d.rectangle([60, 120, W - 60, 140], fill=amber)
    d.text((W / 2, 200), 'CLUB PROFILE', font=F(MONO, 70), fill=amber, anchor='mt')
    d.text((W / 2, 330), 'HALF TIME', font=F(MONO, 120), fill=(255, 255, 255), anchor='mt')
    d.text((200, 560), 'YOU', font=F(MONO, 80), fill=amber, anchor='mt')
    d.text((W - 200, 560), 'THEM', font=F(MONO, 80), fill=amber, anchor='mt')
    d.text((W / 2, 680), '40% - 100%', font=F(MONO, 140), fill='white', anchor='mt')
    d.text((W / 2, 920), 'Other clubs are winning the players.', font=F(MONO, 38), fill=amber, anchor='mt')
    d.text((W / 2, 980), 'Swipe for the second half  >', font=F(MONO, 38), fill='white', anchor='mt')
    d.rectangle([60, H - 160, W - 60, H - 140], fill=amber)
    return im


def sun_c():  # Matchday ticket
    W, H = 1080, 1350
    im = grad(W, H, (255, 220, 60), (255, 160, 40))
    d = ImageDraw.Draw(im)
    tk = Image.new('RGBA', (900, 1050), (0, 0, 0, 0))
    td = ImageDraw.Draw(tk)
    td.rounded_rectangle([0, 0, 899, 1049], radius=40, fill=(18, 30, 80))
    td.line([40, 760, 860, 760], fill=(255, 255, 255, 120), width=4)
    for x in range(40, 860, 40):
        td.line([x, 760, x + 20, 760], fill=(18, 30, 80), width=6)
    td.text((60, 60), 'ADMIT ONE PLAYER', font=M(40, 'ExtraBold'), fill=(255, 210, 60))
    td.text((60, 140), 'YOUR CLUB', font=M(120, 'Black Italic'), fill='white')
    td.text((60, 280), 'PROFILE', font=M(120, 'Black Italic'), fill=(255, 210, 60))
    for i, (k, v) in enumerate((('BADGE', 'Added'), ('GROUND', 'Example Park'), ('MATCH DAY', 'Saturday'), ('FEES', '£5 subs'))):
        td.text((60, 450 + i * 70), k, font=M(36, 'Bold'), fill=(160, 175, 220))
        td.text((840, 450 + i * 70), v, font=M(36, 'ExtraBold'), fill='white', anchor='ra')
    td.text((60, 800), '4 things players check', font=M(50, 'ExtraBold'), fill='white')
    td.text((60, 880), 'before they turn up', font=M(50, 'ExtraBold'), fill='white')
    tk = tk.rotate(-4, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(tk, ((W - tk.width) // 2, (H - tk.height) // 2))
    return im


vids = [video_a(), video_b(), video_c()]
suns = [sun_a(), sun_b(), sun_c()]


def label(im, txt):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, im.width, 60], fill=(255, 255, 255))
    d.text((20, 12), txt, font=M(34, 'ExtraBold'), fill=(0, 0, 0))
    return im


vs = [label(v.resize((480, 853)).convert('RGBA'), t) for v, t in zip(vids, ['A  Transfer news', 'B  Career mode', 'C  60-second challenge'])]
sheet = Image.new('RGB', (480 * 3 + 40, 853), 'white')
for i, v in enumerate(vs):
    sheet.paste(v, (i * 500, 0))
sheet.save(OUT + 'preview-thursday-video.jpg', quality=90)
ss = [label(s.resize((540, 675)).convert('RGBA'), t) for s, t in zip(suns, ['A  Team sheet', 'B  Scoreboard', 'C  Matchday ticket'])]
sheet = Image.new('RGB', (540 * 3 + 40, 675), 'white')
for i, s in enumerate(ss):
    sheet.paste(s, (i * 560, 0))
sheet.save(OUT + 'preview-sunday-carousel.jpg', quality=90)
print('ok')

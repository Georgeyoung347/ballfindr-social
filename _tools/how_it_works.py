"""Carousel: How BallFindr works (example data only)."""
from lib import *

W, H = 1080, 1350
BG = background(W, H, cy=0.38)
OUT = '/home/claude/social/out/'


def save(frame, path):
    cv2.imwrite(path, cv2.cvtColor((np.clip(frame, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])


def small_logo(img, y=70):
    lg = logo_rgba(300)
    img.alpha_composite(lg, ((W - lg.width) // 2, y))


def finish(L, G=None):
    f = BG.copy()
    if G is not None:
        g = to_pm(G); f = comp(f, glow(g, 22, 0.5, GREEN)); f = comp(f, g)
    return comp(f, to_pm(L))


def steps(L, items, y0):
    d = ImageDraw.Draw(L)
    y = y0
    for i, (title, sub) in enumerate(items, 1):
        d.ellipse([110, y, 190, y + 80], fill=GREEN)
        f = font(H1, 44); tw = d.textlength(str(i), font=f)
        d.text((150 - tw / 2, y + 40 - 27), str(i), font=f, fill=(10, 12, 10))
        d.text((220, y + 4 - font(XB, 42).getbbox('H')[1]), title, font=font(XB, 42), fill=WHITE)
        d.text((220, y + 58 - font(MED, 30).getbbox('H')[1]), sub, font=font(MED, 30), fill=(165, 171, 165))
        y += 130
    return y


def card(L, y, name, line, chip_txt, btn, initials=None):
    d = ImageDraw.Draw(L)
    x0, x1 = 110, W - 110
    rounded(L, [x0, y, x1, y + 200], 30, CARD + (255,), CARD_LINE, 2)
    if initials:
        d.ellipse([x0 + 30, y + 30, x0 + 100, y + 100], fill=(40, 46, 42), outline=GREEN, width=3)
        f = font(XB, 26); tw = d.textlength(initials, font=f)
        d.text((x0 + 65 - tw / 2, y + 50), initials, font=f, fill=GREEN)
    else:
        sx, sy = x0 + 38, y + 32
        d.polygon([(sx, sy + 7), (sx + 28, sy), (sx + 56, sy + 7), (sx + 54, sy + 38), (sx + 28, sy + 62), (sx + 2, sy + 38)], outline=GREEN, width=4)
    d.text((x0 + 125, y + 30), name, font=font(XB, 36), fill=WHITE)
    d.text((x0 + 125, y + 80), line, font=font(MED, 27), fill=(160, 166, 160))
    chip(L, x0 + 125, y + 128, chip_txt, font(BOLD, 24), (10, 12, 10), GREEN, pad=(16, 9))
    f = font(XB, 26); bw = d.textlength(btn, font=f) + 56
    bx = x1 - 30 - bw
    rounded(L, [bx, y + 122, bx + bw, y + 178], 28, GREEN + (255,))
    d.text((bx + 28, y + 136), btn, font=f, fill=(10, 12, 10))


def cover():
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); G = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    small_logo(L)
    chip(L, W / 2, 330, 'THE BASICS', font(XB, 30), (10, 12, 10), GREEN, pad=(26, 12), anchor='m')
    y = 440
    for t, tgt, col, s in (('HOW', L, WHITE, 210), ('BALLFINDR', G, GREEN, 170), ('WORKS', L, WHITE, 210)):
        _, ch = draw_text(tgt, t, font(H1, s), col, W / 2, y)
        y += ch + 40
    draw_text(L, 'Players and clubs. One app.  →', font(BOLD, 40), (205, 208, 204), W / 2, 1180)
    return finish(L, G)


def players():
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    small_logo(L)
    chip(L, W / 2, 250, 'FOR PLAYERS', font(XB, 30), (10, 12, 10), GREEN, pad=(26, 12), anchor='m')
    y = steps(L, [('Build your profile', 'Position, level, area and clips'),
                  ('Search clubs near you', 'Filter by level, day and distance'),
                  ("Tap I'm interested", 'Clubs see your profile and reply')], 450)
    card(L, y + 80, 'EXAMPLE FC', 'Step 7  ·  Sunday  ·  2.1 mi', '94% match', "I'm interested")
    draw_text(L, 'Example only', font(MED, 26), (120, 126, 120), W / 2, 1250)
    return finish(L)


def clubs():
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    small_logo(L)
    chip(L, W / 2, 250, 'FOR CLUBS', font(XB, 30), (10, 12, 10), GREEN, pad=(26, 12), anchor='m')
    y = steps(L, [('Post what you need', 'Position, level, match day'),
                  ('See matched players', 'On position, level and area'),
                  ('Invite them to a trial', 'All in one place, no group chats')], 450)
    card(L, y + 80, 'EXAMPLE PLAYER', 'Striker  ·  Step 7  ·  1.8 mi', '96% match', 'Invite to trial', initials='YN')
    draw_text(L, 'Example only', font(MED, 26), (120, 126, 120), W / 2, 1250)
    return finish(L)


def notifications():
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); G = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    small_logo(L)
    _, ch = draw_text(L, 'THEN YOUR', font(H1, 96), WHITE, W / 2, 260)
    draw_text(G, 'PHONE GOES OFF.', font(H1, 96), GREEN, W / 2, 260 + ch + 30)
    items = [('Example FC invited you to a trial', 'Tap to see the details'),
             ('3 players are interested', 'In your striker vacancy'),
             ('New message from Example FC', '"See you Wednesday at 7"')]
    y = 610
    for i, (t, s) in enumerate(items):
        x0 = 100
        rounded(L, [x0, y, W - 100 + i * 0, y + 150], 30, (34, 38, 36, 255), (70, 78, 72, 255), 2)
        d.rounded_rectangle([x0 + 28, y + 35, x0 + 108, y + 115], radius=20, fill=GREEN)
        f = font(H1, 52); tw = d.textlength('B', font=f)
        d.text((x0 + 68 - tw / 2, y + 44), 'B', font=f, fill=(10, 12, 10))
        d.text((x0 + 132, y + 28), 'BALLFINDR  ·  now', font=font(BOLD, 22), fill=(150, 156, 150))
        d.text((x0 + 132, y + 62), t, font=font(BOLD, 31), fill=WHITE)
        d.text((x0 + 132, y + 104), s, font=font(MED, 26), fill=(165, 171, 165))
        y += 180
    draw_text(L, 'Example only', font(MED, 26), (120, 126, 120), W / 2, 1250)
    return finish(L, G)


def cta():
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); G = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lg = logo_rgba(760); L.alpha_composite(lg, ((W - lg.width) // 2, 300))
    draw_text(L, 'Stop searching.', font(H1, 84), WHITE, W / 2, 560)
    draw_text(G, 'START FINDING.', font(H1, 96), GREEN, W / 2, 670)
    draw_text(L, 'Free to join for players and clubs.', font(SEMI, 38), (190, 196, 190), W / 2, 820)
    as_ = Image.open(ASSETS + 'as.png').convert('RGBA'); gp = Image.open(ASSETS + 'gp.png').convert('RGBA')
    gap = 24; bx = (W - (as_.width + gap + gp.width)) // 2
    L.alpha_composite(as_, (bx, 920)); L.alpha_composite(gp, (bx + as_.width + gap, 920))
    draw_text(L, 'LINK IN BIO', font(BOLD, 36), (205, 208, 204), W / 2, 1110, tracking=2)
    return finish(L, G)


for i, s in enumerate([cover(), players(), clubs(), notifications(), cta()], 1):
    save(s, f'{OUT}how-it-works-{i}.jpg')
print('ok')

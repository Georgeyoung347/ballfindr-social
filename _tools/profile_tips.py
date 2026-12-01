"""Carousels: max out your profile (players / clubs). Example data only.
Usage: python3 profile_tips.py player|club"""
import sys
from lib import *

W, H = 1080, 1350
BG = background(W, H, cy=0.38)
OUT = '/home/claude/social/out/'
KIND = sys.argv[1]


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


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def tip_slide(num, total, label, title, bullets, example):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); G = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    small_logo(L)
    chip(L, W / 2, 230, f'{label}  ·  {num}/{total}', font(XB, 28), (10, 12, 10), GREEN, pad=(24, 12), anchor='m')
    draw_text(G, f'0{num}', font(H1, 120), GREEN, 110, 330, anchor='lt')
    ft = font(H1, 64)
    y = 330
    for ln in wrap(d, title, ft, W - 380):
        draw_text(L, ln, ft, WHITE, 330, y + 8, anchor='lt'); y += 76
    y = max(y + 40, 500)
    fb = font(SEMI, 36)
    for b in bullets:
        lines = wrap(d, b, fb, W - 300)
        d.ellipse([118, y + 8, 140, y + 30], fill=GREEN)
        for ln in lines:
            draw_text(L, ln, fb, (225, 229, 224), 170, y + 2, anchor='lt'); y += 50
        y += 22
    example(L, d, max(y + 30, 900))
    draw_text(L, 'Example only', font(MED, 26), (120, 126, 120), W / 2, 1270)
    return finish(L, G)


def ex_box(L, y, h=230):
    rounded(L, [110, y, W - 110, y + h], 30, CARD + (255,), CARD_LINE, 2)


def ex_rows(L, d, y, rows):
    ex_box(L, y, 60 + 62 * len(rows))
    yy = y + 32
    for k, v in rows:
        d.text((150, yy), k, font=font(SEMI, 28), fill=(150, 156, 150))
        if v == '✓':
            d.ellipse([W - 190, yy - 2, W - 150, yy + 38], fill=GREEN)
            d.line([W - 180, yy + 18, W - 172, yy + 27], fill=(10, 12, 10), width=5)
            d.line([W - 172, yy + 27, W - 158, yy + 9], fill=(10, 12, 10), width=5)
        else:
            fv = font(BOLD, 28); tw = d.textlength(v, font=fv)
            d.text((W - 150 - tw, yy), v, font=fv, fill=WHITE)
        yy += 62


def ex_bio(L, d, y, name, text):
    ex_box(L, y, 250)
    d.text((150, y + 30), name, font=font(XB, 30), fill=WHITE)
    yy = y + 82
    for ln in wrap(d, text, font(MED, 28), W - 300):
        d.text((150, yy), ln, font=font(MED, 28), fill=(200, 204, 200)); yy += 40


def ex_media(L, d, y, labels, note):
    tw = (W - 300 - 3 * 20) / 4
    ex_box(L, y, int(tw * 1.25 + 110))
    for i, lab in enumerate(labels):
        x = 150 + i * (tw + 20)
        col = (52, 62, 46) if i == 0 else (40, 46, 42)
        d.rounded_rectangle([x, y + 30, x + tw, y + 30 + tw * 1.25], radius=18, fill=col, outline=GREEN if i == 0 else CARD_LINE, width=3)
        if 'clip' in lab.lower():
            cx, cy = x + tw / 2, y + 30 + tw * 0.62
            d.polygon([(cx - 16, cy - 22), (cx - 16, cy + 22), (cx + 22, cy)], fill=WHITE)
        f = font(BOLD, 20); w = d.textlength(lab, font=f)
        d.text((x + tw / 2 - w / 2, y + 30 + tw * 1.25 - 36), lab, font=f, fill=(210, 214, 210))
    d.text((150, y + 30 + tw * 1.25 + 18), note, font=font(SEMI, 24), fill=(150, 156, 150))


def ex_bar(L, d, y, pct, title, sub):
    ex_box(L, y, 220)
    d.text((150, y + 30), title, font=font(XB, 32), fill=WHITE)
    fp = font(H1, 44); t = f'{pct}%'; tw = d.textlength(t, font=fp)
    d.text((W - 150 - tw, y + 22), t, font=fp, fill=GREEN)
    d.rounded_rectangle([150, y + 100, W - 150, y + 124], radius=12, fill=(40, 46, 42))
    d.rounded_rectangle([150, y + 100, 150 + (W - 300) * pct / 100, y + 124], radius=12, fill=GREEN)
    d.text((150, y + 150), sub, font=font(MED, 26), fill=(160, 166, 160))


def cover(audience, line2):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); G = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    small_logo(L)
    chip(L, W / 2, 330, audience, font(XB, 30), (10, 12, 10), GREEN, pad=(26, 12), anchor='m')
    y = 450
    for t, tgt, col, s in (('MAX OUT', L, WHITE, 190), ('YOUR', L, WHITE, 190), (line2, G, GREEN, 190)):
        f = font(H1, s)
        while ImageDraw.Draw(L).textlength(t, font=f) > W - 140:
            s -= 6; f = font(H1, s)
        _, ch = draw_text(tgt, t, f, col, W / 2, y)
        y += ch + 38
    return L, G


def cta(head, sub):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); G = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lg = logo_rgba(700); L.alpha_composite(lg, ((W - lg.width) // 2, 260))
    fh = font(H1, 84)
    while ImageDraw.Draw(L).textlength(head, font=fh) > W - 140:
        fh = font(H1, fh.size - 4)
    draw_text(L, head, fh, WHITE, W / 2, 520)
    draw_text(G, 'FINISH IT TODAY.', font(H1, 96), GREEN, W / 2, 630)
    for i, ln in enumerate(sub):
        draw_text(L, ln, font(SEMI, 36), (190, 196, 190), W / 2, 790 + i * 52)
    as_ = Image.open(ASSETS + 'as.png').convert('RGBA'); gp = Image.open(ASSETS + 'gp.png').convert('RGBA')
    gap = 24; bx = (W - (as_.width + gap + gp.width)) // 2
    L.alpha_composite(as_, (bx, 960)); L.alpha_composite(gp, (bx + as_.width + gap, 960))
    draw_text(L, 'FREE TO JOIN  ·  LINK IN BIO', font(BOLD, 34), (205, 208, 204), W / 2, 1150, tracking=2)
    return finish(L, G)


if KIND == 'player':
    L, G = cover('FOR PLAYERS', 'PROFILE')
    draw_text(L, '4 things clubs look at first  →', font(BOLD, 40), (205, 208, 204), W / 2, 1180)
    slides = [finish(L, G)]
    T = 4
    slides.append(tip_slide(1, T, 'FOR PLAYERS', 'A clear photo and your football details', [
        'A recent photo of you, ideally in kit. It is the first thing a club sees.',
        'Your main position, current level, preferred level and height.',
        'Add second positions too if you can cover them.'],
        lambda L, d, y: ex_rows(L, d, y, [('Position', 'Striker'), ('Also plays', 'Right wing'), ('Current level', 'Step 7'), ('Height', "5'11")])))
    slides.append(tip_slide(2, T, 'FOR PLAYERS', 'Where you are and when you can play', [
        'Add your postcode area so clubs near you can find you.',
        'Set your availability and the nights you can train.',
        'Turn on "Open to trials" if you are happy to go along.'],
        lambda L, d, y: ex_rows(L, d, y, [('Area', 'Your area'), ('Training', 'Tue, Thu'), ('Available', 'Saturdays'), ('Open to trials', '✓')])))
    slides.append(tip_slide(3, T, 'FOR PLAYERS', 'A short bio and what you are looking for', [
        'Two or three lines: how you play and what you bring.',
        'Say what you want next: Saturday, Sunday or a step up.'],
        lambda L, d, y: ex_bio(L, d, y, 'YOUR NAME', 'Quick, direct striker who loves running in behind. Looking for a Saturday side at Step 7 or 8 with proper training.')))
    slides.append(tip_slide(4, T, 'FOR PLAYERS', 'Photos and clips of you playing', [
        'Add up to 4 photos and clips. Clips can be up to 20 seconds.',
        'Put your best one first. It leads your gallery.'],
        lambda L, d, y: ex_media(L, d, y, ['Best clip', 'Match photo', 'Clip', 'Photo'], 'Your first item is the one clubs see first')))
    slides.append(cta('A full profile gets seen.', ['Your profile shows what is missing.', 'Fill in the gaps and clubs see the full picture.']))
    name = 'player-profile-tips'
else:
    L, G = cover('FOR CLUBS', 'CLUB PROFILE')
    draw_text(L, '4 things players check first  →', font(BOLD, 40), (205, 208, 204), W / 2, 1180)
    slides = [finish(L, G)]
    T = 4
    slides.append(tip_slide(1, T, 'FOR CLUBS', 'Your badge and a proper description', [
        'Add your badge so players recognise you straight away.',
        'Describe the club: your level, your style and the dressing room.'],
        lambda L, d, y: ex_bio(L, d, y, 'EXAMPLE FC', 'Friendly, ambitious Saturday side with a reserves team and a clubhouse open every match day. We play on the front foot.')))
    slides.append(tip_slide(2, T, 'FOR CLUBS', 'League, ground, training and match day', [
        'Your league and level, home ground and its postcode.',
        'Training nights, where you train and your match day.'],
        lambda L, d, y: ex_rows(L, d, y, [('League', 'Example League, Div 1'), ('Home ground', 'Example Park'), ('Training', 'Tue, Thu, 7:30pm'), ('Match day', 'Saturday')])))
    slides.append(tip_slide(3, T, 'FOR CLUBS', 'Photos of your ground, team and training', [
        'Add at least one photo. A home ground, team and training pitch photo is even better.',
        'Players want to see where they would be playing.'],
        lambda L, d, y: ex_media(L, d, y, ['Home ground', 'Team photo', 'Training', 'Kit'], 'Show players what your club looks like')))
    slides.append(tip_slide(4, T, 'FOR CLUBS', 'Be upfront about fees', [
        'Match subs, monthly or yearly fees, or set it to "free" or "ask us".',
        'Extras like facilities, history and achievements help you stand out.'],
        lambda L, d, y: ex_rows(L, d, y, [('Match subs', '£5'), ('Monthly', '£20'), ('Facilities', 'Physio, kit'), ('Founded', '1990')])))
    slides.append(cta('Players check you first.', ['Your club profile shows what is missing.', 'Fill in the gaps and stand out to players.']))
    name = 'club-profile-tips'

for i, s in enumerate(slides, 1):
    save(s, f'{OUT}{name}-{i}.jpg')
print('ok', name, len(slides))

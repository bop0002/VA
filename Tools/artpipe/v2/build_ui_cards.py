"""UI chon nang cap v2: 3 card pixel truot tu duoi len (ref: inbox/TestV2UI/).

Thay ban sach phep cu (da xoa 2026-11-02). Font chot: bo D_retro (Silkscreen Bold + Micro 5).
Card = khung pixel 9-slice ve bang code, mau giay phuong an C (style-bible muc 9):
  vien toi 1px, goc vat, highlight/bong 1px, duong chi trong + hoa van goc.
Icon (Foozle 32px), tieu de, mo ta, NEW! nam tren card (icon = Image, chu = TextMeshPro).

Chay: python Tools/artpipe/v2/build_ui_cards.py
Ra:   export_soft/UI/UpgradeCards/*.png (asset)
      out/ui/cards/ui_cards_sheet.png (xem asset), ui_cards_mock.png (man 1080p), ui_cards_slide.gif (animation)
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
UI = os.path.join(HERE, 'export_soft', 'UI')
EXPORT = os.path.join(UI, 'UpgradeCards')
OUT = os.path.join(HERE, 'out', 'ui', 'cards')
SCALE = 3  # 1 px art = 3 px o 1080p (giong thanh EXP)

# giay phuong an C: toi -> sang
C = {
    'ink': (0x2e, 0x28, 0x36),     # vien ngoai (toi hon ramp 1 nac cho noi tren nen game)
    'shade': (0x4f, 0x48, 0x58),
    'mid': (0x8f, 0x85, 0x90),
    'tan': (0xc2, 0xb4, 0x9a),     # duong chi, hoa van
    'paper': (0xdd, 0xd0, 0xb3),   # nen card
    'light': (0xef, 0xe7, 0xd4),   # highlight
}
VARIANTS = {  # ten -> (mau vien ngoai, mau duong chi)
    'normal': (C['ink'], C['tan']),
    'pressed': ((0xff, 0xff, 0xff), C['mid']),
}

FRAME = 32     # kich thuoc file 9-slice (px art)
BORDER = 10    # border 9-slice moi canh (px art) -> nhap vao Sprite Editor
CHAMFER = 2    # goc vat
INSET = 4      # duong chi cach mep ngoai


def rgba(c, a=255):
    return (*c, a)


def draw_frame(w, h, outline, thread):
    """card kich thuoc w x h px art. Ve truc tiep tung pixel, khong khu rang cua."""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    px = im.load()

    def inside(x, y):  # hinh chu nhat vat goc CHAMFER
        if x < 0 or y < 0 or x >= w or y >= h:
            return False
        dx = min(x, w - 1 - x)
        dy = min(y, h - 1 - y)
        return dx + dy >= CHAMFER

    for y in range(h):
        for x in range(w):
            if not inside(x, y):
                continue
            edge = not (inside(x - 1, y) and inside(x + 1, y) and inside(x, y - 1) and inside(x, y + 1))
            px[x, y] = rgba(outline if edge else C['paper'])
    # highlight tren/trai, bong duoi/phai (ngay trong vien)
    for x in range(CHAMFER, w - CHAMFER):
        px[x, 1] = rgba(C['light'])
        px[x, h - 2] = rgba(C['tan'])
    for y in range(CHAMFER, h - CHAMFER):
        px[1, y] = rgba(C['light'])
        px[w - 2, y] = rgba(C['tan'])

    # duong chi trong, chua khoang hoa van o 4 goc
    k = INSET
    gap = 7  # do dai doan chua o goc cho hoa van
    for x in range(k + gap, w - k - gap):
        px[x, k] = rgba(thread)
        px[x, h - 1 - k] = rgba(thread)
    for y in range(k + gap, h - k - gap):
        px[k, y] = rgba(thread)
        px[w - 1 - k, y] = rgba(thread)

    # hoa van goc (ve 1 goc tren-trai roi lat): chu L 2 nhanh + 1 cham
    orn = [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (0, 1), (0, 2), (0, 3), (0, 4),
           (1, 1), (2, 2),              # nhanh cheo vao trong
           (6, 0), (0, 6)]              # cham noi voi duong chi
    for ox, oy in orn:
        for fx, fy in ((False, False), (True, False), (False, True), (True, True)):
            x = k + ox
            y = k + oy
            if fx:
                x = w - 1 - x
            if fy:
                y = h - 1 - y
            px[x, y] = rgba(thread)
    return im


def up(im, s=SCALE):
    return im.resize((im.width * s, im.height * s), Image.NEAREST)


FONTS = os.path.join(HERE, '..', 'inbox', 'Fonts')  # OFL, tai tu github.com/google/fonts


def font(rel, size):
    return ImageFont.truetype(os.path.join(FONTS, rel), size)


# bo font thu nghiem: (tieu de, mo ta, LEVEL UP) = (file, co px goc). Chu ve tren luoi art roi x3 -> net pixel.
FONT_SETS = {
    'A_grimoire': (('jacquard12/Jacquard12-Regular.ttf', 12), ('micro5/Micro5-Regular.ttf', 10),
                   ('jacquard12/Jacquard12-Regular.ttf', 24)),
    'B_bastarda': (('jacquardabastarda9/JacquardaBastarda9-Regular.ttf', 9), ('micro5/Micro5-Regular.ttf', 10),
                   ('jacquardabastarda9/JacquardaBastarda9-Regular.ttf', 18)),
    'C_toony': (('pixelifysans/PixelifySans[wght].ttf', 16), ('micro5/Micro5-Regular.ttf', 10),
                ('pixelifysans/PixelifySans[wght].ttf', 32)),
    'D_retro': (('silkscreen/Silkscreen-Bold.ttf', 8), ('micro5/Micro5-Regular.ttf', 10),
                ('silkscreen/Silkscreen-Bold.ttf', 16)),
}
CAPS_OK = {'C_toony', 'D_retro'}  # blackletter viet hoa toan bo -> khong doc duoc
RED = (0xb5, 0x43, 0x2f)
GOLD = (0xf2, 0xc2, 0x4a)

# --- card mau cho mock (Unity dung 9-slice nen keo gian duoc) ---
CARD_W, CARD_H = 100, 150   # px art -> 300 x 450 o 1080p
ICON_Y = 18
ICON_SCALE = 2              # icon 32px x2 tren luoi art = 192px o 1080p
TEXT_W = CARD_W - 2 * 10    # vung chu (tru border)
OPTIONS = [
    ('icon_fireball', 'Fireball', 'Shoots a fireball at the nearest enemy', True),
    ('icon_garlick', 'Garlick', 'Damage aura radius +20%', False),
    ('icon_rock', 'Rock', '+1 rock, damage +5', False),
]


def wrap(d, text, f, width):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def compose_card(font_set, icon_name, title, desc, is_new):
    (tf, ts), (bf, bs), _ = FONT_SETS[font_set]
    art = draw_frame(CARD_W, CARD_H, *VARIANTS['normal'])
    icon = up(Image.open(os.path.join(UI, 'Icons', icon_name + '.png')).convert('RGBA'), ICON_SCALE)
    art.alpha_composite(icon, ((CARD_W - icon.width) // 2, ICON_Y))
    d = ImageDraw.Draw(art)
    d.fontmode = '1'  # khong khu rang cua
    cx = CARD_W // 2
    d.text((cx, 92), title, font=font(tf, ts), fill=rgba(C['ink']), anchor='ms')
    bfont = font(bf, bs)
    y = 104
    for line in wrap(d, desc, bfont, TEXT_W):
        d.text((cx, y), line, font=bfont, fill=rgba(C['shade']), anchor='ms')
        y += bs + 1
    if is_new:
        d.text((cx, CARD_H - 10), 'NEW!' if font_set in CAPS_OK else 'New!', font=font(tf, ts), fill=rgba(RED), anchor='ms')
    return up(art)


def level_up_title(font_set):
    """'LEVEL UP!' dung code: chu vang + vien toi 1px + bong 1px (= TMP Outline + Underlay)"""
    rel, size = FONT_SETS[font_set][2]
    f = font(rel, size)
    w, h = 200, size * 2
    art = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    def layer(color, dx, dy):
        m = Image.new('L', (w, h), 0)
        md = ImageDraw.Draw(m)
        md.fontmode = '1'
        md.text((w // 2 + dx, h - size // 2 + dy), 'LEVEL UP!' if font_set in CAPS_OK else 'Level Up!', font=f, fill=255, anchor='ms')
        return Image.new('RGBA', (w, h), rgba(color)), m
    for dx, dy in [(0, 2), (1, 2), (-1, 2)]:  # bong
        c, m = layer(C['ink'], dx, dy); art.paste(c, (0, 0), m)
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1)]:  # vien
        c, m = layer(C['ink'], dx, dy); art.paste(c, (0, 0), m)
    c, m = layer(GOLD, 0, 0); art.paste(c, (0, 0), m)
    return up(art)


def background():
    """nen gia lap 1080p: cu co toi (tong graveyard) + lop dim"""
    bg = Image.new('RGBA', (1920, 1080), (0x3a, 0x34, 0x48, 255))
    rng = np.random.default_rng(3)
    d = ImageDraw.Draw(bg)
    for _ in range(900):
        x, y = rng.integers(0, 1920 // SCALE), rng.integers(0, 1080 // SCALE)
        c = (0x46, 0x40, 0x56) if rng.random() < 0.5 else (0x30, 0x2b, 0x3c)
        d.rectangle([x * SCALE, y * SCALE, x * SCALE + SCALE - 1, y * SCALE + SCALE - 1], fill=c)
    dim = Image.new('RGBA', bg.size, (0, 0, 0, int(255 * 0.55)))
    bg.alpha_composite(dim)
    return bg


SPACING = 360  # khoang cach tam card (px 1080p)
REST_Y = 1080 // 2 - 450 // 2 + 40


def mock_frame(bg, cards, offsets_y, alphas):
    im = bg.copy()
    for i, card in enumerate(cards):
        if alphas[i] <= 0:
            continue
        x = 1920 // 2 + (i - 1) * SPACING - card.width // 2
        y = int(REST_Y + offsets_y[i])
        c = card
        if alphas[i] < 1:
            c = card.copy()
            a = np.array(c)
            a[..., 3] = (a[..., 3] * alphas[i]).astype(np.uint8)
            c = Image.fromarray(a)
        im.alpha_composite(c, (x, y))
    return im


def ease_out_back(t, s=1.4):
    t -= 1
    return 1 + (s + 1) * t ** 3 + s * t ** 2


def main():
    os.makedirs(EXPORT, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)

    # 1. asset 9-slice
    frames = {}
    for name, (outline, thread) in VARIANTS.items():
        f = draw_frame(FRAME, FRAME, outline, thread)
        f.save(os.path.join(EXPORT, f'card_{name}.png'))
        frames[name] = f

    # 2. sheet xem asset (x8) + card keo gian
    sheet = Image.new('RGBA', (len(frames) * (FRAME * 8 + 40) + 40, FRAME * 8 + 80), (0x24, 0x20, 0x2c, 255))
    d = ImageDraw.Draw(sheet)
    for i, (name, f) in enumerate(frames.items()):
        x = 40 + i * (FRAME * 8 + 40)
        sheet.alpha_composite(up(f, 8), (x, 50))
        d.text((x, 15), f'card_{name}.png  {FRAME}x{FRAME}  border {BORDER}', font=ImageFont.truetype('arial.ttf', 16), fill=(230, 230, 230))
        # duong 9-slice
        for b in (BORDER, FRAME - BORDER):
            d.line([(x + b * 8, 50), (x + b * 8, 50 + FRAME * 8)], fill=(255, 80, 200), width=1)
            d.line([(x, 50 + b * 8), (x + FRAME * 8, 50 + b * 8)], fill=(255, 80, 200), width=1)
    sheet.save(os.path.join(OUT, 'ui_cards_sheet.png'))

    # 3. mock tinh moi bo font: nen dim + LEVEL UP (code) + 3 card, card giua hover = nang len (code)
    bg = background()
    mocks = {}
    for fs in FONT_SETS:
        cards = [compose_card(fs, *o) for o in OPTIONS]
        im = mock_frame(bg, cards, [0, -20, 0], [1, 1, 1])
        title = level_up_title(fs)
        im.alpha_composite(title, ((1920 - title.width) // 2, 120))
        ImageDraw.Draw(im).text((20, 20), fs, font=ImageFont.truetype('arial.ttf', 28), fill=(255, 255, 255))
        im.convert('RGB').save(os.path.join(OUT, f'ui_cards_mock_{fs}.png'))
        mocks[fs] = (im, cards, title)
    grid = Image.new('RGB', (1920, 1080))
    for i, (im, _, _) in enumerate(mocks.values()):
        grid.paste(im.convert('RGB').resize((960, 540), Image.LANCZOS), ((i % 2) * 960, (i // 2) * 540))
    grid.save(os.path.join(OUT, 'ui_cards_fonts_compare.png'))

    # 4. gif (bo A): LEVEL UP bat ra, 3 card truot tu duoi len so le 0.07s OutBack 0.35s, roi hover card giua
    _, normal, title = mocks['A_grimoire']
    fps, dur, stagger, travel = 30, 0.35, 0.07, 700
    frames_gif = []
    def with_title(im, k):
        if k > 0:
            t = title.resize((max(1, int(title.width * k)), max(1, int(title.height * k))), Image.NEAREST)
            im.alpha_composite(t, ((1920 - t.width) // 2, 120 + (title.height - t.height) // 2))
        return im
    for f in range(int(fps * 1.0)):
        t = f / fps
        offs, alph = [], []
        for i in range(3):
            u = min(max((t - 0.1 - i * stagger) / dur, 0), 1)
            offs.append((1 - ease_out_back(u)) * travel if u > 0 else travel)
            alph.append(min(u * 2, 1))
        k = ease_out_back(min(t / 0.25, 1)) if t > 0 else 0
        frames_gif.append(with_title(mock_frame(bg, normal, offs, alph), k))
    for f in range(8):
        u = (f + 1) / 8
        frames_gif.append(with_title(mock_frame(bg, normal, [0, -20 * u, 0], [1, 1, 1]), 1))
    frames_gif += [frames_gif[-1]] * 25
    small = [im.convert('RGB').resize((960, 540), Image.NEAREST) for im in frames_gif]
    small[0].save(os.path.join(OUT, 'ui_cards_slide.gif'), save_all=True, append_images=small[1:],
                  duration=int(1000 / fps), loop=0)
    print('ok ->', EXPORT, OUT)


if __name__ == '__main__':
    main()

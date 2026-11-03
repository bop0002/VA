"""Icon vu khi 32x32 cho UI chon nang cap, theo kieu bo icon Foozle (vien trang 1px, sparkle dau cong).

Hien tai: Garlick (aura) 3 phuong an, mau theo palette H_lam_dao_tim cua aura. User chon A (2026-10-26) -> out/ui/icon_garlick.png.
Chay: python Tools/artpipe/v2/build_ui_icons.py [duong_dan_thu_muc_icon_Foozle]
Ra:   out/ui/icon_garlick_{A,B,C}.png + out/ui/ui_icons_compare.png
"""
import os
import sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out', 'ui')
N = 32


def rgb(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


# palette aura H_lam_dao_tim (style-bible muc 4)
DEEP, MID, HI, TOP = rgb('#123070'), rgb('#3282e8'), rgb('#64c8ff'), rgb('#dcf5ff')
DASH, SPARK = rgb('#af73ff'), rgb('#f5ebff')
WHITE = rgb('#ffffff')
# toi cua vien trong (Foozle dung tong toi cung mau ben trong vien trang)
INK = rgb('#0b1a40')
# toi (Garlick B)
G_LIGHT, G_MID, G_SHADE, G_DARK = rgb('#f4eedf'), rgb('#ddd0c4'), rgb('#b4a0b8'), rgb('#7a6488')
G_ROOT = rgb('#a08a6a')

YY, XX = np.mgrid[0:N, 0:N].astype(np.float32) + 0.5


def ell(cx, cy, a, b):
    return ((XX - cx) / a) ** 2 + ((YY - cy) / b) ** 2


def outline(img, color=WHITE):
    """vien 1px (4 huong) quanh moi pixel dac, kieu Foozle"""
    a = img[..., 3] > 0
    grow = np.zeros_like(a)
    grow[1:] |= a[:-1]; grow[:-1] |= a[1:]; grow[:, 1:] |= a[:, :-1]; grow[:, :-1] |= a[:, 1:]
    edge = grow & ~a
    img[edge] = color
    return img


def plus(img, x, y, color, big=True):
    pts = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)] if big else [(0, 0)]
    for dx, dy in pts:
        if 0 <= x + dx < N and 0 <= y + dy < N and img[y + dy, x + dx, 3] == 0:
            img[y + dy, x + dx] = color


def ring_tilted(img, cx, cy, a, b, thick, front_only=None):
    """vong elip nghieng (phoi canh), nua sau toi, nua truoc sang"""
    outer = ell(cx, cy, a, b) <= 1
    inner = ell(cx, cy, a - thick, b - thick * b / a) <= 1
    ring = outer & ~inner
    if front_only is not None:
        ring &= (YY >= cy) if front_only else (YY < cy)
    t = (YY - (cy - b)) / (2 * b)  # 0 tren -> 1 duoi
    for m, c in ((t < 0.3, DEEP), ((t >= 0.3) & (t < 0.55), MID), ((t >= 0.55) & (t < 0.8), HI), (t >= 0.8, TOP)):
        img[ring & m] = c
    # mep trong sang hon 1 bac o nua truoc (vet sang ben trong vong, nhu aura)
    edge_in = ring & (ell(cx, cy, a - thick + 1, b - (thick - 1) * b / a) <= 1) & (YY > cy)
    img[edge_in] = TOP
    return img


def icon_a():
    """A: hai vong aura nghieng long nhau + sparkle"""
    img = np.zeros((N, N, 4), np.uint8)
    ring_tilted(img, 16, 17, 13, 7.5, 3)
    # vong dut tim ben trong
    dash = (ell(16, 17, 8, 4.4) <= 1) & (ell(16, 17, 6.8, 3.4) > 1)
    ang = np.arctan2((YY - 17) / 4.4, (XX - 16) / 8)
    dash &= np.sin(ang * 5) > -0.2
    img[dash] = DASH
    outline(img)
    plus(img, 5, 6, SPARK); plus(img, 26, 5, HI); plus(img, 27, 27, DASH); plus(img, 9, 27, SPARK, big=False)
    return img


def icon_b():
    """B: cu toi o giua, vong aura bao quanh (nua sau sau cu toi, nua truoc de len)"""
    img = np.zeros((N, N, 4), np.uint8)
    ring_tilted(img, 16, 21, 14, 5.5, 2.5, front_only=False)
    # cu toi: than tron + chop nhon
    # co cu toi thon lom (rong tang theo binh phuong) roi phinh tron
    body = (ell(16, 19.5, 8, 6.5) <= 1) | ((YY >= 7) & (YY < 15) & (np.abs(XX - 16) <= ((YY - 7) / 8) ** 2 * 6 + 0.8))
    shade = body & ((XX - 16) * 0.6 + (YY - 19) * 0.8 > 3.5)
    mid = body & ~shade & ((XX - 16) * 0.6 + (YY - 19) * 0.8 > 0)
    img[body] = G_LIGHT
    img[mid] = G_MID
    img[shade] = G_SHADE
    # khia cu toi
    for x0 in (12.5, 19.5):
        seg = body & (np.abs(XX - (x0 + (16 - x0) * (14 - YY).clip(0) / 8)) < 0.6) & (YY > 12) & (YY < 24)
        img[seg] = G_SHADE
    img[body & (YY < 9)] = G_SHADE  # chop
    # re
    for x in (14, 16, 18):
        img[25, x] = G_ROOT
    outline(img, INK)
    ring_tilted(img, 16, 21, 14, 5.5, 2.5, front_only=True)
    outline(img)
    plus(img, 5, 6, SPARK); plus(img, 27, 8, HI); plus(img, 26, 28, DASH, big=False)
    return img


def icon_c():
    """C: nhin tu tren xuong nhu sprite aura: vong dac xanh + vong dut tim + chom sao giua"""
    img = np.zeros((N, N, 4), np.uint8)
    d = np.sqrt((XX - 16) ** 2 + (YY - 16) ** 2)
    ring = (d <= 12.5) & (d > 9.5)
    light = (XX - 16) * -0.7 + (YY - 16) * -0.7  # sang tu tren trai
    img[ring] = MID
    img[ring & (light > 3)] = HI
    img[ring & (light < -4)] = DEEP
    img[ring & (d <= 10.5) & (light > -2)] = TOP
    ang = np.arctan2(YY - 16, XX - 16)
    dash = (d <= 7.2) & (d > 6) & (np.sin(ang * 6) > 0)
    img[dash] = DASH
    outline(img)
    plus(img, 16, 16, SPARK)
    plus(img, 4, 4, SPARK); plus(img, 28, 27, HI)
    return img


def scaled(img, s):
    return Image.fromarray(img).resize((N * s, N * s), Image.NEAREST)


def main():
    os.makedirs(OUT, exist_ok=True)
    icons = {'A': icon_a(), 'B': icon_b(), 'C': icon_c()}
    for k, im in icons.items():
        Image.fromarray(im).save(os.path.join(OUT, f'icon_garlick_{k}.png'))

    # so sanh: icon Foozle (neu co) + 3 phuong an, x6, tren nen medallion xam da
    row = []
    foozle = sys.argv[1] if len(sys.argv) > 1 else None
    if foozle:
        for f in ('icon_fireball_stripped.png', 'icon_rock_stripped.png'):
            p = os.path.join(OUT, f)
            if os.path.exists(p):
                row.append(np.array(Image.open(p).convert('RGBA')))
    row += list(icons.values())
    s, pad = 6, 24
    sheet = Image.new('RGBA', (len(row) * (N * s + pad) + pad, N * s + pad * 2), rgb('#e4d2a7'))
    for i, im in enumerate(row):
        x = pad + i * (N * s + pad)
        bg = Image.new('RGBA', (N * s, N * s), rgb('#3a3842'))
        sheet.paste(bg, (x, pad))
        big = scaled(im, s)
        sheet.paste(big, (x, pad), big)
    sheet.save(os.path.join(OUT, 'ui_icons_compare.png'))
    print('ok', len(row))


if __name__ == '__main__':
    main()

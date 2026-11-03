"""Gom asset UI pixel: gem XP (tu anh gen nen magenta trong inbox/UIUpdgrade), icon vu khi, thanh EXP.
(Card chon nang cap v2 dung build_ui_cards.py.)

Gem: tach nen magenta -> thu ve luoi pixel that. Icon: bo khung Foozle. Thanh EXP: copy tu out/ui.

Chay: python Tools/artpipe/v2/build_ui_assets.py [thu_muc_icon_Foozle]
Ra:   export_soft/UI/ (asset) + out/ui/ui_assets_sheet.png (xem nhanh)
"""
import os
import sys
import shutil
from collections import deque
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'inbox', 'UIUpdgrade')
OUT = os.path.join(HERE, 'export_soft', 'UI')
PREVIEW = os.path.join(HERE, 'out', 'ui')
FOOZLE_DEFAULT = r'D:\Foozle_2DE0001_Pixel_Magic_Effects\Foozle_2DE0001_Pixel_Magic_Effects\Icons'

MAGENTA = np.array([255, 0, 255], np.float32)


def load(name):
    return np.array(Image.open(os.path.join(SRC, name)).convert('RGB'))


def save(rgba, *parts):
    p = os.path.join(OUT, *parts)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    Image.fromarray(rgba).save(p)
    return p


# ---------- tach nen ----------
def key_magenta(rgb):
    """alpha theo do 'magenta' (min(R,B)-G, R~B), roi unmix mau vien: C = a*F + (1-a)*M"""
    f = rgb.astype(np.float32)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    mag = np.minimum(r, b) - g
    bal = np.clip(1 - (np.abs(r - b) - 40) / 80, 0, 1)  # magenta that thi R ~ B
    a = 1 - np.clip((mag - 40) / 160, 0, 1) * bal
    a[a < 0.06] = 0
    safe = np.maximum(a, 1e-3)[..., None]
    fg = np.clip((f - (1 - a[..., None]) * MAGENTA) / safe, 0, 255)
    out = np.dstack([np.where(a[..., None] > 0, fg, 0), a * 255]).astype(np.uint8)
    return out


def keep_components(rgba, min_ratio=0.02, keep_largest_only=False):
    """bo cac manh nho (logo Gemini, hat sang, bui). min_ratio so voi manh lon nhat"""
    solid = (rgba[..., 3] > 128).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(solid, connectivity=8)
    if n <= 1:
        return rgba
    areas = st[1:, cv2.CC_STAT_AREA]
    big = areas.max()
    keep = np.zeros(n, bool)
    if keep_largest_only:
        keep[1 + areas.argmax()] = True
    else:
        keep[1:] = areas >= big * min_ratio
    m = keep[lab]
    # giu ca vien mem (alpha < 128) sat manh duoc giu
    m = cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    out = rgba.copy()
    out[~m] = 0
    return out




# ---------- gem pixel ----------
def grid_size(mask_crop, lo=20, hi=70):
    """kich thuoc khoi pixel gia: thu s, chon s ma cac canh doi mau roi dung luoi nhieu nhat"""
    best = None
    for s in np.arange(lo, hi, 0.25):
        score = 0
        for prof in (mask_crop.sum(0), mask_crop.sum(1)):
            d = np.abs(np.diff(prof.astype(np.int32)))
            idx = np.nonzero(d > 0)[0]
            if len(idx) == 0:
                continue
            ph = (idx - idx[0]) / s
            score += np.mean(np.abs(ph - np.round(ph)) < 0.12)
        if best is None or score > best[0] + 1e-6:
            best = (score, s)
    return best[1]


def build_gems():
    rgb = load('expgemgen.png')
    rgba = keep_components(key_magenta(rgb), min_ratio=0.15)
    solid = (rgba[..., 3] > 128).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(solid, connectivity=8)
    idx = sorted([i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 5000], key=lambda i: st[i, 0])
    names = ['gem_t1', 'gem_t2', 'gem_t3', 'gem_store']
    out = {}
    for name, i in zip(names, idx):
        x, y, w, h = st[i, :4]
        crop = rgb[y:y + h, x:x + w].astype(np.int32)
        m = (lab[y:y + h, x:x + w] == i)
        # do luoi tren anh mau: canh doi mau
        edges = (np.abs(np.diff(crop, axis=1)).sum(-1) > 40)
        s = grid_size(np.pad(edges, ((0, 0), (0, 1))), 20, 70)
        nw, nh = max(1, round(w / s)), max(1, round(h / s))
        sx, sy = w / nw, h / nh
        px = np.zeros((nh, nw, 4), np.uint8)
        for r in range(nh):
            for c in range(nw):
                y0, y1 = int(r * sy + sy * 0.3), int(r * sy + sy * 0.7)
                x0, x1 = int(c * sx + sx * 0.3), int(c * sx + sx * 0.7)
                if m[y0:y1, x0:x1].mean() < 0.5:
                    continue
                px[r, c, :3] = np.median(crop[y0:y1, x0:x1].reshape(-1, 3), axis=0)
                px[r, c, 3] = 255
        out[name] = px
    return out


# ---------- icon ----------
def strip_frame(path):
    im = np.array(Image.open(path).convert('RGBA'))
    h, w = im.shape[:2]
    edge = np.concatenate([im[:2].reshape(-1, 4), im[-2:].reshape(-1, 4), im[:, :2].reshape(-1, 4), im[:, -2:].reshape(-1, 4)])
    frame = {tuple(c) for c in edge}
    seen = np.zeros((h, w), bool)
    q = deque([(y, x) for y in range(h) for x in (0, w - 1)] + [(y, x) for x in range(w) for y in (0, h - 1)])
    while q:
        y, x = q.popleft()
        if seen[y, x] or tuple(im[y, x]) not in frame:
            continue
        seen[y, x] = True
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not seen[ny, nx]:
                q.append((ny, nx))
    im[seen] = 0
    return im


# ---------- xem nhanh ----------
def contact(items, path, cell=360, cols=5):
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new('RGBA', (cols * cell, rows * (cell + 24)), (36, 48, 54, 255))
    from PIL import ImageDraw
    d = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(items):
        img = Image.fromarray(im)
        if max(img.size) <= 64:  # pixel -> phong nguyen lan
            s = max(1, (cell - 40) // max(img.size))
            img = img.resize((img.width * s, img.height * s), Image.NEAREST)
        else:
            img.thumbnail((cell - 20, cell - 20), Image.LANCZOS)
        x, y = (k % cols) * cell, (k // cols) * (cell + 24)
        sheet.paste(img, (x + (cell - img.width) // 2, y + (cell - img.height) // 2), img)
        d.text((x + 6, y + cell + 4), name, fill=(240, 230, 210, 255))
    sheet.save(path)


def main():
    foozle = sys.argv[1] if len(sys.argv) > 1 else FOOZLE_DEFAULT
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PREVIEW, exist_ok=True)
    items = []

    icons = {
        'icon_fireball': strip_frame(os.path.join(foozle, 'Fireball.png')),
        'icon_rock': strip_frame(os.path.join(foozle, 'MagicRocl.png')),
        'icon_garlick': np.array(Image.open(os.path.join(PREVIEW, 'icon_garlick.png')).convert('RGBA')),
    }
    for k, v in icons.items():
        save(v, 'Icons', k + '.png')
        items.append((k, v))

    for k, v in build_gems().items():
        save(v, 'Gems', k + '.png')
        items.append((f'{k} {v.shape[1]}x{v.shape[0]}', v))

    for src, dst in (('xpbar_full_frame_h12.png', 'xpbar_frame.png'), ('xpbar_full_fill_h12.png', 'xpbar_fill.png')):
        p = os.path.join(OUT, 'XpBar', dst)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        shutil.copyfile(os.path.join(PREVIEW, src), p)
        items.append((dst, np.array(Image.open(p).convert('RGBA'))))

    contact(items, os.path.join(PREVIEW, 'ui_assets_sheet.png'))
    for name, im in items:
        print(f'{name:28s} {im.shape[1]}x{im.shape[0]}')


if __name__ == '__main__':
    main()

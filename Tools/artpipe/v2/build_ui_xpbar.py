"""Thanh EXP pixel art (HUD), theo ref inbox/UIUpdgrade/xpbarref.png: thanh bo tron 2 dau,
bo vach chia, bo ngoi sao. Mau: ban goc cua ref + cac ban dam hon (ban nhat da bo).

Ra (out/ui/): xpbar_frame.png (khung + ranh rong), xpbar_fill_<ten>.png (phan day, cung kich thuoc
khung, trong suot ngoai ranh -> Image Filled Horizontal trong Unity), ui_xpbar_preview.png (x4).
Chay: python Tools/artpipe/v2/build_ui_xpbar.py
"""
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out', 'ui')

W, H = 64, 12  # du ngan de 9-slice (border trai/phai = R + 1)
R = H / 2


def rgb(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


OUTLINE = rgb('#2a1c22')   # vien toi am (gan #1e1630 cua game, ngả nau cho hop vang)
TRACK = rgb('#3b2f3a')     # ranh rong
TRACK_HI = rgb('#4a3d48')  # mep duoi ranh sang 1 bac (ranh lom)

# ramp vang: (vien toi trong, highlight, chuyen, giua, bong). Ty le hang lay theo ref:
# vien 1, highlight 1, chuyen 1, giua 2, bong 4, vien 1
GOLDS = {
    '0_goc': ['#3c1a06', '#fbeeaa', '#f6c84d', '#fcb81a', '#ce8304'],   # mau lay tu xpbarref.png
    '1_diu': ['#4a2a12', '#fbecb4', '#f1c766', '#eaac35', '#c3842a'],   # bot gat mot chut
    '2_dam': ['#3e200c', '#f6dc96', '#e8b450', '#da9a2a', '#a8681a'],   # dam, am hon
    '3_dam_hon': ['#341a08', '#efd084', '#dca23e', '#c9861e', '#935614'],
}
# cu (qua nhat, user bo): A #fff3cf #f7df98 #ecc873 #d2a457 #a97e43 / B #fffaf0 #fbecbc ...


def pill(w, h, inset):
    """mask hinh vien thuoc (2 dau tron), thu vao inset px"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    r = h / 2 - inset
    cy = h / 2
    cx = np.clip(xx, h / 2, w - h / 2)
    return (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r + 0.3


def frame():
    img = np.zeros((H, W, 4), np.uint8)
    outer, inner = pill(W, H, 0), pill(W, H, 1)
    img[outer] = OUTLINE
    img[inner] = TRACK
    yy = np.mgrid[0:H, 0:W][0]
    img[inner & (yy == H - 3)] = TRACK_HI
    return img


def fill(ramp):
    c = [rgb(x) for x in ramp]
    img = np.zeros((H, W, 4), np.uint8)
    inner = pill(W, H, 1)
    yy = np.mgrid[0:H, 0:W][0]
    rows = {1: c[0], 2: c[1], 3: c[2], 4: c[3], 5: c[3], 6: c[4], 7: c[4], 8: c[4], 9: c[4], 10: c[0]}
    for y, col in rows.items():
        img[inner & (yy == y)] = col
    return img


def compose(fr, fl, pct):
    out = fr.copy()
    cut = int(round(W * pct))
    m = fl[..., 3] > 0
    m[:, cut:] = False
    out[m] = fl[m]
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    fr = frame()
    Image.fromarray(fr).save(os.path.join(OUT, 'xpbar_frame.png'))
    s, pad = 4, 16
    rows = []
    for name, ramp in GOLDS.items():
        fl = fill(ramp)
        Image.fromarray(fl).save(os.path.join(OUT, f'xpbar_fill_{name}.png'))
        rows.append([compose(fr, fl, p) for p in (0.0, 0.35, 0.7, 1.0)])
    cols = 4
    sheet = Image.new('RGBA', (pad + cols * (W * s + pad), pad + len(rows) * (H * s + pad)), rgb('#243036'))
    for r, row in enumerate(rows):
        for i, im in enumerate(row):
            big = Image.fromarray(im).resize((W * s, H * s), Image.NEAREST)
            sheet.paste(big, (pad + i * (W * s + pad), pad + r * (H * s + pad)), big)
    sheet.save(os.path.join(OUT, 'ui_xpbar_preview.png'))
    build_flat()
    print('ok')


# ---- ban chot: thanh phu kin day man hinh, dau vuong (mau 0_goc) ----
CHOSEN = '0_goc'
FLAT_W = 16  # tile ngang (Image Tiled/Sliced trong Unity), keo full width
# hang ben trong (tu tren xuong) theo chi so mau trong ramp; vien OUTLINE tren + duoi
FLAT_ROWS = {
    12: [0, 1, 2, 3, 3, 4, 4, 4, 4, 0],
    8: [0, 1, 3, 4, 4, 0],
}


def flat_frame(h):
    img = np.zeros((h, FLAT_W, 4), np.uint8)
    img[:] = TRACK
    img[h - 3] = TRACK_HI
    img[0] = OUTLINE
    img[h - 1] = OUTLINE
    return img


def flat_fill(h, ramp):
    c = [rgb(x) for x in ramp]
    img = np.zeros((h, FLAT_W, 4), np.uint8)
    for y, idx in enumerate(FLAT_ROWS[h], start=1):
        img[y] = c[idx]
    return img


def build_flat():
    """thanh day man hinh, ghep thu len mock_scene (480x270 art px phong x3)"""
    scene_path = os.path.join(HERE, 'out', 'mock_scene_3_bong_den.png')
    scene = Image.open(scene_path).convert('RGBA') if os.path.exists(scene_path) else None
    shots = []
    for h in FLAT_ROWS:
        fr, fl = flat_frame(h), flat_fill(h, GOLDS[CHOSEN])
        Image.fromarray(fr).save(os.path.join(OUT, f'xpbar_full_frame_h{h}.png'))
        Image.fromarray(fl).save(os.path.join(OUT, f'xpbar_full_fill_h{h}.png'))
        if scene is None:
            continue
        sw = scene.width // 3
        bar = np.tile(fr, (1, sw // FLAT_W + 1, 1))[:, :sw].copy()
        filled = np.tile(fl, (1, sw // FLAT_W + 1, 1))[:, :sw]
        cut = int(sw * 0.62)
        m = filled[..., 3] > 0
        m[:, cut:] = False
        bar[m] = filled[m]
        big = Image.fromarray(bar).resize((sw * 3, h * 3), Image.NEAREST)
        shot = scene.copy()
        shot.paste(big, (0, shot.height - h * 3), big)
        shots.append(shot)
    if shots:
        sheet = Image.new('RGBA', (shots[0].width, sum(s.height for s in shots) + 12 * (len(shots) - 1)), (0, 0, 0, 255))
        y = 0
        for s in shots:
            sheet.paste(s, (0, y))
            y += s.height + 12
        sheet.save(os.path.join(OUT, 'ui_xpbar_full_mock.png'))


if __name__ == '__main__':
    main()

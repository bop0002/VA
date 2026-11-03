# export_soft/UI: asset UI (chọn nâng cấp, icon, gem XP, thanh EXP)

Toàn bộ là **pixel art** (style-bible mục 9).

- Card chọn nâng cấp: `python Tools/artpipe/v2/build_ui_cards.py`. Xem `UpgradeCards/README.md`.
- Icon, gem, thanh EXP: `python Tools/artpipe/v2/build_ui_assets.py`. Ảnh nguồn ở `Tools/artpipe/inbox/UIUpdgrade/`. Xem nhanh ở `out/ui/ui_assets_sheet.png`.

## Icons/ (pixel 32×32)

`icon_fireball`, `icon_rock` lấy từ bộ Foozle Pixel Magic Effects (**CC0**), đã bỏ khung ô vuông vẽ sẵn. `icon_garlick` là bản A, Claude vẽ bằng code (`build_ui_icons.py`). Gán vào `WeaponData.Icon`.

Import: Filter **Point**, Compression **None**. Trên card phóng x6 (192px ở 1080p).

## Gems/ (pixel, sprite trong game)

| File | Cỡ | Tier (`GemSettings`) |
|---|---|---|
| `gem_t1.png` | 8×12 | MinValue 0, xanh lam |
| `gem_t2.png` | 9×14 | MinValue 5, xanh lục |
| `gem_t3.png` | 10×16 | MinValue 25, đỏ |
| `gem_store.png` | 18×18 | `StoragePrefab`, vàng |

Import: PPU **32**, Point, None, Pivot Center (giống style bible mục 2).

## XpBar/ (pixel, màu gốc theo `xpbarref.png`)

Thanh phủ kín đáy màn hình, cao 12px nghệ thuật.

- `xpbar_frame.png` (16×12): khung và rãnh rỗng. Dùng Image kiểu Tiled, hoặc Sliced với border trái/phải 0.
- `xpbar_fill.png` (16×12): phần đầy. Dùng Image Filled kiểu Horizontal, đặt chồng lên khung.
- Phóng nguyên lần (x3 ở 1080p, tức cao 36px). Filter Point.

Bản bo tròn hai đầu và các bản màu khác nằm ở `out/ui/xpbar_*` (`build_ui_xpbar.py`).

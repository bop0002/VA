# VaClone Style Bible (v2)

> Chốt ngày **2026-10-13**. Thay cho bản v1 (2026-10-10), bản cũ lưu ở `_archive/style-bible-v1-2026-10-10.md`.
> Asset mới phải theo tài liệu này. Muốn đổi hướng thì sửa tài liệu trước, rồi mới sửa asset.

## 0. Trạng thái asset

| Asset | Trạng thái | File dùng trong Unity | Nguồn hoặc cách làm lại |
|---|---|---|---|
| **Player** | ✅ Chốt | `Art/Characters/PlayerV3/` (idle + walk 0..3), `Art/Characters/Animation/` | User sửa tay. **File trong Unity là bản gốc** |
| **Aura (Garlick)** | ✅ Chốt | `Art/Projectiles/aura 2.png` (tĩnh), `Art/Projectiles/AuraRiptile/` (12 frame + `AuraRipple.anim`) | `build_aura_v2.py` (vẽ bằng code), bản `H_lam_dao_tim` |
| **Tilemap Graveyard** | ✅ Chốt | `Art/Tiles/Graveyard/` (sheet, 32 tile, 2 RuleTile, Palette), `Prefabs/Chunks/Graveyard Chunk 1..3` | `graveyard.py` (style **flat**) + `make_unity_graveyard.py` |
| Props Graveyard | Đang dùng (đi kèm tilemap) | `Art/Props/Graveyard/` (17 PNG), `Prefabs/Props/Graveyard/` | `graveyard_props.py` (bản 2: to, mềm, 2 tông) |
| Bóng chân | Đang dùng | `Art/FX/Shadows/` | `mock_scene.py` |
| Zombie, Shooter (ghost) | Đang dùng, **chưa chốt lại** | `Art/Enemies/enemy_zombie_idle2.png`, `enemy_ghost.png` | Zombie gốc từ `build_soft.py` (A_zombie_to), user sửa tay |
| FireBall (homing), Rock (ném thẳng) | Đang dùng, **chưa chốt** | `Art/Projectiles/FireBall/`, `Art/Projectiles/Rock/` (10 frame: 1–5 bay, 6–10 nổ), `Prefabs/Weapon/FireBall/`, `Prefabs/Weapon/Rock/` | Asset free tải về (2026-10-20), thay Knife và Magic Wand |
| Đạn Shooter | Đang dùng tạm | `Art/Projectiles/proj_enemy.png` | `build_fx.py` |
| UI chọn nâng cấp (3 card pixel) | Asset xong, **chưa vào Unity** | `Tools/artpipe/v2/export_soft/UI/UpgradeCards/` | `build_ui_cards.py` (vẽ bằng code, mục 9) |
| Icon vũ khí, gem XP, thanh EXP | Asset xong, **chưa vào Unity** | `export_soft/UI/Icons/`, `Gems/`, `XpBar/` | Foozle (CC0) + `build_ui_icons.py`, gen + `build_ui_assets.py`, `build_ui_xpbar.py` |

Đường dẫn Unity tính từ `Assets/_Game/`. Script nằm ở `Tools/artpipe/v2/`.

## 1. Tham chiếu

| Ref | Lấy gì |
|---|---|
| `Tools/ArtRef/refmainchac.png` | **Phong cách nhân vật:** chibi mềm, khối tròn, ít chi tiết |
| `Tools/ArtRef/conceptref.jpg` | **Phong cách map:** nghĩa địa đêm, mảng màu phẳng, rêu tối, đất tím, mép tile không viền |
| `Tools/ArtRef/Screenshot ...png` (Skul) | Chỉ lấy độ "nhộn" và sự đa dạng của quái. Không sao chép |

## 2. Quy tắc chung

- **PPU 32** cho mọi sprite, 1 tile = 32×32px = 1 unit.
  - Import: Filter **Point**, Compression **None**.
  - Mọi sprite phải dùng cùng PPU thì pixel mới đều nhau.
- **Pivot:**
  - Nhân vật, quái, projectile, aura: **Center**.
  - Props: **Bottom** (alignment 7).
  - Bóng: **Center**.
- **Khung nhân vật và quái là 48×48.**
  - Player cao khoảng 40px (bbox 33×40).
  - Zombie được phóng lên khoảng 37px, đứng cùng đường chân với player.
- **Góc nhìn:**
  - Nhân vật nhìn 3/4 chính diện, quay phải. Hướng trái dùng `flipX`.
  - Map nhìn top-down, lưới vuông. Props vẽ 3/4 chính diện, không vẽ isometric.
- **Hòa nhập nhân vật vào map:**
  - Không đổi màu sprite nhân vật. Bản gốc được user chọn sau khi so với bản làm phẳng và tô lại bóng.
  - Thay vào đó dùng **bóng chân** cộng **ánh sáng URP Light 2D** (mục 7).

## 3. Player (đã chốt)

- Phong cách chibi mềm theo `refmainchac.png`:
  - Mũ trùm tím (`#403459 / #4e4168 / #5e527a`), mặt da `#f7caa4`, tóc mái thẳng `#8a535a`, áo choàng đỏ sẫm `#833358`.
  - Viền gần đen.
- **Mặt:** mắt là chấm tròn 2×2, không lông mi, có miệng nhỏ. Hai tay khép sát thân.
- **Animation:**
  - Walk có 4 frame: nhấc chân trái, nhún, nhấc chân phải, nhún.
  - Chóp mũ đung đưa trễ nhịp 1px.
  - `PlayerWalk.anim` chạy 8 fps, có loop. `PlayerIdle.anim` có 1 frame.
- **File gốc là `Assets/_Game/Art/Characters/PlayerV3/`, vì user đã sửa tay cả 5 frame.**
  - `Tools/artpipe/v2/export_soft/player_v3/` là bản sao.
  - `player_v3.py` mặc định chỉ vẽ preview. Thêm `--regen-walk` mới sinh lại walk, và sẽ **ghi đè** walk đã sửa tay.

## 4. Aura Garlick (đã chốt)

- **Vẽ bằng code**, không lấy từ ảnh Gemini. Ảnh Gemini thu nhỏ xuống 64px thì vòng bị đứt, mỏng và nhòe màu.
- **Kích thước 64×64:** đường kính 2 unit ở PPU 32, khớp `_baseRadius = 1` của `AuraProjectile`.
- **Thiết kế:**
  - Vòng đồng tâm, xen kẽ hai kiểu:
    - **vòng đặc** dày 2px màu xanh dương: mép ngoài sáng, mép trong đậm;
    - **vòng đứt** mảnh 1px màu tím, có chấm lấp lánh.
  - Phía trong mỗi vòng có một vệt mờ.
  - Viền ngoài mảnh đứng yên, đánh dấu đúng bán kính gây sát thương.
- **Palette H_lam_dao_tim:**

| Vai trò | Màu |
|---|---|
| deep | `#123070` |
| mid | `#3282e8` |
| hi | `#64c8ff` |
| top | `#dcf5ff` |
| vòng đứt | `#af73ff` |
| lấp lánh | `#f5ebff` |

- **Lõi giữa rỗng** (bán kính < 5px), để không phủ màu lên nhân vật. Đây là yêu cầu của user.
- **Animation:** 12 frame, vòng lan ra từ lõi tới mép, lặp liền mạch.
  - `AuraRipple.anim` đang chạy 12 fps.
  - Sprite tĩnh là frame 4.
- Dựng lại: `python Tools/artpipe/v2/build_aura_v2.py blue`. Script tự đặt bản H làm file chính và cho các bản màu khác vào `_archive`.
- Đã thử rồi bỏ (trong `_archive`): tách từ ảnh Gemini, bản toon 6 frame có viền mực, các phối màu A–I khác.

## 5. Tilemap Graveyard (đã chốt)

- **Style flat** theo `conceptref.jpg`:
  - Mảng màu phẳng, mép đất không có viền.
  - Lá cỏ tối (G1) rìa sang đất, đất sát mép tối hơn một bậc.
  - Mảng chi tiết là khối liền, không rải hạt nhiễu.
  - Bài học: concept là mảng phẳng; tile càng chi tiết càng lệch khỏi chất toon.
- **Palette** (`graveyard.py`):

| Ramp | Màu (tối → sáng) |
|---|---|
| Cỏ G | `#243036 #33444a #3f5250 #4b6058 #5e7662 #768f6c` |
| Đất tím P | `#251c30 #33263f #3f2d49 #4a3450 #58405d #674f69` |
| Đá S | `#2a2834 #4a4a56 #6b6c74 #8c8d92` |
| Xương | `#5d5a58 #a9a294 #d8d0bc` |
| Nấm phát sáng | `#3d6e73 #6fb7b0 #b8f0dc` |
| Lá khô | `#4a3530 #6b4a35 #8a6a45` |
| Hoa | `#7a6a9a #b8a8d8 #e8e0f0` |

- **Sheet 8×4 ô** (256×128), cùng thứ tự với Meadow. Ô đánh số trái → phải, trên → dưới, từ 0 đến 31.
  - Đường: 0 NW, 1 N, 2 NE, 8 W, 9 C, 10 E, 16 SW, 17 S, 18 SE. Hướng ghi là phía có cỏ.
  - Góc trong: 3, 4, 11, 12. Biến thể đường: 19, 20.
  - Cỏ trơn: 5. Biến thể cỏ: 13, 21, 6, 7, 14, 15, 22, 23, 24..31.
  - Đường rộng tối thiểu 2 ô.
- **Trong Unity:**
  - RuleTile `Graveyard Path` và `Graveyard Grass`.
  - `Graveyard Palette.prefab`.
  - Chunk `Graveyard Chunk 1/2/3` (seed 51, 67, 83) đang được `MapController.chunkPrefabs` dùng.
- **Props bản 2:** 17 cái, khối to (x1.35), 2 tông, viền `#15111f`.
  - Gồm: mộ tròn, mộ cao, mộ vỡ, thập giá đá, thập giá gỗ, rào (32px nối được), cột rào, đuốc 3 frame, đèn lồng, cây chết, cây mặt quỷ, bụi khô, đá to, đá nhỏ, đống sọ.
  - Prefab: tag `Prop`, sorting layer `Props`, `SpriteSortPoint` Pivot, `BoxCollider2D` ở chân. Bụi và đống sọ không có collider.
- Meadow (bản cũ) vẫn còn ở `Art/Tiles/Meadow`, chunk của nó ở `Prefabs/_Archive`.

## 6. Projectile (chưa chốt, trừ aura)

- Tất cả quay sang **PHẢI**. Unity dùng `transform.right` làm hướng bay.

| Projectile | Kích thước | Ghi chú |
|---|---|---|
| `FireBall/001–010` | 64×64 mỗi frame | Vũ khí FireBall (`FireBallWeapon`, đạn `HomingProjectile`). Frame 1–5 bay (loop), 6–10 nổ |
| `Rock/001–010` | 64×64 mỗi frame | Vũ khí Rock (`RockWeapon`, đạn `MovingProjectile`, có SideJitter). Frame 1–5 bay, 6–10 vỡ |
| `proj_enemy` | 18×12 | Đạn Shooter |
| `proj_iceshard(_b)`, `proj_wand` | | Không dùng nữa (Knife/Magic Wand cũ) |

- FireBall và Rock là asset free tải về, không theo palette của game. Import: Single, Point, PPU 32, không nén.
- Cấu trúc prefab: object gốc chứa script đạn (hitbox chỉnh bằng `_halfSize` + `_offset`). Object con `Visual` chứa SpriteRenderer và Animator.
- FX nổ là prefab riêng (`FireBallHit`, `RockHit`) có `PooledFx`. `Visual` của FX phải cùng vị trí và scale với `Visual` của đạn để vụ nổ nằm đúng chỗ.
- `proj_enemy` lấy từ ảnh Gemini bằng `build_fx.py`.
- **FireBall và Rock: đang test, chưa chốt.** Khi chốt thì cập nhật mục 0.

## 7. Ánh sáng và bóng (khuyến nghị)

- **Bóng chân:** sprite elip 2 bậc, màu P0, alpha 95/170.
  - Ba cỡ: `shadow_small` 22×7, `shadow_player` 26×8, `shadow_big` 40×10.
  - Gắn làm con của Player, Zombie, Shooter, cùng sorting layer, order −1.
- **URP Light 2D:**

| Đèn | Loại | Màu | Cường độ | Bán kính |
|---|---|---|---|---|
| Global | Global Light 2D | `#D6E6FF` | 0.6 | |
| Đuốc | Spot Light 2D 360°, đặt ở y ≈ 1.1 | `#FF9A48` | 1 | 3 |
| Đèn lồng | Spot Light 2D 360° | `#FFC070` | | 2.2 |
| Quanh player | Spot Light 2D 360° | `#FFF0DC` | 0.5 | 2.5 |

  - Lửa và mắt dùng `Sprite-Unlit-Default` để không bị tối đi.
- **Đuốc:** `torch_0..2` chạy 8 fps, có loop. Có thể thêm hiệu ứng cường độ đèn chập chờn.
- Ảnh minh họa: `Tools/artpipe/v2/out/mock_scene_compare.png` (gốc / có bóng / có bóng + đèn).

## 8. Quy trình

1. Nhân vật và quái mới: gen bằng Gemini theo `Tools/artpipe/v2/prompts/prompts_v2.txt`. Claude tách ảnh bằng `extract_soft.py` / `build_soft.py`. Walk dựng bằng code, không gen.
2. Tile, props, FX hình học (aura, vòng, bóng): Claude vẽ bằng code.
3. Claude đưa ra nhiều bản để user chọn, rồi chỉnh dần theo bản được chọn.
4. Chỉ ghi vào `Assets/` khi user yêu cầu. Còn lại user tự đưa vào Unity.
5. Khi user sửa tay một file, **file đó trở thành bản gốc**. Script phải đọc lại file đó, không được ghi đè.

## 9. UI (chốt 2026-11-02, thay bản sách phép 2026-10-26)

Toàn bộ UI là **pixel art**, lưới x3: 1 px art = 3 px ở 1080p, giống sprite trong game. Game dùng toàn tiếng Anh không dấu.

- **Màn chọn nâng cấp:** 3 card giấy pixel trượt từ dưới lên, nền tối mờ. Ref: `inbox/TestV2UI/`.
  - Khung card 9-slice vẽ bằng code (`build_ui_cards.py`): viền tối 1px, góc vát, highlight/bóng 1px, đường chỉ trong và hoa văn góc.
  - Màu giấy **phương án C**: ramp `#4f4858 #8f8590 #c2b49a #ddd0b3 #efe7d4`, viền `#2e2836`.
  - Trên card: icon, tiêu đề, mô tả, chữ NEW! màu đỏ son `#b5432f`.
  - Hover, chữ "LEVEL UP!" (TMP trắng) và nền mờ đều làm bằng code, không có ảnh.
  - Cách tránh "nhìn AI": không glow neon, không gradient mượt, không vẽ tay chi tiết.
- **Font** (SIL OFL, `inbox/Fonts/`): Silkscreen Bold cho tiêu đề và NEW! (8px), "LEVEL UP!" (16px); Micro 5 cho mô tả (10px). Chỉ dùng đúng cỡ gốc hoặc bội số nguyên của cỡ đó.
- **Icon vũ khí:** bộ Foozle 32×32 (CC0, viền trắng, sparkle dấu cộng). Trên card phóng x2 theo lưới art. Icon mới vẽ cùng kiểu Foozle.
- **Gem XP:** 4 tier xanh lam / xanh lục / đỏ / vàng (gem tích trữ), viền tối cùng màu, highlight trắng.
- **Thanh EXP:** màu vàng gốc của `xpbarref.png`, không vạch chia, không ngôi sao. Phủ kín đáy màn hình, cao 12px.

**Animation màn chọn** (code, chạy unscaled time vì game đang pause):
1. Nền mờ hiện dần, chữ LEVEL UP bật ra.
2. 3 card trượt từ dưới lên, lệch nhau 0.07s, OutBack.
3. Hover nhấc card lên. Khi chọn: viền chớp trắng, cả 3 card trượt xuống.

Chi tiết import và Unity xem `Tools/artpipe/v2/export_soft/UI/UpgradeCards/README.md`.

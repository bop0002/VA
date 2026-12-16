# Checklist dựng màn chọn nâng cấp (3 card) trong Unity

Code đã có sẵn: `UpgradeCardsView`, `UpgradeCardView`, và `GameBootstrap` (ô `Upgrade Cards View`). Spec ở `Docs/superpowers/specs/2026-11-02-upgrade-cards-ui-design.md`.

Làm lần lượt từng bước. Mỗi bước có phần **Vì sao** để vừa làm vừa hiểu.

---

## 1. Đưa asset vào project

1. Tạo thư mục `Assets/_Game/Art/UI/UpgradeCards/` và `Assets/_Game/Art/UI/Fonts/`.
2. Copy `card_normal.png` và `card_pressed.png` từ `Tools/artpipe/v2/export_soft/UI/UpgradeCards/` vào `Art/UI/UpgradeCards/`.
3. Copy font vào `Art/UI/Fonts/`, nhớ copy kèm `OFL.txt` (giấy phép yêu cầu đi kèm):
   - `Tools/artpipe/inbox/Fonts/silkscreen/Silkscreen-Bold.ttf`
   - `Tools/artpipe/inbox/Fonts/micro5/Micro5-Regular.ttf`
4. Nếu chưa có icon vũ khí trong Assets: copy `export_soft/UI/Icons/*.png` vào `Art/UI/Icons/` rồi gán vào `WeaponData.Icon` của từng vũ khí.

## 2. Import sprite card (9-slice)

Chọn cả 2 file card (và các icon) rồi đặt trong Inspector:
- Texture Type **Sprite (2D and UI)**
- Filter Mode **Point (no filter)**
- Compression **None**
- Bấm **Apply**.

Mở **Sprite Editor** cho từng card. Ở ô **Border** nhập L=10, R=10, T=10, B=10, rồi Apply.

> **Vì sao:**
> - *Point* giữ pixel vuông sắc. Bilinear sẽ làm nhòe.
> - *Border* chia ảnh 32×32 thành 9 ô. Khi kéo to card, 4 góc giữ nguyên, các cạnh và phần giữa thì giãn ra. Nhờ vậy một ảnh nhỏ dùng được cho card cỡ bất kỳ.

## 3. Tạo font asset cho TextMeshPro

Mở **Window → TextMeshPro → Font Asset Creator**. Tạo lần lượt 2 font:

| Source Font | Sampling Point Size | Padding | Render Mode | Character Set |
|---|---|---|---|---|
| Silkscreen-Bold | Custom **24** | 2 | **RASTER_HINTED** | ASCII |
| Micro5-Regular | Custom **30** | 2 | **RASTER_HINTED** | ASCII |

Atlas Resolution 256×256 là đủ. Bấm **Generate Font Atlas**, rồi **Save** vào `Art/UI/Fonts/`.

Kiểm tra lại:
- Chọn font asset vừa lưu. Material phải dùng shader **TextMeshPro/Bitmap**.
- Mở atlas texture (asset con), Filter Mode phải là **Point**. Nếu không phải thì sửa lại.

> **Vì sao:**
> - Kiểu mặc định SDF vẽ chữ bằng "trường khoảng cách" nên cạnh chữ mềm. Kiểu *Raster* chụp đúng từng pixel của glyph.
> - Sampling = cỡ gốc × 3 (Silkscreen gốc 8, Micro 5 gốc 10), khớp với lưới x3 của game.
> - Khi dùng, đặt Font Size bằng đúng Sampling Size hoặc bội số nguyên của nó. Cỡ lẻ sẽ làm vỡ nét.

## 4. Canvas và EventSystem

Nếu scene `GameScene` chưa có Canvas:
1. Chuột phải Hierarchy → **UI → Canvas**. Unity tự tạo kèm **EventSystem**, giữ nguyên nó.
2. Đặt tên `UpgradeCanvas`. Cấu hình:
   - Canvas: Render Mode **Screen Space - Overlay**, **Sort Order 10** (nằm trên thanh EXP và UI khác).
   - Canvas Scaler: **Scale With Screen Size**, Reference **1920×1080**, Match **0.5**.

> **Vì sao:**
> - Thiếu EventSystem thì không nhận được click và hover.
> - Reference 1920×1080 giúp các số px trong doc (card 300×450, card cách nhau 360…) đúng ở mọi độ phân giải.

## 5. Dựng cây object

```
UpgradeCanvas            (Canvas + UpgradeCardsView)   ← luôn bật
└─ Root                  (RectTransform full màn + CanvasGroup)
   ├─ Dim                (Image)
   ├─ Title              (TextMeshPro - Text UI) "LEVEL UP!"
   └─ CardRow            (RectTransform rỗng, ở giữa màn)
      ├─ Card0           (prefab UpgradeCard)
      ├─ Card1
      └─ Card2
```

1. **Root**: Create Empty trong Canvas. Ở Anchor Presets giữ **Alt** và chọn ô *stretch-stretch* để phủ full màn. Add Component **Canvas Group**.
2. **Dim**: UI → Image.
   - Stretch full màn, Color đen (alpha để bao nhiêu cũng được, code sẽ tự chỉnh).
   - **Raycast Target bật**, để chặn click xuống game và để click nền thì tua animation.
3. **Title**: UI → Text - TextMeshPro.
   - Text `LEVEL UP!`, Font Silkscreen-Bold, Font Size **48** (= 24 × 2), màu trắng, căn giữa.
   - Anchor top-center, Pos Y khoảng −200, Width 800, Height 80.
   - **Raycast Target tắt.**
4. **CardRow**: Create Empty, anchor middle-center, Pos (0, 0).

> **Vì sao script nằm trên UpgradeCanvas mà không nằm trên Root:** Root bị tắt khi màn ẩn. Script trên object bị tắt sẽ không chạy, không nhận event. Vì vậy script phải nằm trên object luôn bật, và nó bật/tắt Root khi cần.

## 6. Prefab card

Dựng một card trong CardRow rồi kéo vào `Assets/_Game/Prefabs/UI/` để thành prefab `UpgradeCard`:

```
UpgradeCard   (Image khung + CanvasGroup + UpgradeCardView)   300×450, pivot giữa
├─ Icon       (Image)
├─ Title      (TMP)
├─ Description(TMP)
└─ New        (TMP "NEW!")
```

1. **UpgradeCard** (UI → Image):
   - Width 300, Height 450, Source Image `card_normal`.
   - Image Type **Sliced**, **Pixels Per Unit Multiplier 0.333**.
   - **Raycast Target bật.**
   - Add Component **Canvas Group** và **Upgrade Card View**.
2. **Icon** (Image):
   - Anchor top-center, Pos Y −150, size 192×192, tick **Preserve Aspect**.
   - **Raycast Target tắt.**
3. **Title** (TMP):
   - Silkscreen-Bold, Size **24**, màu `#2E2836`, căn giữa.
   - Ở mục Font Style bấm **UPPERCASE**.
   - Anchor top-stretch (Left/Right 30), Pos Y −265, Height 36.
   - **Raycast Target tắt.**
4. **Description** (TMP):
   - Micro5-Regular, Size **30**, màu `#4F4858`, căn giữa trên.
   - Bật **Wrapping**. Anchor top-stretch (Left/Right 30), Pos Y −330, Height 90.
   - **Raycast Target tắt.**
5. **New** (TMP):
   - Text `NEW!`, Silkscreen-Bold, Size **24**, màu `#B5432F`.
   - Anchor bottom-center, Pos Y 40.
   - **Raycast Target tắt.**
6. Ở **Upgrade Card View** kéo thả:

   | Ô | Kéo vào |
   |---|---|
   | Frame | Image của chính card |
   | Normal Sprite | `card_normal` |
   | Pressed Sprite | `card_pressed` |
   | Icon, Title, Description | object con tương ứng |
   | New Label | object `New` |

7. Tạo prefab rồi nhân bản thành Card0, Card1, Card2 trong CardRow. Vị trí ban đầu không quan trọng vì code tự xếp.

> **Vì sao:**
> - *PPU Multiplier 0.333* làm viền 9-slice to gấp 3 (1 px art = 3 px màn hình), khớp với thanh EXP.
> - Chỉ khung bật Raycast Target: nếu icon hoặc chữ cũng bật thì chúng "nuốt" mất tia chuột, và hover sẽ nhấp nháy khi rê chuột qua chữ.
> - Thiếu CanvasGroup thì code không làm card mờ dần được (`RequireComponent` sẽ tự thêm, nhưng nên biết lý do).

## 7. Gán UpgradeCardsView

Trên **UpgradeCanvas** → Add Component **Upgrade Cards View**:

| Ô | Kéo vào |
|---|---|
| Root | object `Root` (CanvasGroup) |
| Dim | `Dim` |
| Title | `Title` |
| Cards (size 3) | Card0, Card1, Card2 |

Các số còn lại để mặc định trước: Slot Spacing 360, Slot Y −40, Offscreen Y −900, Dim Alpha 0.55. Bước 9 sẽ chỉnh.

Cuối cùng chọn object có **GameBootstrap**, kéo UpgradeCanvas vào ô **Upgrade Cards View**.

> **Lưu ý:** trước đây ô này tên là `Upgrade Book View`. Unity giữ dữ liệu cũ theo tên biến nên ô mới sẽ trống. Cứ kéo lại là được.

## 8. Test trong Play Mode

Tạm giảm XP cần để lên level trong `LevelingData` cho nhanh.

- [ ] Lên level: nền tối dần, LEVEL UP bật ra, 3 card trượt lên lệch nhau.
- [ ] Rê chuột vào card: card nhấc lên. Rê ra: card hạ xuống. Rê qua icon và chữ không bị nhấp nháy.
- [ ] Bấm card: viền chớp trắng, 3 card trượt xuống, màn đóng, game chạy tiếp, vũ khí được nâng cấp.
- [ ] Click trong lúc card đang trượt lên: animation tua ngay tới cuối.
- [ ] Lên nhiều level một lúc: chọn xong thì card mới trượt lên, nền không nháy.
- [ ] Vũ khí mới có NEW!, vũ khí đang nâng cấp thì không.
- [ ] Chữ sắc nét, không nhòe (nhòe thì xem lại bước 3: Point filter và Font Size).

## 9. Chỉnh cho đẹp (tùy ý)

- Card quá sát hoặc quá xa nhau: chỉnh **Slot Spacing**.
- Card quá cao hoặc quá thấp: chỉnh **Slot Y**. Nếu card không bắt đầu từ ngoài màn hình thì tăng **Offscreen Y** (âm hơn).
- Thời gian các animation chỉnh trong nhóm "Thoi gian".
- Thêm bóng cho LEVEL UP:
  1. Tạo object rỗng `TitleGroup` (đúng chỗ của Title cũ), rồi cho Title làm con của nó.
  2. Nhân bản Title thành `Shadow`, đặt **phía trên** Title trong Hierarchy.
  3. Đổi màu Shadow thành `#2E2836` và dời xuống 6px.
  4. Kéo `TitleGroup` vào ô **Title** của UpgradeCardsView để cả hai cùng bật ra.

  Vì sao phải làm vậy: UI vẽ theo thứ tự Hierarchy từ trên xuống, object con vẽ sau cha. Nếu để Shadow làm con của Title thì bóng sẽ đè lên chữ.

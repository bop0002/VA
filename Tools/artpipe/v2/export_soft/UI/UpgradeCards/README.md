# UpgradeCards/ (màn chọn nâng cấp: 3 card pixel trượt từ dưới lên)

Dựng bằng `python Tools/artpipe/v2/build_ui_cards.py`. Ref là `inbox/TestV2UI/`.

## Asset

| File | Cỡ | Dùng |
|---|---|---|
| `card_normal.png` | 32×32 | Khung card (9-slice) |
| `card_pressed.png` | 32×32 | Viền trắng, chớp 1 nhịp lúc bấm chọn (tùy chọn) |

Bảng màu là giấy phương án C (style-bible mục 9).

**Import:** Sprite (2D and UI), Filter **Point**, Compression **None**. Sprite Editor → Border **10/10/10/10**.

**Image trong Unity:** kiểu **Sliced**, **Pixels Per Unit Multiplier 0.333** (1 px art = 3 px ở 1080p). Card mẫu cỡ 300×450.

## Làm bằng code, không cần ảnh

- **Hover:** card nhấc lên khoảng 20px và to nhẹ (DOTween). Không có asset hover riêng.
- **"LEVEL UP!":** dùng TextMeshPro với font pixel. Chữ vàng `#f2c24a`, Outline tối `#2e2836` 1px, Underlay lệch xuống 2px. Lúc xuất hiện thì bật ra bằng `DOScale` OutBack.
- **Nền mờ:** Image đen full màn hình, alpha khoảng 0.55.
- **Chữ trên card:** TextMeshPro. Tiêu đề màu `#2e2836`, mô tả `#4f4858`, NEW! màu đỏ son `#b5432f`.

## Font pixel

**Chốt (2026-11-02): bộ D_retro.**

| Dùng cho | Font | Cỡ gốc |
|---|---|---|
| Tiêu đề card, NEW! | Silkscreen Bold | 8 |
| "LEVEL UP!" | Silkscreen Bold | 16 |
| Mô tả | Micro 5 | 10 |

Các bộ còn lại giữ để tham khảo:

Tất cả font đều là SIL OFL (dùng thương mại được, có kèm `OFL.txt`), tải từ `github.com/google/fonts`. File nằm ở `Tools/artpipe/inbox/Fonts/`.

| Bộ | Tiêu đề / LEVEL UP | Mô tả | Cảm giác |
|---|---|---|---|
| A_grimoire | Jacquard 12 (12 / 24px) | Micro 5 (10) | Sách phép cổ, chữ gothic |
| B_bastarda | Jacquarda Bastarda 9 (9 / 18) | Micro 5 (10) | Gothic mảnh, khó đọc hơn A |
| C_toony | Pixelify Sans (16 / 32) | Micro 5 (10) | Tròn, vui, dễ đọc nhất |
| D_retro | Silkscreen Bold (8 / 16) | Micro 5 (10) | Arcade, viết hoa toàn bộ |

Có tải thêm để dự phòng: Silkscreen Regular, Jersey 10 (rõ nét ở cỡ 20), Press Start 2P (8), Jacquard 24.

Lưu ý:
- Font gothic (Jacquard*) **không viết hoa toàn bộ** vì sẽ không đọc được. Dùng "Level Up!" và "New!".
- Chỉ dùng **đúng cỡ gốc hoặc bội số nguyên** của cỡ đó, cỡ lẻ sẽ vỡ nét.

**Import vào TMP** (Font Asset Creator):
- Render Mode **RASTER_HINTED** (không dùng SDF để giữ nét pixel).
- Sampling Point Size bằng cỡ gốc nhân 3 (ví dụ Micro 5 là 30), Padding 2.
- Atlas Filter Point.
- Trên TMP_Text đặt Font Size đúng bằng Sampling Size.
- Outline và Underlay với font Raster không hoạt động như SDF. Muốn có viền thì tạo thêm một Font Asset SDF riêng cho "LEVEL UP!" hoặc nhân bản text làm bóng.

## Xem trước (`out/ui/cards/`)

- `ui_cards_fonts_compare.png`: so sánh 4 bộ font 2×2.
- `ui_cards_mock_<bộ>.png`: từng bộ ở 1080p (card giữa đang hover = nhấc lên).
- `ui_cards_slide.gif`: bộ A. LEVEL UP bật ra, 3 card trượt lên lệch nhau 0.07s (OutBack 0.35s), rồi hover.
- `ui_cards_sheet.png`: asset phóng x8, có đường 9-slice.

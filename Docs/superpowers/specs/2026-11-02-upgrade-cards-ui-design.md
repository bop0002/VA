# Màn chọn nâng cấp: 3 card pixel (thiết kế)

Ngày 2026-11-02. Bản này thay màn chọn kiểu sách phép (đã xóa toàn bộ code, asset và doc của bản đó).

## Mục tiêu

Khi lên level, game pause. Màn chọn hiện ra gồm nền tối mờ, chữ "LEVEL UP!" và tối đa 3 card trượt từ dưới lên. Mỗi card có icon, tiêu đề, mô tả và chữ NEW! (nếu là vũ khí mới). Người chơi bấm một card để nhận nâng cấp.

Style: pixel, giấy màu C, font Silkscreen Bold + Micro 5 (style-bible mục 9). Asset ở `Tools/artpipe/v2/export_soft/UI/UpgradeCards/`.

## Thành phần

| File | Vai trò |
|---|---|
| `UI/UpgradeCardsView.cs` | Quản lý cả màn chọn. Nghe `UpgradeController.UpgradeOffered/UpgradeClosed`, chạy animation, gọi `Choose(index)` |
| `UI/UpgradeCardView.cs` | Một card: điền nội dung từ `IUpgradeOption`, tự xử lý hover, báo `Clicked` |
| `Core/GameBootstrap.cs` | Ô `_upgradeCardsView`, gọi `Bind/Unbind` (thay `UpgradeBookView`) |

Không đổi: `UpgradeController`, `IUpgradeOption`, `WeaponUpgradeOption`, `UiTween`.

## Luồng

Trạng thái chạy theo vòng: Hidden → Entering → Choosing → Leaving, rồi quay lại Entering (nếu còn lượt) hoặc sang Closing → Hidden.

| Sự kiện | Hành vi |
|---|---|
| `UpgradeOffered`, đang Hidden/Closing | Bật `_root`. Dim fade 0 → 0.55 trong 0.2s. Title scale 0 → 1 (OutBack 0.25s). Card trượt từ `_offscreenY` lên slot (OutBack 0.35s, lệch nhau 0.07s), alpha 0 → 1 |
| `UpgradeOffered`, đang mở | Chỉ chạy phần card trượt lên. Dim và title giữ nguyên |
| Click Dim hoặc card khi đang Entering | `Complete(true)`, tua tới trạng thái Choosing |
| Hover (Choosing) | Card nhấc +20px, scale 1.05 trong 0.12s. Rời chuột thì về chỗ cũ |
| Click card (Choosing) | Khóa mọi card. Card được chọn đổi sprite sang `card_pressed`. Sau 0.1s cả 3 card trượt xuống `_offscreenY` (InBack 0.25s), xong gọi `Choose(index)` |
| `UpgradeClosed` | Tắt chặn chuột. `_root` fade 0 trong 0.2s, xong thì tắt `_root` |

- Vị trí slot: `x = (i - mid) * _slotSpacing`, `y = _slotY`. Có 1–2 lựa chọn thì vẫn tự căn giữa.
- Mọi tween chạy unscaled time qua `UiTween` (`SetUpdate(true)` + `SetLink`).

## Ràng buộc và lưu ý

- Chỉ Image khung card bật Raycast Target. Icon và chữ phải tắt, để click rơi đúng vào card.
- `UpgradeCardsView` nằm trên object luôn bật. `_root` là con và được bật/tắt khi hiện/ẩn.
- Font TMP dùng Raster. Vì vậy "LEVEL UP!" chỉ là chữ trắng, không viền và không bóng (user tự cải thiện sau).

## Ngoài phạm vi

- Chấm level (pip).
- Làm mờ các card không được hover.
- Chọn bằng bàn phím hoặc tay cầm.
- Viền và bóng cho chữ.
- Lựa chọn dự phòng khi hết nâng cấp (coin, hồi máu).

## Test (thủ công trong Play Mode)

1. Giảm XP cần để lên level trong `LevelingData` để lên level nhanh.
2. Lên 1 level: intro chạy, hover nhấc card, bấm chọn rồi màn đóng, game chạy tiếp.
3. Lên nhiều level một lúc: sau khi chọn, card mới trượt lên, nền giữ nguyên.
4. Click trong lúc card đang trượt: animation tua ngay tới cuối.
5. Khi chỉ còn 1–2 lựa chọn: card căn giữa.
6. Vũ khí mới thì hiện NEW!, vũ khí đang nâng cấp thì không.

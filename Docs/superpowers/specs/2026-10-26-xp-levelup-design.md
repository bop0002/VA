# XP Gem + Level Up + Chọn nâng cấp — Design

Ngày: 2026-10-26 · Branch đề xuất: `dev/xp-levelup`

## Mục tiêu
Hoàn thiện vòng lặp chính: giết quái → rơi gem → nhặt → cộng XP → lên level → pause, chọn 1 trong 3 nâng cấp vũ khí → chơi tiếp.

UI **không** nằm trong phạm vi: code chỉ expose event/API, người dùng tự dựng và nối UI. Có hotkey debug tạm (phím 1/2/3) + `Debug.Log` để test khi chưa có UI.

## Quyết định đã chốt
| Chủ đề | Quyết định |
|---|---|
| Phạm vi | Gem + XP + level + chọn nâng cấp (chỉ logic) |
| Giá trị XP | `EnemyData.XpValue` (float) |
| Gem visual | 3 prefab riêng theo tier (ngưỡng `MinValue`), cùng script `GemView` |
| Gem tràn | `MaxGems` (300); vượt thì XP dồn vào 1 gem tích trữ (`StoragePrefab`), gem tích trữ không tính vào cap |
| Gem ở xa | Giữ nguyên (kiểu VS). Sau này item magnet gọi `AttractAll()` |
| Nhặt | Vào `PickupRange` → bị hút, bay về player tăng tốc dần, không dừng dù player chạy xa; chạm thân → cộng XP |
| Công thức XP | Lv1→2 cần `FirstLevelXp` (5); mỗi level sau +10 (đến lv20), +13 (đến lv40), +16 về sau; các mốc trên SO |
| Lựa chọn | Chỉ vũ khí: vũ khí đang có chưa max + vũ khí mới (nếu còn slot) |
| Slot / số lựa chọn | `MaxWeaponSlots` = 6, `ChoicesPerLevel` = 3, trên SO |
| Fallback khi hết lựa chọn | Chưa có (sau thêm coin/hồi máu qua `IUpgradeOption`). Hết lựa chọn → bỏ pending, không pause |
| Pause | `Time.timeScale = 0` |
| Lên nhiều level một lúc | Xếp hàng `PendingLevelUps`, màn chọn hiện lần lượt |
| Kiến trúc gem | `GemController` plain C# + `GemView` pooled (giống EnemyController) |

## Dữ liệu
- `EnemyData.XpValue : float` (Zombie ~1, Shooter ~2, Boss ~30).
- `PlayerStats.PickupRange : float` (~1.5). `ExperienceGainRate` có sẵn nhân vào XP nhặt được (asset hiện tại = 1).
- `GemSettings` (SO): `Tiers : GemTier[] { float MinValue; GameObject Prefab; }` (sắp tăng dần theo MinValue), `StoragePrefab`, `MaxGems = 300`, `AttractStartSpeed`, `AttractAcceleration`, `PrewarmPerTier`.
- `LevelingData` (SO): `FirstLevelXp = 5`, `Brackets : XpBracket[] { int UpToLevel; float Step; }` = `[{20,10},{40,13}]`, `FinalStep = 16`, `MaxWeaponSlots = 6`, `ChoicesPerLevel = 3`, `AvailableWeapons : List<WeaponData>`.

Công thức: `XpToNext(level)` với level hiện tại L:
- L = 1 → `FirstLevelXp`
- L > 1 → `XpToNext(L-1) + Step(L)`, `Step(L)` = Step của bracket đầu tiên có `L <= UpToLevel`, không có thì `FinalStep`.
(Tính tăng dần khi lên level, không đệ quy.)

## Thành phần
| Thành phần | Vai trò |
|---|---|
| `PlayerExperience` (Player/) | `Level`, `CurrentXp`, `XpToNextLevel`, `PendingLevelUps`; `Add(raw)`; `ConsumePending()`, `ClearPending()`; event `XpChanged(float current, float toNext)`, `LeveledUp(int level)` |
| `PlayerController` | Tạo `PlayerExperience` từ `LevelingData`; property `Experience` |
| `GemView` (Pickup/) | MonoBehaviour, `IPoolable`; `Value`, `IsAttracted`, `Speed`, `Position`; `Init(value)`, `AddValue(v)`, `Attract(speed)` |
| `GemController` (Pickup/) | `Drop(pos, value)`, `Tick(dt)`, `Prewarm()`, `AttractAll()` (để sẵn cho item magnet) |
| `IUpgradeOption` (Upgrade/) | `Sprite Icon`, `string Title`, `string Description`, `bool IsNew`, `int NextLevel`, `void Apply()` |
| `WeaponUpgradeOption` | Từ `WeaponData` + level hiện tại; Apply → `WeaponController.Acquire(data)` |
| `UpgradeController` (Upgrade/) | Nghe `LeveledUp`; `IsOffering`; `Choose(int)`; event `UpgradeOffered(IReadOnlyList<IUpgradeOption>)`, `UpgradeClosed` |
| `WeaponController` | `Acquire` public; thêm `Has(id)`, `Count`, `GetWeapon(id)` |
| `ObjectPoolingManager` | Thêm `PoolType.Pickup` + holder |
| `GameBootstrap` | Field `_gemSettings`, `_levelingData`; tạo controller; tick order; property `Experience`, `Upgrades`; hotkey debug; `OnDestroy` dọn |

## Luồng
**Tick order:** player → spawner → enemy → **gem** → weapon → projectile. `UpgradeController` không tick (chạy theo event).

**Quái chết:** `EnemyDied(info)` → `GemController.Drop(info.Position, info.Data.XpValue)` (bỏ qua nếu ≤ 0).
- `ActiveGems < MaxGems` → chọn prefab tier cao nhất có `value >= MinValue`, spawn từ pool, `Init(value)`, thêm list.
- Ngược lại → chưa có gem tích trữ thì spawn `StoragePrefab` tại vị trí đó; có rồi thì `AddValue(value)`.

**Gem tick:** (bỏ qua nếu player chết)
- chưa hút: `distSqr <= PickupRange²` → `Attract(AttractStartSpeed)`.
- đã hút: `Speed += AttractAcceleration*dt`; dịch về player tối đa `Speed*dt` (không vượt quá); `dist <= player.Radius` → `Experience.Add(Value)`, trả pool (swap-remove).
- Gem tích trữ xử lý giống gem thường nhưng nằm ngoài list cap.

**Lên level:** `Add(raw)`: `CurrentXp += raw * gainRate`; while `CurrentXp >= XpToNextLevel`: trừ, `Level++`, `PendingLevelUps++`, tính `XpToNextLevel` mới, bắn `LeveledUp(Level)`; cuối bắn `XpChanged`.

**Chọn:** `UpgradeController` nhận `LeveledUp` → nếu `!IsOffering` thì `TryOffer()`:
- Dựng pool: mỗi `WeaponData` trong `AvailableWeapons`: đang có & chưa max → option lên cấp; chưa có & `Count < MaxWeaponSlots` → option mới. Xáo, lấy tối đa `ChoicesPerLevel`.
- Rỗng → `ClearPending()`, không pause.
- Có → `timeScale = 0`, `IsOffering = true`, bắn `UpgradeOffered(buffer)`.

`Choose(i)`: không offering / index sai → bỏ qua. Ngược lại `Apply()`, `ConsumePending()`; còn pending → `TryOffer()`; hết → `timeScale = 1`, `IsOffering = false`, bắn `UpgradeClosed`.

## Edge case
- Player chết → gem ngừng tick.
- Đang chọn thì game pause nên không nhặt thêm gem.
- `GameBootstrap.OnDestroy` trả `timeScale = 1` và huỷ subscribe.
- Không alloc mỗi frame: list gem, buffer option tái dùng; option objects tạo khi dựng pool (chỉ lúc level up).
- Prewarm mỗi tier + storage lúc khởi tạo.

## API cho UI
```csharp
bootstrap.Experience.XpChanged += (current, toNext) => ...;
bootstrap.Experience.LeveledUp += level => ...;
bootstrap.Upgrades.UpgradeOffered += options => ...; // Icon, Title, Description, IsNew, NextLevel
bootstrap.Upgrades.UpgradeClosed += () => ...;
bootstrap.Upgrades.Choose(i);
```
UI animation dùng unscaled time.

## Kiểm tra
Compile sạch (`python .git/sdd/compile-check.py`) + Play-mode checklist:
1. Giết quái rơi gem đúng tier (XP 1 → xanh, boss 30 → đỏ).
2. Vào `PickupRange` gem bay về, tăng tốc; chạy xa vẫn đuổi theo.
3. Đủ 5 XP → Lv2, pause, log 3 lựa chọn; phím 1 → áp dụng, game chạy tiếp.
4. Gem đủ lên 3 level → chọn 3 lần liên tiếp.
5. Đủ 6 slot → chỉ còn lên cấp; mọi vũ khí max → không pause.
6. `MaxGems = 5` → gem từ thứ 6 dồn vào 1 gem tích trữ; nhặt nhận đủ XP.
7. Thoát Play khi đang pause → `timeScale` về 1.
8. Profiler: không GC alloc mỗi frame từ `GemController`.

## Ngoài phạm vi
UI, coin, hồi máu, passive item, item magnet, chest, weapon evolution.

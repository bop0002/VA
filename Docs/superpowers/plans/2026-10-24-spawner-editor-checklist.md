# Enemy Spawner — Checklist Editor + Play

Code đã commit trên `dev/enemy-spawner` (49a8048..5f55109). Các bước dưới phải làm trong Unity Editor.

## 1. Import + meta
- [ ] Mở/focus Unity, chờ compile xong, Console 0 error.
- [ ] Kiểm tra đã sinh `.meta` cho `Scripts/Enemy/Spawning/` (cả folder `Events/`) và `EnemyDeathInfo.cs.meta`.

## 2. Asset
- [ ] **ZombieBoss prefab**: `Prefabs/Enemy/Zombie.prefab` → Create Prefab Variant `ZombieBoss`, scale (2, 2, 1).
- [ ] **ZombieBoss data**: duplicate `SO/EnemyData/Zombie.asset` → `ZombieBoss.asset`: Id 100, DisplayName "Zombie Boss", Prefab ZombieBoss, MaxHealth 20000, Speed 1.2, Damage 25, BodyRadius 0.6.
- [ ] Folder `SO/SpawnEvents`:
  - `ZombieRing` (Create > Scriptable Objects > Spawn Events > Ring): Enemy Zombie, Count 16, Radius 5.
  - `ZombieCluster` (… > Cluster): Enemy Zombie, Count 12, Spread 1.
  - `ZombieSwarm` (… > Swarm): Enemy Zombie, Count 15, Speed 4, Width 3, Depth 2.
- [ ] Folder `SO/StageData` → `Stage1` (Create > Scriptable Objects > StageData): WaveDuration 60, MaxEnemies 300, SpawnMargin 1, RecycleMargin 3, PrewarmPerType 30.

| Wave | Minimum | SpawnInterval | Enemies | Bosses | Events |
|---|---|---|---|---|---|
| 0 | 10 | 1 | Zombie | — | ZombieCluster: Delay 5, Chance 1, Repeat 2, RepeatInterval 4 |
| 1 | 25 | 0.8 | Zombie, Shooter | ZombieBoss | ZombieRing: Delay 3, Chance 1, Repeat 0 · ZombieSwarm: Delay 6, Chance 1, Repeat 1, RepeatInterval 5 |
| 2 | 50 | 0.5 | Zombie, Shooter | — | — |

## 3. Scene
- [ ] GameScene → object GameBootstrap: `_stage` = Stage1, `_camera` = Main Camera (để trống thì tự lấy Camera.main).

## 4. Play test (tạm đặt WaveDuration = 15)
- [ ] Console log "Wave 0/1/2" đúng thời điểm; hết list giữ wave 2.
- [ ] Enemy xuất hiện ngay ngoài mép camera (gizmo vàng = spawn area, cam = keep area), không pop giữa màn hình.
- [ ] Giết bớt → số enemy được bù lên Minimum ngay.
- [ ] Tạm MaxEnemies = 20 → spawn thường dừng ở 20; boss + event vẫn spawn đủ.
- [ ] Chạy thẳng ~10s → enemy bị bỏ lại hiện lại ở mép phía trước, không có log "Kill #".
- [ ] Wave 1: đúng 1 boss; vũ khí/aura trúng boss kể cả ở mép cell.
- [ ] Cluster ở giây 5/9/13 của wave 0, mỗi cụm từ một hướng. Chance = 0 → không có.
- [ ] Ring ~3s vào wave 1, bao quanh player rồi đuổi bình thường, không bị teleport ngay.
- [ ] Swarm ~6s và ~11s vào wave 1: bay thẳng qua vị trí player lúc spawn, không đổi hướng, sprite quay theo hướng bay; bay qua rồi biến mất, không log "Kill #"; giết 1 con thì có log.
- [ ] Swarm + player chạy cùng chiều nhanh hơn đàn → đàn bị bỏ lại vẫn bị huỷ (ActiveCount giảm).
- [ ] Enemy bị trắng sau khi tái dùng từ pool: không còn.
- [ ] Profiler: không có GC alloc mỗi frame từ EnemySpawner (ngoài Debug.Log).

## 5. Dọn + commit
- [ ] Trả WaveDuration = 60, MaxEnemies = 300.
- [ ] Commit `.meta`, `SO/StageData`, `SO/SpawnEvents`, ZombieBoss prefab/data, `GameScene.unity`.
- [ ] (Tuỳ) bỏ `Debug.Log` "Kill #n" trong `GameBootstrap.HandleEnemyDied` khi không cần nữa.

## Polish để sau (Minor từ review)
- `[Min(0.5f)]` cho `RecycleMargin`, `[Min(0.05f)]` cho `RepeatInterval`; tooltip: Delay ≥ WaveDuration sẽ không bao giờ chạy.
- Ring `Radius` phải < nửa cạnh **ngắn** của keep area (~7 ở 16:9).
- Swarm đang tính vào `Minimum` → khi đàn rời đi, spawn bù dồn một lúc.
- Recycle teleport làm đạn homing đang nhắm bị kéo theo.
- Separation chỉ xét ±1 cell → boss (0.6) có thể chồng enemy cách 2 cell.
- Throttle log kill khi aura giết nhiều.

# Enemy Spawner Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Thay test spawn bằng spawner kiểu Vampire Survivors:
- wave theo thời gian;
- giữ `Minimum` enemy trên màn hình;
- spawn định kỳ ngoài mép camera;
- recycle enemy bị bỏ lại;
- boss đầu wave;
- spawn event (Swarm, Ring, Cluster);
- event `EnemyDied`;
- prewarm pool.

**Architecture:**
- **`EnemySpawner` (C# thuần, được `GameBootstrap` tick trước `EnemyController`):** quyết định *khi nào, ở đâu, loại nào*. Việc tạo, recycle và huỷ enemy thì gọi `EnemyController`.
- **`SpawnArea` (struct):** hình chữ nhật quanh player, bằng vùng camera nhìn thấy cộng margin. Dùng chung cho spawn, recycle và event.
- **Dữ liệu:** `StageData` (SO) chứa list `WaveData`. Mỗi loại spawn event là một subclass SO của `SpawnEventData`, tự quyết định vị trí và cách spawn của nó.
- **Enemy:** `EnemyView` vẫn giữ movement, separation và knockback; `Enemy` giữ stats, máu và đòn bắn.

**Tech Stack:** Unity 6, C# 9, `ObjectPoolingManager` (UnityEngine.Pool), `SpatialHashGrid` hiện có.

## Quyết định đã chốt (2026-10-21)

| Chủ đề | Quyết định |
|---|---|
| Chuyển wave | Theo thời gian, `WaveDuration` (mặc định 60s). Hết list thì giữ wave cuối |
| Luật spawn | Thiếu `Minimum` thì bù ngay. Mỗi `SpawnInterval` thêm 1 con mỗi loại. Trần `MaxEnemies` |
| Enemy bị bỏ xa | Recycle: teleport sang cạnh đối diện, về phía trước player |
| Vị trí spawn | Chu vi hình chữ nhật bằng vùng camera nhìn thấy + margin |
| Data | Một `StageData` chứa list `WaveData` |
| Spawn event | Swarm, Ring, Cluster. Mỗi loại là một SO subclass. Wave giữ list `{Event, Delay, Chance, Repeat, RepeatInterval}` |
| Swarm | Hướng bay và tốc độ ghi đè lúc spawn. Nhắm qua vị trí player lúc spawn. Không recycle: bay qua player rồi ra khỏi vùng giữ thì huỷ, **không** bắn `EnemyDied` |
| Ring | Spawn thành vòng quanh player, sau đó đuổi player bình thường |
| Trần số lượng | Boss và event **không** bị giới hạn bởi `MaxEnemies`. Trần chỉ chặn spawn thường |
| `EnemyDied` | Struct snapshot `{Data, Position}`. `GameBootstrap` đếm kill và log để verify |

## Thuật toán mỗi frame (`EnemySpawner.Tick`)

```
elapsed += dt
waveIndex = min(elapsed / WaveDuration, Waves.Count-1)
neu vua sang wave moi: spawn Bosses (bo qua cap), len lich Events cua wave
event nao toi gio: roll Chance -> Execute; con Repeat thi hen lan sau sau RepeatInterval
recycle: enemy ngoai keepArea -> teleport sang canh doi dien (swarm da bay qua -> huy)
neu ActiveCount < Minimum -> spawn bu ngay (xoay vong cac loai trong Enemies)
moi SpawnInterval giay -> +1 con moi loai trong Enemies
spawn thuong dung lai khi ActiveCount >= MaxEnemies
```

## Global Constraints

- **Thứ tự tick trong `GameBootstrap.Update`:** player → **spawner** → enemy → weapon → projectile. Spawner là bước mới, chèn giữa player và enemy; các bước còn lại giữ nguyên thứ tự.
- **Không cấp phát mỗi frame trong `Tick`:** không lambda, không `new List`, không LINQ. List được tạo sẵn làm field. Struct (`SpawnArea`, `EventTimer`) thì được. Riêng `Execute` của event chỉ chạy khi event kích hoạt nên không bị ràng buộc này.
- **Không tách thêm `EnemyView`:** chỉ thêm đúng những gì plan ghi rõ (`Teleport`, chế độ bay thẳng).
- **Style:** comment trong code viết **không dấu**, giống style hiện tại. File `.cs` dùng line ending **CRLF**.
- **Không có unit test tự động** (chưa có `.asmdef`). Mỗi task được verify bằng:
  1. Compile 0 lỗi, xem ở mục Verify compile bên dưới.
  2. Checklist khi Play.
- Mỗi task kết thúc bằng một commit. Trước khi commit, trả các giá trị đã chỉnh để test về như cũ (`WaveDuration = 60`, `MaxEnemies = 300`).

### Verify compile (dùng ở mọi task)

1. Focus cửa sổ Unity để nó compile, và xem Console phải có **0 error**. Bước này đồng thời làm Unity sinh lại `.csproj` cho các file mới.
2. Hoặc kiểm tra ngoài editor, từ thư mục gốc repo. Output nằm trong `obj/` và đã bị gitignore.

```bash
dotnet build Assembly-CSharp.csproj -nologo -v q -p:OutputPath=obj/spawner-check/bin/ -p:BaseIntermediateOutputPath=obj/spawner-check/obj/ -p:IntermediateOutputPath=obj/spawner-check/obj/
```

Expected: `Build succeeded.` và `0 Error(s)`.

## File Structure

| File | Trách nhiệm |
|---|---|
| `Scripts/Enemy/EnemyController.cs` | `Spawn`, `SpawnStraight`, `ActiveCount`, `EnemyDied`, `RecycleOutside`. Bỏ test spawn |
| `Scripts/Enemy/EnemyDeathInfo.cs` (mới) | Snapshot lúc enemy chết: `Data`, `Position` |
| `Scripts/Enemy/EnemyView.cs` | Thêm `Teleport`, chế độ bay thẳng (`MovesStraight`, `MoveDirection`) |
| `Scripts/Enemy/EnemySpawnContext.cs` | Thêm `FixedDirection`, `FixedSpeed` |
| `Scripts/Enemy/Spawning/SpawnArea.cs` (mới) | Hình chữ nhật quanh player: kích thước từ camera, điểm trên cạnh, kiểm tra nằm trong, điểm đối xứng |
| `Scripts/Enemy/Spawning/WaveData.cs` (mới) | `Minimum`, `SpawnInterval`, `Enemies`, `Bosses`, `Events` |
| `Scripts/Enemy/Spawning/WaveEventEntry.cs` (mới) | `Event`, `Delay`, `Chance`, `Repeat`, `RepeatInterval` |
| `Scripts/Enemy/Spawning/StageData.cs` (mới) | SO stage: `WaveDuration`, `MaxEnemies`, `SpawnMargin`, `RecycleMargin`, `PrewarmPerType`, `Waves` |
| `Scripts/Enemy/Spawning/EnemySpawner.cs` (mới) | Timer wave, spawn bù minimum, spawn định kỳ, boss, lịch event, gọi recycle, prewarm, gizmo |
| `Scripts/Enemy/Spawning/Events/SpawnEventData.cs` (mới) | Base SO trừu tượng: `Enemy`, `Count`, `Execute(...)` |
| `Scripts/Enemy/Spawning/Events/RingEvent.cs` (mới) | Spawn vòng quanh player |
| `Scripts/Enemy/Spawning/Events/ClusterEvent.cs` (mới) | Spawn một cụm ngoài mép màn hình |
| `Scripts/Enemy/Spawning/Events/SwarmEvent.cs` (mới) | Spawn một đàn bay thẳng qua player |
| `Scripts/Core/ObjectPoolingManager.cs` | Thêm `Prewarm` |
| `Scripts/Map/SpatialHashGrid.cs` | Thay `maxEnemyRadius = 0.5f` hardcode bằng bán kính lớn nhất của frame |
| `Scripts/Core/GameBootstrap.cs` | Tạo và tick spawner, nghe `EnemyDied`. Bỏ field test spawn |
| `SO/StageData/Stage1.asset`, `SO/SpawnEvents/*.asset` (Editor) | Dữ liệu dùng để test |

(Mọi đường dẫn `Scripts/...`, `SO/...` và `Prefabs/...` đều nằm dưới `Assets/_Game/`.)

---

### Task 0: Commit phần `Enemy` model đang dở

Working tree đang có `Enemy.cs` (stats, máu, `RangedAttack`) và `EnemyView.cs` (delegate sang model, sửa lỗi enemy bị trắng khi lấy lại từ pool).

- [ ] **Step 1: Verify khi Play**
  - Zombie đuổi theo player, trúng đòn thì nháy trắng, bị đẩy lùi và chết.
  - Shooter vẫn bắn.
  - Enemy được lấy lại từ pool không bị trắng.
- [ ] **Step 2: Commit**

```bash
git add Assets/_Game/Scripts/Enemy/Enemy.cs Assets/_Game/Scripts/Enemy/Enemy.cs.meta Assets/_Game/Scripts/Enemy/EnemyView.cs
git commit -m "refactor: move enemy stats/health/ranged attack into Enemy model, fix flash stuck after despawn"
```

---

### Task 1: API của `EnemyController` (`Spawn`, `ActiveCount`, `EnemyDied`)

**Files:**
- Create: `Assets/_Game/Scripts/Enemy/EnemyDeathInfo.cs`
- Modify: `Assets/_Game/Scripts/Enemy/EnemyController.cs` (viết lại)
- Modify: `Assets/_Game/Scripts/Core/GameBootstrap.cs`

**Interfaces:**
- Consumes:
  - `EnemyView.Init(EnemyData, EnemySpawnContext)`, `EnemyView.Model.Data`, `EnemyView.Position` (đã có)
  - `PlayerController.PlayerPosition` (đã có)
- Produces:
  - `EnemyController(PlayerController playerController, SpatialHashGrid spatialHashGrid, IProjectileService projectileService)`
  - `EnemyView EnemyController.Spawn(EnemyData data, Vector2 position)`: trả về `null` nếu pool lỗi.
  - `int EnemyController.ActiveCount`: gồm cả enemy vừa chết mà chưa được dọn. Phần dọn chạy ở đầu `Tick`.
  - `event Action<EnemyDeathInfo> EnemyController.EnemyDied`
  - `private void EnemyController.RemoveAt(int index)`: trả enemy về pool, **không** bắn event. Task 6 sẽ dùng lại hàm này.
  - `readonly struct EnemyDeathInfo { EnemyData Data; Vector2 Position; }`

Event truyền **struct copy** chứ không truyền `EnemyView`, vì view bị trả về pool ngay sau đó. Người nghe mà giữ reference sẽ thấy nó "sống lại" thành một enemy khác.

- [ ] **Step 1: Tạo `EnemyDeathInfo.cs`**

```csharp
using UnityEngine;

// Snapshot luc enemy chet. Khong truyen EnemyView vi view se vao pool ngay sau do.
public readonly struct EnemyDeathInfo
{
    public readonly EnemyData Data;
    public readonly Vector2 Position;

    public EnemyDeathInfo(EnemyData data, Vector2 position)
    {
        Data = data;
        Position = position;
    }
}
```

- [ ] **Step 2: Viết lại `EnemyController.cs`.** Logic trong phần tick enemy giữ nguyên. Thay đổi gồm: bỏ test spawn, thêm `Spawn`, `ActiveCount`, `EnemyDied` và `RemoveAt`.

```csharp
using System;
using System.Collections.Generic;
using UnityEngine;

public class EnemyController 
{
    private readonly PlayerController _playerController;
    private readonly IProjectileService _projectileService;
    private readonly SpatialHashGrid _spatialHashGrid;
    private readonly List<EnemyView> _enemies;

    private List<EnemyView> _neighborCacheList; //Tam thoi work voi 1 cell size voi lon hon thi ko bic (khong readonly vi truyen ref)
    private float _deltaTime;

    public event Action<EnemyDeathInfo> EnemyDied; // sau nay: roi XP gem, UI kill

    // Gom ca enemy vua chet chua kip don (don o dau Tick)
    public int ActiveCount => _enemies.Count;

    public EnemyController(PlayerController playerController, SpatialHashGrid spatialHashGrid, IProjectileService projectileService)
    {
        _playerController = playerController;
        _spatialHashGrid = spatialHashGrid;
        _projectileService = projectileService;
        _neighborCacheList = new List<EnemyView>();
        _enemies = new List<EnemyView>();
    }

    public EnemyView Spawn(EnemyData data, Vector2 position)
    {
        EnemyView enemyView = ObjectPoolingManager.Instance.SpawnObject<EnemyView>(data.Prefab, position, Quaternion.identity,
            ObjectPoolingManager.PoolType.Enemy);
        if (enemyView == null) return null;
        enemyView.Init(data, new EnemySpawnContext(_playerController.PlayerPosition));
        _enemies.Add(enemyView);
        return enemyView;
    }

    public void DrawGizmos()
    {
        if(_spatialHashGrid == null) return;
        _spatialHashGrid.DrawGizmos();
    }
    
    public void Tick(float dt)
    {
        _spatialHashGrid.ClearBuckets();
        _deltaTime = dt;
        for (int i = _enemies.Count-1; i >=0;i--)
        {
            EnemyView enemy = _enemies[i];
            if (enemy.IsAlive) continue;
            EnemyDied?.Invoke(new EnemyDeathInfo(enemy.Model.Data, enemy.Position));
            RemoveAt(i);
        }

        foreach (var enemy in _enemies)
        {
            _spatialHashGrid.AddToCell(enemy);
        }
        //Nen tinh het overlapForce roi moi apply ?
        foreach(var enemy in _enemies)
        {
            _neighborCacheList.Clear();
            _spatialHashGrid.GetNeighbours(enemy,ref _neighborCacheList);
            enemy.Tick(_deltaTime,_neighborCacheList,_playerController.PlayerPosition);

            // I-frame cua player chan viec tru mau moi frame.
            if (enemy.IsAlive && CollisionMath.CircleOverlapsCircle(enemy.Position, enemy.Radius, _playerController.Position, _playerController.Radius))
            {
                _playerController.TakeDamage(new DamagingContext(enemy.ContactDamage, 0f));
            }

            if (enemy.IsAlive) enemy.RangedAttack?.Tick(_deltaTime, enemy, _playerController, _projectileService);
        }
    }

    // Swap-remove + tra ve pool. Khong ban EnemyDied.
    private void RemoveAt(int index)
    {
        EnemyView enemy = _enemies[index];
        _enemies[index] = _enemies[^1];
        _enemies.RemoveAt(_enemies.Count - 1);
        ObjectPoolingManager.Instance.DespawnObject(enemy.gameObject, ObjectPoolingManager.PoolType.Enemy);
    }
}
```

- [ ] **Step 3: `GameBootstrap`.** Bước này tạm thời spawn bằng `Spawn` và thêm phần nghe `EnemyDied`. Hàm `TestSpawn` là code tạm, sẽ bị xoá ở Task 2.
  - Thêm field `private int _killCount;`.
  - Trong `Start`, thay dòng tạo `_enemyController` bằng:

```csharp
        _enemyController = new EnemyController(_playerController, _spatialHashGrid, _projectileController);
        _enemyController.EnemyDied += HandleEnemyDied;
        TestSpawn(_data, _testEnemySpawn);       // tmp: Task 2 thay bang EnemySpawner
        TestSpawn(_shooterData, _testShooterSpawn);
```

  - Thêm vào class:

```csharp
    private void TestSpawn(EnemyData data, int count) // tmp
    {
        if (data == null) return;
        for (int i = 0; i < count; i++)
        {
            Vector2 offset = new Vector2(Random.Range(-10f, 10f), Random.Range(-10f, 10f));
            _enemyController.Spawn(data, _playerController.Position + offset);
        }
    }

    private void OnDestroy()
    {
        if (_enemyController != null) _enemyController.EnemyDied -= HandleEnemyDied;
    }

    private void HandleEnemyDied(EnemyDeathInfo info)
    {
        _killCount++;
        Debug.Log($"Kill #{_killCount}: {info.Data.DisplayName} tai {info.Position}"); // tmp, thay bang XP/UI sau
    }
```

- [ ] **Step 4: Verify compile.**
- [ ] **Step 5: Verify khi Play**
  - Số zombie và shooter vẫn đúng như Inspector, rải trong khoảng ±10 quanh player.
  - Mỗi enemy chết in đúng **một** dòng `Kill #n`, `n` tăng dần. Enemy chết vì aura hay vì knife đều được đếm.
- [ ] **Step 6: Commit**

```bash
git add Assets/_Game/Scripts/Enemy Assets/_Game/Scripts/Core/GameBootstrap.cs
git commit -m "refactor: EnemyController exposes Spawn/ActiveCount/EnemyDied, test spawn moved to bootstrap"
```

---

### Task 2: `SpawnArea`, `StageData` và spawner cơ bản (minimum + interval + cap)

**Files:**
- Create: `Assets/_Game/Scripts/Enemy/Spawning/SpawnArea.cs`
- Create: `Assets/_Game/Scripts/Enemy/Spawning/WaveData.cs`
- Create: `Assets/_Game/Scripts/Enemy/Spawning/StageData.cs`
- Create: `Assets/_Game/Scripts/Enemy/Spawning/EnemySpawner.cs`
- Modify: `Assets/_Game/Scripts/Core/GameBootstrap.cs` (viết lại)
- Create (Editor): `Assets/_Game/SO/StageData/Stage1.asset`

**Interfaces:**
- Consumes: `EnemyController.Spawn`, `.ActiveCount`, `.EnemyDied` (Task 1); `PlayerController.Position`, `.IsAlive`
- Produces:
  - `readonly struct SpawnArea`, gồm:
    - field: `Center`, `HalfExtents`
    - `static Vector2 CameraHalfExtents(Camera)`
    - `SpawnArea Expand(float)`
    - `Vector2 RandomPointOnEdge()`
    - `bool Contains(Vector2)`
    - `Vector2 OppositeEdgePoint(Vector2)`
    - `void DrawGizmos(Color)`
  - `[Serializable] class WaveData { int Minimum; float SpawnInterval; List<EnemyData> Enemies; }`
  - `class StageData : ScriptableObject { float WaveDuration; int MaxEnemies; float SpawnMargin; List<WaveData> Waves; }`
  - `EnemySpawner(StageData stage, EnemyController enemies, PlayerController player, Camera camera)`, gồm:
    - `void Tick(float dt)`, `void DrawGizmos()`, `int WaveIndex`
    - `private bool UpdateWave()`: trả về `true` khi vừa sang wave mới.
    - `private bool TrySpawn(EnemyData, SpawnArea)`: trả về `false` khi đã chạm cap.

**Lưu ý camera:** Main Camera trong `GameScene` là **perspective**: `orthographic: 0`, FOV 34, nằm ở z = -10. Vì vậy kích thước vùng nhìn thấy ở z = 0 tính bằng `|z| * tan(fov/2)`, tức nửa chiều cao khoảng 3.06 và nửa chiều rộng khoảng 5.44 với tỉ lệ 16:9. `CameraHalfExtents` hỗ trợ cả hai kiểu camera.

- [ ] **Step 1: Tạo `SpawnArea.cs`**

```csharp
using UnityEngine;

// Hinh chu nhat quanh player = vung camera thay + margin.
// Spawn tren canh (ngoai man hinh), recycle sang canh doi dien.
public readonly struct SpawnArea
{
    public readonly Vector2 Center;
    public readonly Vector2 HalfExtents;

    public SpawnArea(Vector2 center, Vector2 halfExtents)
    {
        Center = center;
        HalfExtents = halfExtents;
    }

    // Nua kich thuoc vung camera thay o mat phang z = 0 (ho tro ca ortho lan perspective)
    public static Vector2 CameraHalfExtents(Camera camera)
    {
        float halfHeight = camera.orthographic
            ? camera.orthographicSize
            : Mathf.Abs(camera.transform.position.z) * Mathf.Tan(camera.fieldOfView * 0.5f * Mathf.Deg2Rad);
        return new Vector2(halfHeight * camera.aspect, halfHeight);
    }

    public SpawnArea Expand(float margin) => new SpawnArea(Center, HalfExtents + Vector2.one * margin);

    // Diem ngau nhien tren chu vi, phan bo deu theo do dai canh
    public Vector2 RandomPointOnEdge()
    {
        float w = HalfExtents.x * 2f;
        float h = HalfExtents.y * 2f;
        Vector2 min = Center - HalfExtents;
        float t = Random.value * (w + h) * 2f;

        if (t < w) return new Vector2(min.x + t, min.y);         // canh duoi
        t -= w;
        if (t < h) return new Vector2(min.x + w, min.y + t);     // canh phai
        t -= h;
        if (t < w) return new Vector2(min.x + w - t, min.y + h); // canh tren
        t -= w;
        return new Vector2(min.x, min.y + h - t);                // canh trai
    }

    public bool Contains(Vector2 point)
    {
        Vector2 d = point - Center;
        return Mathf.Abs(d.x) <= HalfExtents.x && Mathf.Abs(d.y) <= HalfExtents.y;
    }

    // Doi xung point qua Center roi chieu len canh: enemy bi bo lai phia sau -> hien ra phia truoc
    public Vector2 OppositeEdgePoint(Vector2 point)
    {
        Vector2 mirrored = Center - point;
        float scale = Mathf.Max(Mathf.Abs(mirrored.x) / HalfExtents.x, Mathf.Abs(mirrored.y) / HalfExtents.y);
        if (scale < 0.0001f) return RandomPointOnEdge();
        return Center + mirrored / scale;
    }

    public void DrawGizmos(Color color)
    {
        Gizmos.color = color;
        Gizmos.DrawWireCube(Center, HalfExtents * 2f);
    }
}
```

- [ ] **Step 2: Tạo `WaveData.cs`**

```csharp
using System;
using System.Collections.Generic;
using UnityEngine;

[Serializable]
public class WaveData
{
    [Tooltip("So enemy toi thieu tren man hinh, thieu thi spawn bu ngay")]
    public int Minimum = 10;
    [Tooltip("Moi chu ky (giay) spawn them 1 con moi loai trong Enemies")]
    public float SpawnInterval = 1f;
    public List<EnemyData> Enemies = new List<EnemyData>();
}
```

- [ ] **Step 3: Tạo `StageData.cs`**

```csharp
using System.Collections.Generic;
using UnityEngine;

[CreateAssetMenu(fileName = "StageData", menuName = "Scriptable Objects/StageData")]
public class StageData : ScriptableObject
{
    [Tooltip("Do dai 1 wave (giay). VS goc = 60, test thi de nho")]
    public float WaveDuration = 60f;
    [Tooltip("Tran so enemy dang hoat dong. Chi chan spawn thuong, boss/event bo qua")]
    public int MaxEnemies = 300;
    [Tooltip("Khoang cach ngoai mep camera de spawn")]
    public float SpawnMargin = 1f;
    [Tooltip("Index = thu tu wave. Het list thi giu wave cuoi")]
    public List<WaveData> Waves = new List<WaveData>();
}
```

- [ ] **Step 4: Tạo `EnemySpawner.cs`**

```csharp
using UnityEngine;

// Quyet dinh KHI NAO / O DAU / LOAI NAO spawn (kieu Vampire Survivors).
// Tao that su thi goi EnemyController.
public class EnemySpawner
{
    private const float MinSpawnInterval = 0.05f; // chan interval = 0 trong inspector

    private readonly StageData _stage;
    private readonly EnemyController _enemies;
    private readonly PlayerController _player;
    private readonly Camera _camera;

    private float _elapsed;
    private int _waveIndex = -1;
    private float _spawnTimer;
    private int _typeCursor;     // xoay vong loai enemy khi spawn bu minimum
    private SpawnArea _lastArea; // cho gizmo

    public int WaveIndex => _waveIndex;

    public EnemySpawner(StageData stage, EnemyController enemies, PlayerController player, Camera camera)
    {
        _stage = stage;
        _enemies = enemies;
        _player = player;
        _camera = camera;
    }

    public void Tick(float dt)
    {
        if (_stage.Waves.Count == 0 || !_player.IsAlive) return;
        _elapsed += dt;
        UpdateWave();

        WaveData wave = _stage.Waves[_waveIndex];
        SpawnArea area = CurrentSpawnArea();
        _lastArea = area;
        if (wave.Enemies.Count == 0) return;

        FillMinimum(wave, area);

        _spawnTimer -= dt;
        if (_spawnTimer > 0f) return;
        _spawnTimer += Mathf.Max(wave.SpawnInterval, MinSpawnInterval);
        foreach (var data in wave.Enemies)
        {
            if (!TrySpawn(data, area)) break;
        }
    }

    // Tra ve true neu vua sang wave moi
    private bool UpdateWave()
    {
        int index = Mathf.Min((int)(_elapsed / Mathf.Max(_stage.WaveDuration, 1f)), _stage.Waves.Count - 1);
        if (index == _waveIndex) return false;
        _waveIndex = index;
        _spawnTimer = Mathf.Max(_stage.Waves[index].SpawnInterval, MinSpawnInterval);
        _typeCursor = 0;
        Debug.Log($"Wave {_waveIndex}"); // tmp, sau nay thay bang UI
        return true;
    }

    private SpawnArea CurrentSpawnArea()
    {
        return new SpawnArea(_player.Position, SpawnArea.CameraHalfExtents(_camera)).Expand(_stage.SpawnMargin);
    }

    private void FillMinimum(WaveData wave, SpawnArea area)
    {
        int missing = wave.Minimum - _enemies.ActiveCount;
        for (int i = 0; i < missing; i++)
        {
            EnemyData data = wave.Enemies[_typeCursor % wave.Enemies.Count];
            _typeCursor++;
            if (!TrySpawn(data, area)) return;
        }
    }

    // false = da cham MaxEnemies, dung spawn thuong trong frame nay
    private bool TrySpawn(EnemyData data, SpawnArea area)
    {
        if (_enemies.ActiveCount >= _stage.MaxEnemies) return false;
        if (data == null) return true; // o trong inspector bo trong -> bo qua
        _enemies.Spawn(data, area.RandomPointOnEdge());
        return true;
    }

    public void DrawGizmos()
    {
        _lastArea.DrawGizmos(Color.yellow);
    }
}
```

- [ ] **Step 5: Viết lại `GameBootstrap.cs`.** Bỏ hẳn `_data`, `_shooterData`, `_testShooterSpawn`, `_testEnemySpawn` và `TestSpawn`.

```csharp
using System.Collections.Generic;
using UnityEngine;

public class GameBootstrap : MonoBehaviour
{
    [SerializeField] private PlayerView _playerView;
    [SerializeField] private InputReader _inputReader;
    
    //Temp before gameflow
    [SerializeField] private PlayerStats _playerStats;
    [SerializeField] private List<WeaponData>  startingWeapons;
    [SerializeField] private StageData _stage;
    [SerializeField] private Camera _camera;
    
    [SerializeField] private MapController _mapController;

    [SerializeField] private ObjectPoolingManager _objectPoolingManager;
    
    private EnemyController _enemyController;
    private EnemySpawner _enemySpawner;
    private PlayerController _playerController;
    private WeaponController _weaponController;
    private ProjectileController _projectileController;
    
    private SpatialHashGrid _spatialHashGrid;
    private int _killCount;
    
    private void Start() //Havent fixing poolingmanager
    {
        _spatialHashGrid = new SpatialHashGrid(1f);
        _playerController = new PlayerController(_playerView, _playerStats);
        _projectileController = new ProjectileController(
            new EnemyTargetQuery(_spatialHashGrid),
            new PlayerTargetQuery(_playerController));
        _weaponController = new WeaponController(_playerController, startingWeapons,_projectileController);
        _enemyController = new EnemyController(_playerController, _spatialHashGrid, _projectileController);
        _enemyController.EnemyDied += HandleEnemyDied;
        _enemySpawner = new EnemySpawner(_stage, _enemyController, _playerController, _camera);
    }
    
    public void Update()
    {
        float dt = Time.deltaTime;
        _playerController.Tick(dt);
        _enemySpawner.Tick(dt);
        _enemyController.Tick(dt);
        _weaponController.Tick(dt);
        _projectileController.Tick(dt);
    }

    private void OnDestroy()
    {
        if (_enemyController != null) _enemyController.EnemyDied -= HandleEnemyDied;
    }

    private void HandleEnemyDied(EnemyDeathInfo info)
    {
        _killCount++;
        Debug.Log($"Kill #{_killCount}: {info.Data.DisplayName} tai {info.Position}"); // tmp, thay bang XP/UI sau
    }

    private void OnDrawGizmos() //temp
    {
        _enemyController?.DrawGizmos();
        _enemySpawner?.DrawGizmos();
    }
    
}
```

- [ ] **Step 6: Verify compile.**
- [ ] **Step 7: Tạo asset trong Unity**
  1. Tạo thư mục `Assets/_Game/SO/StageData`. Trong đó chọn Create → Scriptable Objects → StageData, đặt tên `Stage1`.
  2. `WaveDuration = 60`, `MaxEnemies = 300`, `SpawnMargin = 1`.
  3. `Waves`:
     - [0]: `Minimum 10`, `SpawnInterval 1`, `Enemies [Zombie]`
     - [1]: `Minimum 25`, `SpawnInterval 0.8`, `Enemies [Zombie, Shooter]`
     - [2]: `Minimum 50`, `SpawnInterval 0.5`, `Enemies [Zombie, Shooter]`
  4. Chọn object có `GameBootstrap` trong `GameScene`, kéo `Stage1` vào `_stage` và Main Camera vào `_camera`.
- [ ] **Step 8: Verify khi Play.** Tạm đặt `WaveDuration = 15`.
  - Bật Gizmos trong Scene view: thấy khung vàng bao quanh vùng camera, rộng hơn một chút, và đi theo player.
  - Lúc vào game có khoảng 10 zombie xuất hiện **trên khung vàng**, không con nào hiện ra giữa màn hình. Console in `Wave 0`.
  - Giết bớt thì số enemy được bù lại ngay. Mỗi giây có thêm 1 zombie.
  - Sau 15 giây Console in `Wave 1` và shooter bắt đầu xuất hiện. Sau 30 giây in `Wave 2`, rồi giữ ở wave 2 từ đó về sau.
  - Tạm đặt `MaxEnemies = 20` thì số enemy active trong `ObjectPool/Enemy` không vượt quá 20.
  - Player chết thì spawner ngừng spawn.
- [ ] **Step 9: Trả lại `WaveDuration = 60` và `MaxEnemies = 300`, rồi commit**

```bash
git add Assets/_Game/Scripts/Enemy/Spawning Assets/_Game/Scripts/Core/GameBootstrap.cs Assets/_Game/SO/StageData Assets/Scenes/GameScene.unity
git commit -m "add: EnemySpawner with timed waves, minimum refill, interval spawn, offscreen spawn area"
```

---

### Task 3: Recycle enemy bị bỏ lại

**Files:**
- Modify: `Assets/_Game/Scripts/Enemy/EnemyView.cs`
- Modify: `Assets/_Game/Scripts/Enemy/EnemyController.cs`
- Modify: `Assets/_Game/Scripts/Enemy/Spawning/StageData.cs`
- Modify: `Assets/_Game/Scripts/Enemy/Spawning/EnemySpawner.cs` (`Tick`, `DrawGizmos`)

**Interfaces:**
- Consumes: `SpawnArea.Expand`, `.Contains`, `.OppositeEdgePoint` (Task 2)
- Produces:
  - `void EnemyView.Teleport(Vector2 position)`
  - `void EnemyController.RecycleOutside(SpawnArea spawnArea, SpawnArea keepArea)`
  - field `float StageData.RecycleMargin`

- [ ] **Step 1: `EnemyView` thêm `Teleport`.** Đặt ngay sau hàm `Init`:

```csharp
    // Recycle: dich sang cho moi, bo knockback dang con
    public void Teleport(Vector2 position)
    {
        transform.position = position;
        _knockbackVelocity = Vector2.zero;
    }
```

- [ ] **Step 2: `EnemyController` thêm `RecycleOutside`.** Đặt ngay sau hàm `Spawn`:

```csharp
    // Enemy ra ngoai keepArea -> dua sang canh doi dien cua spawnArea (kieu VS, khong despawn)
    public void RecycleOutside(SpawnArea spawnArea, SpawnArea keepArea)
    {
        for (int i = _enemies.Count - 1; i >= 0; i--)
        {
            EnemyView enemy = _enemies[i];
            if (!enemy.IsAlive || keepArea.Contains(enemy.Position)) continue;
            enemy.Teleport(spawnArea.OppositeEdgePoint(enemy.Position));
        }
    }
```

- [ ] **Step 3: `StageData` thêm field.** Đặt ngay sau `SpawnMargin`:

```csharp
    [Tooltip("Ra ngoai vung spawn qua khoang nay thi bi dua sang canh doi dien")]
    public float RecycleMargin = 3f;
```

- [ ] **Step 4: `EnemySpawner` gọi recycle.** `Tick` sau khi sửa:

```csharp
    public void Tick(float dt)
    {
        if (_stage.Waves.Count == 0 || !_player.IsAlive) return;
        _elapsed += dt;
        UpdateWave();

        WaveData wave = _stage.Waves[_waveIndex];
        SpawnArea area = CurrentSpawnArea();
        _lastArea = area;
        _enemies.RecycleOutside(area, area.Expand(_stage.RecycleMargin));
        if (wave.Enemies.Count == 0) return;

        FillMinimum(wave, area);

        _spawnTimer -= dt;
        if (_spawnTimer > 0f) return;
        _spawnTimer += Mathf.Max(wave.SpawnInterval, MinSpawnInterval);
        foreach (var data in wave.Enemies)
        {
            if (!TrySpawn(data, area)) break;
        }
    }
```

  `DrawGizmos` sau khi sửa:

```csharp
    public void DrawGizmos()
    {
        _lastArea.DrawGizmos(Color.yellow);
        _lastArea.Expand(_stage != null ? _stage.RecycleMargin : 0f).DrawGizmos(new Color(1f, 0.5f, 0f));
    }
```

- [ ] **Step 5: Verify compile.**
- [ ] **Step 6: Verify khi Play**
  - Scene view có hai khung: khung vàng (spawn) và khung cam lớn hơn (keep).
  - Chạy thẳng một hướng khoảng 10 giây. Enemy bị bỏ lại phía sau, ra khỏi khung cam, rồi xuất hiện lại trên khung vàng **ở phía trước** player.
  - Số enemy active không giảm khi chạy trốn, và không có dòng `Kill #` nào do recycle.
  - Đứng yên thì không có enemy nào bị teleport.
- [ ] **Step 7: Commit**

```bash
git add Assets/_Game/Scripts/Enemy Assets/_Game/SO/StageData
git commit -m "add: recycle enemies left behind to the opposite edge of the spawn area"
```

---

### Task 4: Boss đầu wave và bán kính grid động

**Files:**
- Modify: `Assets/_Game/Scripts/Enemy/Spawning/WaveData.cs`
- Modify: `Assets/_Game/Scripts/Enemy/Spawning/EnemySpawner.cs` (`Tick`, thêm `SpawnBosses`)
- Modify: `Assets/_Game/Scripts/Map/SpatialHashGrid.cs`
- Create (Editor): `Assets/_Game/Prefabs/Enemy/ZombieBoss.prefab` (Prefab Variant), `Assets/_Game/SO/EnemyData/ZombieBoss.asset`

**Interfaces:**
- Consumes: `UpdateWave()` trả về `bool` (Task 2), `EnemyController.Spawn` (Task 1)
- Produces: field `List<EnemyData> WaveData.Bosses`, `private void EnemySpawner.SpawnBosses(WaveData, SpawnArea)`

**Vì sao phải sửa grid:** `SpatialHashGrid.CollectEnemyInBound` nới vùng tìm thêm `maxEnemyRadius = 0.5f`, đang hardcode. Boss có `BodyRadius` lớn hơn 0.5 nên khi nó nằm ở mép cell, weapon sẽ không tìm thấy nó. Cách sửa: tính bán kính lớn nhất trong lúc build bucket mỗi frame.

- [ ] **Step 1: `WaveData` thêm field.** Đặt ngay sau `Enemies`:

```csharp
    [Tooltip("Spawn 1 lan khi bat dau wave, bo qua MaxEnemies")]
    public List<EnemyData> Bosses = new List<EnemyData>();
```

- [ ] **Step 2: `EnemySpawner` spawn boss.** Thêm hàm:

```csharp
    // Goi thang EnemyController.Spawn (khong qua TrySpawn) -> bo qua cap
    private void SpawnBosses(WaveData wave, SpawnArea area)
    {
        foreach (var data in wave.Bosses)
        {
            if (data != null) _enemies.Spawn(data, area.RandomPointOnEdge());
        }
    }
```

  `Tick` sau khi sửa:

```csharp
    public void Tick(float dt)
    {
        if (_stage.Waves.Count == 0 || !_player.IsAlive) return;
        _elapsed += dt;
        bool waveChanged = UpdateWave();

        WaveData wave = _stage.Waves[_waveIndex];
        SpawnArea area = CurrentSpawnArea();
        _lastArea = area;
        if (waveChanged) SpawnBosses(wave, area);
        _enemies.RecycleOutside(area, area.Expand(_stage.RecycleMargin));
        if (wave.Enemies.Count == 0) return;

        FillMinimum(wave, area);

        _spawnTimer -= dt;
        if (_spawnTimer > 0f) return;
        _spawnTimer += Mathf.Max(wave.SpawnInterval, MinSpawnInterval);
        foreach (var data in wave.Enemies)
        {
            if (!TrySpawn(data, area)) break;
        }
    }
```

- [ ] **Step 3: `SpatialHashGrid` dùng bán kính lớn nhất của frame**
  1. Thay dòng

```csharp
    private readonly float maxEnemyRadius = 0.5f; //tmp
```

  bằng

```csharp
    private float _maxEnemyRadius; // ban kinh lon nhat trong frame, cap nhat o AddToCell
```

  2. Trong `CollectEnemyInBound`:

```csharp
        EnemyCell cMin = WorldToCell(min - _maxEnemyRadius * Vector2.one);
        EnemyCell cMax = WorldToCell(max + _maxEnemyRadius * Vector2.one);
```

  3. Ở đầu `AddToCell`:

```csharp
        if (enemy.BodyRadius > _maxEnemyRadius) _maxEnemyRadius = enemy.BodyRadius;
```

  4. Ở đầu `ClearBuckets`:

```csharp
        _maxEnemyRadius = 0f;
```

- [ ] **Step 4: Verify compile.**
- [ ] **Step 5: Tạo boss trong Unity**
  1. Chuột phải `Prefabs/Enemy/Zombie.prefab` → Create → Prefab Variant, đặt tên `ZombieBoss`, đặt Transform scale `(2, 2, 1)`.
  2. Duplicate `SO/EnemyData/Zombie.asset` thành `ZombieBoss.asset`, rồi đặt:
     - `Id = 100`, `DisplayName = Zombie Boss`
     - `Prefab = ZombieBoss`
     - `MaxHealth = 20000`, `Speed = 1.2`, `Damage = 25`, `BodyRadius = 0.6`
  3. Trong `Stage1`, thêm `ZombieBoss` vào `Waves[1].Bosses`.
- [ ] **Step 6: Verify khi Play.** Tạm đặt `WaveDuration = 15`.
  - Đúng lúc Console in `Wave 1` thì có **một** boss xuất hiện trên khung vàng. Không có boss nào ở wave 0 hay wave 2.
  - Boss vẫn xuất hiện khi tạm đặt `MaxEnemies = 10`, tức là cap không chặn boss.
  - Weapon và aura trúng boss cả khi tâm boss nằm sát mép cell. Bật gizmo grid để quan sát.
  - Boss bị bỏ lại phía sau thì cũng được recycle. Giết boss thì in `Kill #n: Zombie Boss`.
- [ ] **Step 7: Trả các giá trị đã chỉnh để test về như cũ, rồi commit**

```bash
git add Assets/_Game/Scripts Assets/_Game/SO Assets/_Game/Prefabs/Enemy
git commit -m "add: per-wave bosses, spatial grid uses per-frame max enemy radius"
```

---

### Task 5: Hệ thống spawn event + Ring + Cluster

**Files:**
- Create: `Assets/_Game/Scripts/Enemy/Spawning/Events/SpawnEventData.cs`
- Create: `Assets/_Game/Scripts/Enemy/Spawning/Events/RingEvent.cs`
- Create: `Assets/_Game/Scripts/Enemy/Spawning/Events/ClusterEvent.cs`
- Create: `Assets/_Game/Scripts/Enemy/Spawning/WaveEventEntry.cs`
- Modify: `Assets/_Game/Scripts/Enemy/Spawning/WaveData.cs`
- Modify: `Assets/_Game/Scripts/Enemy/Spawning/EnemySpawner.cs`
- Create (Editor): `Assets/_Game/SO/SpawnEvents/ZombieRing.asset`, `ZombieCluster.asset`

**Interfaces:**
- Consumes: `EnemyController.Spawn` (Task 1), `SpawnArea` (Task 2), `SpawnBosses` (Task 4)
- Produces:
  - `abstract class SpawnEventData : ScriptableObject`, gồm field `EnemyData Enemy`, `int Count` và hàm `abstract void Execute(EnemyController enemies, SpawnArea area)`
  - `RingEvent : SpawnEventData` (field `Radius`), `ClusterEvent : SpawnEventData` (field `Spread`)
  - `[Serializable] class WaveEventEntry { SpawnEventData Event; float Delay; float Chance; int Repeat; float RepeatInterval; }`
  - field `List<WaveEventEntry> WaveData.Events`

Spawner gọi `Execute` trực tiếp, không qua `TrySpawn`, nên event bỏ qua `MaxEnemies`. `area.Center` chính là vị trí player.

- [ ] **Step 1: Tạo `SpawnEventData.cs`**

```csharp
using UnityEngine;

// 1 loai spawn event (swarm/ring/cluster). Subclass tu quyet dinh vi tri va cach spawn.
// Spawner goi Execute truc tiep -> bo qua MaxEnemies.
public abstract class SpawnEventData : ScriptableObject
{
    public EnemyData Enemy;
    [Min(1)] public int Count = 10;

    // area.Center = vi tri player
    public abstract void Execute(EnemyController enemies, SpawnArea area);
}
```

- [ ] **Step 2: Tạo `RingEvent.cs`**

```csharp
using UnityEngine;

[CreateAssetMenu(fileName = "RingEvent", menuName = "Scriptable Objects/Spawn Events/Ring")]
public class RingEvent : SpawnEventData
{
    [Tooltip("Ban kinh vong quanh player. Phai nho hon vung giu (spawn + RecycleMargin), neu khong se bi recycle ngay")]
    public float Radius = 5f;

    // Spawn deu tren vong tron, sau do enemy duoi player binh thuong -> vong tu siet lai
    public override void Execute(EnemyController enemies, SpawnArea area)
    {
        if (Enemy == null) return;
        float step = Mathf.PI * 2f / Count;
        float startAngle = Random.value * step; // xoay ngau nhien moi lan
        for (int i = 0; i < Count; i++)
        {
            float angle = startAngle + step * i;
            Vector2 offset = new Vector2(Mathf.Cos(angle), Mathf.Sin(angle)) * Radius;
            enemies.Spawn(Enemy, area.Center + offset);
        }
    }
}
```

- [ ] **Step 3: Tạo `ClusterEvent.cs`**

```csharp
using UnityEngine;

[CreateAssetMenu(fileName = "ClusterEvent", menuName = "Scriptable Objects/Spawn Events/Cluster")]
public class ClusterEvent : SpawnEventData
{
    [Tooltip("Ban kinh cum. Spread * 2 nen nho hon RecycleMargin")]
    public float Spread = 1f;

    // Ca cum o 1 diem ngoai mep man hinh, do vao tu 1 huong
    public override void Execute(EnemyController enemies, SpawnArea area)
    {
        if (Enemy == null) return;
        Vector2 edge = area.RandomPointOnEdge();
        Vector2 outward = (edge - area.Center).normalized;
        Vector2 center = edge + outward * Spread; // day ca cum ra ngoai mep
        for (int i = 0; i < Count; i++)
        {
            enemies.Spawn(Enemy, center + Random.insideUnitCircle * Spread);
        }
    }
}
```

- [ ] **Step 4: Tạo `WaveEventEntry.cs`**

```csharp
using System;
using UnityEngine;

[Serializable]
public class WaveEventEntry
{
    public SpawnEventData Event;
    [Tooltip("Giay tinh tu dau wave")]
    public float Delay = 10f;
    [Tooltip("Xac suat moi lan kich hoat (roll rieng tung lan)")]
    [Range(0f, 1f)] public float Chance = 1f;
    [Tooltip("So lan lap them sau lan dau")]
    [Min(0)] public int Repeat = 0;
    [Tooltip("Giay giua cac lan lap")]
    public float RepeatInterval = 20f;
}
```

- [ ] **Step 5: `WaveData` thêm field.** Đặt ngay sau `Bosses`:

```csharp
    public List<WaveEventEntry> Events = new List<WaveEventEntry>();
```

- [ ] **Step 6: `EnemySpawner` lên lịch và chạy event**
  - Thêm `using System.Collections.Generic;` ở đầu file.
  - Thêm vào class:

```csharp
    private struct EventTimer
    {
        public WaveEventEntry Entry;
        public float NextTime;  // giay tinh tu dau wave
        public int Remaining;   // so lan con lai (gom lan sap toi)
    }

    private readonly List<EventTimer> _eventTimers = new List<EventTimer>();
    private float _waveStartTime;

    private void ScheduleEvents(WaveData wave)
    {
        _eventTimers.Clear();
        foreach (var entry in wave.Events)
        {
            if (entry.Event == null) continue;
            _eventTimers.Add(new EventTimer { Entry = entry, NextTime = entry.Delay, Remaining = entry.Repeat + 1 });
        }
    }

    private void TickEvents(SpawnArea area)
    {
        float waveTime = _elapsed - _waveStartTime;
        for (int i = _eventTimers.Count - 1; i >= 0; i--)
        {
            EventTimer timer = _eventTimers[i];
            if (waveTime < timer.NextTime) continue;

            if (timer.Entry.Chance > 0f && Random.value <= timer.Entry.Chance)
            {
                timer.Entry.Event.Execute(_enemies, area);
            }
            timer.Remaining--;
            timer.NextTime += Mathf.Max(timer.Entry.RepeatInterval, MinSpawnInterval);

            if (timer.Remaining <= 0) _eventTimers.RemoveAt(i);
            else _eventTimers[i] = timer;
        }
    }
```

  - `UpdateWave` sau khi sửa (ghi lại `_waveStartTime`):

```csharp
    private bool UpdateWave()
    {
        int index = Mathf.Min((int)(_elapsed / Mathf.Max(_stage.WaveDuration, 1f)), _stage.Waves.Count - 1);
        if (index == _waveIndex) return false;
        _waveIndex = index;
        _waveStartTime = _elapsed;
        _spawnTimer = Mathf.Max(_stage.Waves[index].SpawnInterval, MinSpawnInterval);
        _typeCursor = 0;
        Debug.Log($"Wave {_waveIndex}"); // tmp, sau nay thay bang UI
        return true;
    }
```

  - `Tick` sau khi sửa. Event chạy **trước** đoạn return khi `Enemies` rỗng, vì một wave có thể chỉ có event:

```csharp
    public void Tick(float dt)
    {
        if (_stage.Waves.Count == 0 || !_player.IsAlive) return;
        _elapsed += dt;
        bool waveChanged = UpdateWave();

        WaveData wave = _stage.Waves[_waveIndex];
        SpawnArea area = CurrentSpawnArea();
        _lastArea = area;
        if (waveChanged)
        {
            SpawnBosses(wave, area);
            ScheduleEvents(wave);
        }
        TickEvents(area);
        _enemies.RecycleOutside(area, area.Expand(_stage.RecycleMargin));
        if (wave.Enemies.Count == 0) return;

        FillMinimum(wave, area);

        _spawnTimer -= dt;
        if (_spawnTimer > 0f) return;
        _spawnTimer += Mathf.Max(wave.SpawnInterval, MinSpawnInterval);
        foreach (var data in wave.Enemies)
        {
            if (!TrySpawn(data, area)) break;
        }
    }
```

- [ ] **Step 7: Verify compile.**
- [ ] **Step 8: Tạo asset trong Unity**
  1. Tạo thư mục `Assets/_Game/SO/SpawnEvents`.
  2. Create → Scriptable Objects → Spawn Events → Ring, đặt tên `ZombieRing`: `Enemy = Zombie`, `Count = 16`, `Radius = 5`.
  3. Create → Scriptable Objects → Spawn Events → Cluster, đặt tên `ZombieCluster`: `Enemy = Zombie`, `Count = 12`, `Spread = 1`.
  4. Trong `Stage1`:
     - `Waves[0].Events`: `{ZombieCluster, Delay 5, Chance 1, Repeat 2, RepeatInterval 4}`
     - `Waves[1].Events`: `{ZombieRing, Delay 3, Chance 1, Repeat 0}`
- [ ] **Step 9: Verify khi Play.** Tạm đặt `WaveDuration = 15`.
  - Ở giây 5, 9 và 13 có một cụm khoảng 12 zombie đổ vào từ **một** hướng ngoài mép màn hình. Mỗi lần là một hướng ngẫu nhiên.
  - Khoảng 3 giây sau khi vào `Wave 1`, có 16 zombie xếp thành vòng quanh player và siết dần vào.
  - Tạm đặt `Chance = 0` cho entry `ZombieCluster` thì không còn cụm nào xuất hiện.
  - Tạm đặt `MaxEnemies = 10` thì cluster và ring vẫn spawn đủ số lượng, tức là cap không chặn event.
- [ ] **Step 10: Trả các giá trị đã chỉnh để test về như cũ, rồi commit**

```bash
git add Assets/_Game/Scripts/Enemy/Spawning Assets/_Game/SO/SpawnEvents Assets/_Game/SO/StageData
git commit -m "add: spawn event system (delay/chance/repeat) with Ring and Cluster events"
```

---

### Task 6: Swarm event (bay thẳng, bay qua rồi huỷ)

**Files:**
- Modify: `Assets/_Game/Scripts/Enemy/EnemySpawnContext.cs` (viết lại)
- Modify: `Assets/_Game/Scripts/Enemy/EnemyView.cs`
- Modify: `Assets/_Game/Scripts/Enemy/EnemyController.cs` (`Spawn`, thêm `SpawnStraight`, `RecycleOutside`)
- Create: `Assets/_Game/Scripts/Enemy/Spawning/Events/SwarmEvent.cs`
- Create (Editor): `Assets/_Game/SO/SpawnEvents/ZombieSwarm.asset`

**Interfaces:**
- Consumes:
  - `SpawnEventData` (Task 5)
  - `EnemyController.RemoveAt` (Task 1)
  - `RecycleOutside` (Task 3)
- Produces:
  - `EnemySpawnContext(Vector3 playerPosition, Vector2 fixedDirection, float fixedSpeed)`
  - `bool EnemyView.MovesStraight`, `Vector2 EnemyView.MoveDirection`
  - `EnemyView EnemyController.SpawnStraight(EnemyData data, Vector2 position, Vector2 direction, float speed)`
  - `SwarmEvent : SpawnEventData` (field `Speed`, `Width`, `Depth`)

**Quy tắc huỷ swarm:** enemy bay thẳng thì không recycle. Khi nó ra ngoài vùng giữ **và** đang bay ra xa player (`dot(pos - center, dir) > 0`, tức là đã bay qua player), controller gọi `RemoveAt` để trả về pool, **không** bắn `EnemyDied`. Nhờ điều kiện "đã bay qua", những con vừa spawn ở phía sau mép màn hình không bị huỷ ngay.

- [ ] **Step 1: Viết lại `EnemySpawnContext.cs`**

```csharp
using UnityEngine;

public struct EnemySpawnContext
{
    public Vector3 PlayerPosition;
    public Vector2 FixedDirection; // khac zero = bay thang theo huong nay, khong duoi player (swarm)
    public float FixedSpeed;       // dung thay Stats.Speed khi co FixedDirection

    public EnemySpawnContext(Vector3 playerPosition)
    {
        PlayerPosition = playerPosition;
        FixedDirection = Vector2.zero;
        FixedSpeed = 0f;
    }

    public EnemySpawnContext(Vector3 playerPosition, Vector2 fixedDirection, float fixedSpeed)
    {
        PlayerPosition = playerPosition;
        FixedDirection = fixedDirection.normalized;
        FixedSpeed = fixedSpeed;
    }
}
```

- [ ] **Step 2: `EnemyView` thêm chế độ bay thẳng**
  1. Đổi tên field `_directionTowardPlayer` thành `_moveDirection` trong **toàn bộ** file, dùng Rename của Rider hoặc IDE. Field này được dùng trong `Tick`, `Move`, `FlipSprite` và `ApplyKnockback`.
  2. Thêm field và property ngay dưới `private Vector2 _moveDirection;`:

```csharp
    private Vector2 _fixedDirection; // khac zero = bay thang (swarm)
    private float _fixedSpeed;

    public bool MovesStraight => _fixedDirection != Vector2.zero;
    public Vector2 MoveDirection => _moveDirection;
```

  3. Trong `Init`, ngay sau dòng `_playerPosition = context.PlayerPosition; ...`, thêm:

```csharp
        _fixedDirection = context.FixedDirection;
        _fixedSpeed = context.FixedSpeed;
```

  4. Trong `Tick`, thay dòng `_moveDirection = ( _playerPosition - transform.position).normalized;` bằng:

```csharp
        _moveDirection = MovesStraight ? _fixedDirection : (Vector2)(_playerPosition - transform.position).normalized;
```

  5. Trong `Move`, thay dòng `Vector2 displacement = ...` bằng:

```csharp
        float speed = MovesStraight ? _fixedSpeed : _model.Speed;
        Vector2 displacement = ((_moveDirection * speed + _knockbackVelocity )* deltaTime)  + overlapPushForce * sepDt;
```

- [ ] **Step 3: `EnemyController` thêm `SpawnStraight` và tách phần spawn chung.** Thay hàm `Spawn` hiện tại bằng:

```csharp
    public EnemyView Spawn(EnemyData data, Vector2 position)
    {
        return SpawnWithContext(data, position, new EnemySpawnContext(_playerController.PlayerPosition));
    }

    // Swarm: bay thang theo direction voi speed, khong duoi player, khong recycle
    public EnemyView SpawnStraight(EnemyData data, Vector2 position, Vector2 direction, float speed)
    {
        return SpawnWithContext(data, position, new EnemySpawnContext(_playerController.PlayerPosition, direction, speed));
    }

    private EnemyView SpawnWithContext(EnemyData data, Vector2 position, EnemySpawnContext context)
    {
        EnemyView enemyView = ObjectPoolingManager.Instance.SpawnObject<EnemyView>(data.Prefab, position, Quaternion.identity,
            ObjectPoolingManager.PoolType.Enemy);
        if (enemyView == null) return null;
        enemyView.Init(data, context);
        _enemies.Add(enemyView);
        return enemyView;
    }
```

  Thay `RecycleOutside` bằng:

```csharp
    // Enemy ra ngoai keepArea:
    //  - duoi player -> dua sang canh doi dien cua spawnArea (kieu VS)
    //  - bay thang (swarm) da bay qua player -> tra ve pool, khong ban EnemyDied
    public void RecycleOutside(SpawnArea spawnArea, SpawnArea keepArea)
    {
        for (int i = _enemies.Count - 1; i >= 0; i--)
        {
            EnemyView enemy = _enemies[i];
            if (!enemy.IsAlive || keepArea.Contains(enemy.Position)) continue;

            if (!enemy.MovesStraight)
            {
                enemy.Teleport(spawnArea.OppositeEdgePoint(enemy.Position));
                continue;
            }
            // chi huy khi dang bay ra xa player, tranh huy luc vua spawn sau mep
            if (Vector2.Dot(enemy.Position - spawnArea.Center, enemy.MoveDirection) > 0f) RemoveAt(i);
        }
    }
```

- [ ] **Step 4: Tạo `SwarmEvent.cs`**

```csharp
using UnityEngine;

[CreateAssetMenu(fileName = "SwarmEvent", menuName = "Scriptable Objects/Spawn Events/Swarm")]
public class SwarmEvent : SpawnEventData
{
    [Tooltip("Toc do bay thang (thay cho Stats.Speed)")]
    public float Speed = 4f;
    [Tooltip("Be ngang ca dan (vuong goc huong bay)")]
    public float Width = 3f;
    [Tooltip("Be dai ca dan (doc huong bay, keo ve phia sau diem xuat phat)")]
    public float Depth = 2f;

    // Ca dan xuat phat tu 1 diem tren canh, bay song song qua vi tri player luc spawn
    public override void Execute(EnemyController enemies, SpawnArea area)
    {
        if (Enemy == null) return;
        Vector2 start = area.RandomPointOnEdge();
        Vector2 dir = (area.Center - start).normalized;
        Vector2 side = new Vector2(-dir.y, dir.x);
        for (int i = 0; i < Count; i++)
        {
            Vector2 pos = start
                          + side * Random.Range(-Width * 0.5f, Width * 0.5f)
                          - dir * Random.Range(0f, Depth);
            enemies.SpawnStraight(Enemy, pos, dir, Speed);
        }
    }
}
```

- [ ] **Step 5: Verify compile.**
- [ ] **Step 6: Tạo asset trong Unity**
  1. Create → Scriptable Objects → Spawn Events → Swarm, đặt tên `ZombieSwarm` trong `SO/SpawnEvents`: `Enemy = Zombie`, `Count = 15`, `Speed = 4`, `Width = 3`, `Depth = 2`.
  2. Trong `Stage1`, thêm vào `Waves[1].Events`: `{ZombieSwarm, Delay 6, Chance 1, Repeat 1, RepeatInterval 5}`.
- [ ] **Step 7: Verify khi Play.** Tạm đặt `WaveDuration = 15`.
  - Khoảng 6 giây và 11 giây sau khi vào `Wave 1`, mỗi lần có một đàn 15 zombie từ một cạnh bay **thẳng** qua chỗ player đứng lúc chúng xuất hiện. Đàn không đổi hướng khi player chạy, sprite quay theo hướng bay.
  - Đàn bay qua khỏi khung cam thì biến mất, số enemy active giảm đi tương ứng. Lúc này **không** có dòng `Kill #` nào.
  - Giết một con trong đàn thì có dòng `Kill #` như bình thường.
  - Đàn vừa xuất hiện không bị huỷ ngay, kể cả những con nằm sau mép màn hình.
  - Enemy thường vẫn đuổi player và vẫn được recycle như Task 3.
- [ ] **Step 8: Trả các giá trị đã chỉnh để test về như cũ, rồi commit**

```bash
git add Assets/_Game/Scripts/Enemy Assets/_Game/SO/SpawnEvents Assets/_Game/SO/StageData
git commit -m "add: Swarm spawn event with straight-line movement, despawn after passing player"
```

---

### Task 7: Prewarm pool enemy

**Files:**
- Modify: `Assets/_Game/Scripts/Core/ObjectPoolingManager.cs`
- Modify: `Assets/_Game/Scripts/Enemy/Spawning/StageData.cs`
- Modify: `Assets/_Game/Scripts/Enemy/Spawning/EnemySpawner.cs` (constructor, thêm `Prewarm`)

**Interfaces:**
- Consumes: `WaveData.Enemies`, `.Bosses`, `.Events` (Task 2, 4, 5); `SpawnEventData.Enemy` (Task 5)
- Produces:
  - `void ObjectPoolingManager.Prewarm(GameObject prefab, int count, PoolType poolType)`
  - field `int StageData.PrewarmPerType`

**Vì sao cần:** chưa prewarm thì `Instantiate` dồn vào cùng một frame khi `FillMinimum` spawn bù, khi sang wave mới, hoặc khi một event spawn 15–20 con cùng lúc, và gây giật.

- [ ] **Step 1: `ObjectPoolingManager` thêm `Prewarm`.** Đặt ngay sau hàm `SpawnObject(GameObject, ...)`:

```csharp
    // Tao san count object trong pool (inactive) de tranh Instantiate giua game
    public void Prewarm(GameObject prefab, int count, PoolType poolType)
    {
        if (!_prefabs2Pool.ContainsKey(prefab))
        {
            CreatePool(prefab, poolType);
        }

        ObjectPool<GameObject> pool = _prefabs2Pool[prefab];
        int missing = count - pool.CountInactive;
        if (missing <= 0) return;

        List<GameObject> temp = new List<GameObject>(missing); // chi chay luc load
        for (int i = 0; i < missing; i++) temp.Add(pool.Get());
        foreach (var obj in temp) pool.Release(obj);
    }
```

- [ ] **Step 2: `StageData` thêm field.** Đặt ngay sau `RecycleMargin`:

```csharp
    [Tooltip("So instance tao san cho moi loai enemy xuat hien trong stage")]
    public int PrewarmPerType = 30;
```

- [ ] **Step 3: `EnemySpawner` prewarm khi khởi tạo.** File đã có `using System.Collections.Generic;` từ Task 5.
  - Ở cuối constructor, gọi `Prewarm();`.
  - Thêm hàm:

```csharp
    private void Prewarm()
    {
        HashSet<GameObject> prefabs = new HashSet<GameObject>(); // chi chay 1 lan luc khoi tao
        foreach (var wave in _stage.Waves)
        {
            foreach (var data in wave.Enemies) if (data != null) prefabs.Add(data.Prefab);
            foreach (var data in wave.Bosses) if (data != null) prefabs.Add(data.Prefab);
            foreach (var entry in wave.Events)
            {
                if (entry.Event != null && entry.Event.Enemy != null) prefabs.Add(entry.Event.Enemy.Prefab);
            }
        }

        foreach (var prefab in prefabs)
        {
            ObjectPoolingManager.Instance.Prewarm(prefab, _stage.PrewarmPerType, ObjectPoolingManager.PoolType.Enemy);
        }
    }
```

- [ ] **Step 4: Verify compile.**
- [ ] **Step 5: Verify khi Play**
  - Ngay khi vào Play, `ObjectPool/Enemy` có khoảng 30 instance mỗi prefab (Zombie, Shooter, ZombieBoss); những con chưa dùng ở trạng thái inactive.
  - Mở Profiler (CPU), tạm đặt `WaveDuration = 15`. Lúc sang wave 1 và lúc swarm hoặc ring xuất hiện không có spike `Instantiate`, miễn là số con cùng loại chưa vượt 30.
  - Enemy lấy từ prewarm vẫn chạy đúng: đuổi theo player, nháy trắng khi trúng đòn, chết và quay về pool, và không con nào bị trắng.
- [ ] **Step 6: Trả các giá trị đã chỉnh để test về như cũ, rồi commit**

```bash
git add Assets/_Game/Scripts Assets/_Game/SO/StageData
git commit -m "add: prewarm enemy pools from stage data (waves, bosses, events)"
```

---

## Ngoài phạm vi (ghi lại để làm sau)

- **Curse / độ khó:** hệ số nhân vào HP, speed, số lượng và tần suất spawn.
- **Wave cuối / Reaper:** hiện tại hết list thì giữ wave cuối mãi.
- **XP gem / UI kill:** thay phần log trong `GameBootstrap.HandleEnemyDied`.
- **Ring đứng yên + lifetime** (kiểu vòng hoa của VS): cần thêm chế độ đứng yên và thời gian sống.
- **Separation của boss:** `GetNeighbours` chỉ xét 3x3 cell (kích thước cell = 1), nên boss có `BodyRadius` lớn hơn 0.5 sẽ đẩy tách không đều với enemy ở cell xa hơn.
- **Reference cũ tới enemy đã về pool:** `HomingProjectile` có thể còn giữ target là enemy đã bị swarm despawn hoặc đã chết, rồi bám theo một enemy khác khi object đó được tái dùng.

# XP Gem + Level Up + Chọn nâng cấp — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Giết quái rơi gem XP, nhặt bằng magnet, lên level, pause và chọn 1 trong 3 nâng cấp vũ khí.

**Architecture:** Plain C# controllers tick trong `GameBootstrap` (cùng pattern EnemyController). `PlayerExperience` giữ level/XP và bắn event; `GemController` + `GemView` (pooled) xử lý rơi/hút/nhặt; `UpgradeController` nghe `LeveledUp`, dựng `IUpgradeOption`, pause bằng `Time.timeScale`. UI do người dùng tự làm; plan chỉ thêm hotkey debug 1/2/3 + log.

**Tech Stack:** Unity 6, C# 9, UnityEngine.Pool (qua `ObjectPoolingManager`), Input System (`Keyboard.current`) cho hotkey debug.

**Spec:** `Docs/superpowers/specs/2026-10-26-xp-levelup-design.md`

## Global Constraints
- Comment code bằng tiếng Việt không dấu, ngắn, giống code hiện có.
- File `.cs` dùng CRLF. Sau khi tạo file mới chạy: `python -c "import sys;p=sys.argv[1];d=open(p,'rb').read().replace(b'\r\n',b'\n').replace(b'\n',b'\r\n');open(p,'wb').write(d)" <file>`
- Không cấp phát bộ nhớ mỗi frame trong `Tick` (không LINQ, không lambda, không `new` list).
- Không có unit test. Kiểm tra = compile sạch: `python .git/sdd/compile-check.py` → phải in `Build succeeded.` và `0 Error(s)`; phần Play mode do người dùng chạy trong Editor.
- **Không commit.** Người dùng tự review và commit. Để mọi thay đổi ở working tree.
- Không đụng `Assets/_Game/Scripts/Weapon/Weapon.cs` (người dùng có thay đổi riêng) và file `.unity`/`.asset`.
- Giá trị mặc định: `FirstLevelXp = 5`, Brackets `[{20,10},{40,13}]`, `FinalStep = 16`, `MaxWeaponSlots = 6`, `ChoicesPerLevel = 3`, `MaxGems = 300`, `PickupRange = 1.5`.
- Tick order trong `GameBootstrap.Update`: player → spawner → enemy → gem → weapon → projectile.

---

### Task 0: Branch
- [ ] `git switch -c dev/xp-levelup` (từ `dev/enemy-spawner` hiện tại; các file spec/plan untracked đi theo).

---

### Task 1: Dữ liệu XP + PlayerExperience

**Files:**
- Modify: `Assets/_Game/Scripts/Enemy/EnemyData.cs`
- Modify: `Assets/_Game/Scripts/Player/PlayerStats.cs`
- Create: `Assets/_Game/Scripts/Player/LevelingData.cs`
- Create: `Assets/_Game/Scripts/Player/PlayerExperience.cs`
- Modify: `Assets/_Game/Scripts/Player/PlayerController.cs`
- Modify: `Assets/_Game/Scripts/Core/GameBootstrap.cs`

**Interfaces:**
- Produces: `EnemyData.XpValue : float`; `PlayerStats.PickupRange : float`; `LevelingData` (fields bên dưới, `float StepFor(int level)`); `PlayerExperience` (`Level`, `CurrentXp`, `XpToNextLevel`, `PendingLevelUps`, `Add(float)`, `ConsumePending()`, `ClearPending()`, events `XpChanged(float current, float toNext)`, `LeveledUp(int level)`); `PlayerController.Experience : PlayerExperience`, `PlayerController.PickupRange : float`; ctor `PlayerController(PlayerView, PlayerStats, LevelingData)`; `GameBootstrap.Experience : PlayerExperience`.

- [ ] **Step 1: `EnemyData` thêm XP** — thêm sau field `RangedAttack`:

```csharp
    [Header("Reward")]
    public float XpValue = 1f; // XP gem roi ra khi chet, <= 0 = khong roi
```

- [ ] **Step 2: `PlayerStats` thêm magnet** — thêm sau `HitInvulnerability`:

```csharp
    public float PickupRange = 1.5f;         // gem vao tam nay thi bi hut ve player
```

- [ ] **Step 3: Tạo `LevelingData.cs`**

```csharp
using System;
using System.Collections.Generic;
using UnityEngine;

[CreateAssetMenu(fileName = "LevelingData", menuName = "Scriptable Objects/LevelingData")]
public class LevelingData : ScriptableObject
{
    [Serializable]
    public struct XpBracket
    {
        public int UpToLevel; // ap dung cho level <= UpToLevel
        [Min(0f)] public float Step;
    }

    [Header("XP")]
    [Min(1f)] public float FirstLevelXp = 5f; // lv1 -> lv2
    public XpBracket[] Brackets =
    {
        new XpBracket { UpToLevel = 20, Step = 10f },
        new XpBracket { UpToLevel = 40, Step = 13f },
    };
    [Min(0f)] public float FinalStep = 16f; // sau bracket cuoi

    [Header("Upgrade")]
    [Min(1)] public int MaxWeaponSlots = 6;
    [Min(1)] public int ChoicesPerLevel = 3;
    public List<WeaponData> AvailableWeapons = new List<WeaponData>(); // gom ca vu khi khoi dau de con len cap

    // XP them vao nguong khi vua len level nay (level >= 2)
    public float StepFor(int level)
    {
        foreach (var bracket in Brackets)
        {
            if (level <= bracket.UpToLevel) return bracket.Step;
        }
        return FinalStep;
    }
}
```

- [ ] **Step 4: Tạo `PlayerExperience.cs`**

```csharp
using System;

public class PlayerExperience
{
    private readonly LevelingData _data;
    private readonly PlayerStats _stats;

    public int Level { get; private set; } = 1;
    public float CurrentXp { get; private set; }
    public float XpToNextLevel { get; private set; }
    public int PendingLevelUps { get; private set; } // so lan chon nang cap con no

    public event Action<float, float> XpChanged; // current, toNext
    public event Action<int> LeveledUp;          // level moi

    public PlayerExperience(LevelingData data, PlayerStats stats)
    {
        _data = data;
        _stats = stats;
        XpToNextLevel = data.FirstLevelXp;
    }

    public void Add(float raw)
    {
        if (raw <= 0f) return;
        CurrentXp += raw * _stats.ExperienceGainRate;
        // 1 gem lon co the len nhieu level, xep hang vao PendingLevelUps
        while (CurrentXp >= XpToNextLevel)
        {
            CurrentXp -= XpToNextLevel;
            Level++;
            PendingLevelUps++;
            XpToNextLevel += _data.StepFor(Level);
            LeveledUp?.Invoke(Level);
        }
        XpChanged?.Invoke(CurrentXp, XpToNextLevel);
    }

    public void ConsumePending()
    {
        if (PendingLevelUps > 0) PendingLevelUps--;
    }

    // het lua chon nang cap thi bo qua cac lan con no
    public void ClearPending()
    {
        PendingLevelUps = 0;
    }
}
```

Kiểm tra công thức: Lv1→2 cần 5; Lv2→3 cần 5+10=15; Lv20→21 cần 5+19·10=195; Lv21→22 cần 195+13=208. `FirstLevelXp >= 1` nên vòng `while` luôn dừng.

- [ ] **Step 5: `PlayerController`** — thêm property, đổi ctor:

```csharp
    public PlayerExperience Experience { get; private set; }
    public float PickupRange => _playerStats.PickupRange;
```

```csharp
    public PlayerController(PlayerView playerView, PlayerStats playerStats, LevelingData levelingData)
    {
        _playerStats = playerStats;
        _player = new Player(playerStats);
        Experience = new PlayerExperience(levelingData, playerStats);
        _playerView = playerView;
        playerView.InitStat(_player);
        PlayerPosition = playerView.Position;
    }
```

- [ ] **Step 6: `GameBootstrap`** — thêm field cạnh `_stage`:

```csharp
    [SerializeField] private LevelingData _levelingData;
```

property (dưới các field private):

```csharp
    public PlayerExperience Experience => _playerController?.Experience; // cho UI
```

Trong `Start`, thay dòng tạo `_playerController`:

```csharp
        if (_levelingData == null)
        {
            Debug.LogError("GameBootstrap: chua gan LevelingData, dung gia tri mac dinh");
            _levelingData = ScriptableObject.CreateInstance<LevelingData>();
        }
        _playerController = new PlayerController(_playerView, _playerStats, _levelingData);
```

- [ ] **Step 7: CRLF + compile** — chạy lệnh CRLF cho 2 file mới, rồi `python .git/sdd/compile-check.py`. Expected: `Build succeeded.`, `0 Error(s)`.

---

### Task 2: Gem rơi, hút, nhặt

**Files:**
- Modify: `Assets/_Game/Scripts/Core/ObjectPoolingManager.cs`
- Create: `Assets/_Game/Scripts/Pickup/GemSettings.cs`
- Create: `Assets/_Game/Scripts/Pickup/GemView.cs`
- Create: `Assets/_Game/Scripts/Pickup/GemController.cs`
- Modify: `Assets/_Game/Scripts/Core/GameBootstrap.cs`

**Interfaces:**
- Consumes (Task 1): `EnemyData.XpValue`, `PlayerController.PickupRange`, `PlayerController.Radius`, `PlayerController.Position`, `PlayerController.IsAlive`, `PlayerController.Experience`, `PlayerExperience.Add(float)`. Có sẵn: `EnemyController.EnemyDied : Action<EnemyDeathInfo>` (`info.Data`, `info.Position`), `ObjectPoolingManager.Instance.SpawnObject<T>(prefab, pos, rot, poolType)`, `.DespawnObject(go, poolType)`, `.Prewarm(prefab, count, poolType)`.
- Produces: `ObjectPoolingManager.PoolType.Pickup`; `GemSettings` (`Tiers`, `StoragePrefab`, `MaxGems`, `AttractStartSpeed`, `AttractAcceleration`, `PrewarmPerTier`, `GameObject PrefabFor(float)`); `GemView`; `GemController(GemSettings, PlayerController, PlayerExperience)` với `Drop(Vector2, float)`, `Tick(float)`, `AttractAll()`, `ActiveCount`.

- [ ] **Step 1: `ObjectPoolingManager` thêm pool Pickup**
  - Field: thêm `private GameObject _pickupHolder;` ngay dưới `private GameObject _fxHolder;`
  - Enum `PoolType`: thêm `Pickup` sau `Fx` (nhớ dấu phẩy sau `Fx`).
  - `SetUpEmpties`: thêm sau khối `_fxHolder`:

```csharp
        _pickupHolder = new GameObject("Pickup");
        _pickupHolder.transform.SetParent(_emptyHolder.transform);
```

  - `GetParentTransform`: thêm trước `default:`:

```csharp
            case PoolType.Pickup:
                return _pickupHolder;
```

- [ ] **Step 2: Tạo `Pickup/GemSettings.cs`**

```csharp
using System;
using UnityEngine;

[CreateAssetMenu(fileName = "GemSettings", menuName = "Scriptable Objects/GemSettings")]
public class GemSettings : ScriptableObject
{
    [Serializable]
    public struct GemTier
    {
        public float MinValue; // gem co value >= MinValue dung prefab nay
        public GameObject Prefab;
    }

    [Tooltip("Sap xep MinValue tang dan, vd 0 / 5 / 25")]
    public GemTier[] Tiers = new GemTier[3];
    [Tooltip("Gem tich tru khi vuot MaxGems; de trong thi dung prefab theo tier")]
    public GameObject StoragePrefab;
    [Min(1)] public int MaxGems = 300;

    [Header("Hut")]
    [Min(0f)] public float AttractStartSpeed = 2f;
    [Min(0f)] public float AttractAcceleration = 20f;

    [Min(0)] public int PrewarmPerTier = 50;

    // tier cao nhat ma value dat duoc; khong tier nao dat thi lay prefab dau tien
    public GameObject PrefabFor(float value)
    {
        GameObject result = null;
        GameObject first = null;
        foreach (var tier in Tiers)
        {
            if (tier.Prefab == null) continue;
            if (first == null) first = tier.Prefab;
            if (value >= tier.MinValue) result = tier.Prefab;
        }
        return result != null ? result : first;
    }
}
```

- [ ] **Step 3: Tạo `Pickup/GemView.cs`**

```csharp
using UnityEngine;

public class GemView : MonoBehaviour, IPoolable
{
    public float Value { get; private set; }
    public bool IsAttracted { get; private set; }
    public float Speed { get; private set; }
    public Vector2 Position => transform.position;

    public void Init(float value)
    {
        Value = value;
        IsAttracted = false;
        Speed = 0f;
    }

    public void AddValue(float value)
    {
        Value += value;
    }

    // da bi hut thi bay ve player mai, khong dung lai
    public void Attract(float startSpeed)
    {
        if (IsAttracted) return;
        IsAttracted = true;
        Speed = startSpeed;
    }

    // bay ve target, tra true khi cham
    public bool MoveToward(Vector2 target, float acceleration, float pickupDistance, float deltaTime)
    {
        Speed += acceleration * deltaTime;
        Vector2 next = Vector2.MoveTowards(Position, target, Speed * deltaTime);
        transform.position = next;
        return (target - next).sqrMagnitude <= pickupDistance * pickupDistance;
    }
}
```

- [ ] **Step 4: Tạo `Pickup/GemController.cs`**

```csharp
using System.Collections.Generic;
using UnityEngine;

public class GemController
{
    private readonly GemSettings _settings;
    private readonly PlayerController _player;
    private readonly PlayerExperience _experience;
    private readonly List<GemView> _gems = new List<GemView>();
    private GemView _storageGem; // gom XP khi vuot MaxGems, khong tinh vao cap

    public int ActiveCount => _gems.Count;

    public GemController(GemSettings settings, PlayerController player, PlayerExperience experience)
    {
        _settings = settings;
        _player = player;
        _experience = experience;
        Prewarm();
    }

    private void Prewarm()
    {
        foreach (var tier in _settings.Tiers)
        {
            if (tier.Prefab != null)
                ObjectPoolingManager.Instance.Prewarm(tier.Prefab, _settings.PrewarmPerTier, ObjectPoolingManager.PoolType.Pickup);
        }
        if (_settings.StoragePrefab != null)
            ObjectPoolingManager.Instance.Prewarm(_settings.StoragePrefab, 1, ObjectPoolingManager.PoolType.Pickup);
    }

    public void Drop(Vector2 position, float value)
    {
        if (value <= 0f) return;
        if (_gems.Count < _settings.MaxGems)
        {
            GemView gem = Spawn(_settings.PrefabFor(value), position, value);
            if (gem != null) _gems.Add(gem);
            return;
        }

        if (_storageGem != null)
        {
            _storageGem.AddValue(value);
            return;
        }
        GameObject prefab = _settings.StoragePrefab != null ? _settings.StoragePrefab : _settings.PrefabFor(value);
        _storageGem = Spawn(prefab, position, value);
    }

    // item magnet sau nay: hut het gem tren map
    public void AttractAll()
    {
        for (int i = 0; i < _gems.Count; i++) _gems[i].Attract(_settings.AttractStartSpeed);
        if (_storageGem != null) _storageGem.Attract(_settings.AttractStartSpeed);
    }

    public void Tick(float deltaTime)
    {
        if (!_player.IsAlive) return;
        Vector2 playerPos = _player.Position;
        float rangeSqr = _player.PickupRange * _player.PickupRange;
        float pickupDistance = _player.Radius;

        for (int i = _gems.Count - 1; i >= 0; i--)
        {
            GemView gem = _gems[i];
            if (!TickGem(gem, playerPos, rangeSqr, pickupDistance, deltaTime)) continue;
            _gems[i] = _gems[^1];
            _gems.RemoveAt(_gems.Count - 1);
            Collect(gem);
        }

        if (_storageGem != null && TickGem(_storageGem, playerPos, rangeSqr, pickupDistance, deltaTime))
        {
            GemView storage = _storageGem;
            _storageGem = null;
            Collect(storage);
        }
    }

    // true = da cham player
    private bool TickGem(GemView gem, Vector2 playerPos, float rangeSqr, float pickupDistance, float deltaTime)
    {
        if (!gem.IsAttracted)
        {
            if ((playerPos - gem.Position).sqrMagnitude > rangeSqr) return false;
            gem.Attract(_settings.AttractStartSpeed);
        }
        return gem.MoveToward(playerPos, _settings.AttractAcceleration, pickupDistance, deltaTime);
    }

    private GemView Spawn(GameObject prefab, Vector2 position, float value)
    {
        if (prefab == null) return null;
        GemView gem = ObjectPoolingManager.Instance.SpawnObject<GemView>(prefab, position, Quaternion.identity,
            ObjectPoolingManager.PoolType.Pickup);
        if (gem == null) return null;
        gem.Init(value);
        return gem;
    }

    // go khoi list truoc roi moi cong XP (Add co the ban LeveledUp -> pause)
    private void Collect(GemView gem)
    {
        float value = gem.Value;
        ObjectPoolingManager.Instance.DespawnObject(gem.gameObject, ObjectPoolingManager.PoolType.Pickup);
        _experience.Add(value);
    }
}
```

- [ ] **Step 5: `GameBootstrap` nối gem**
  - Field cạnh `_levelingData`: `[SerializeField] private GemSettings _gemSettings;`
  - Field private cạnh `_enemySpawner`: `private GemController _gemController;`
  - `Start`, ngay sau dòng `_enemyController.EnemyDied += HandleEnemyDied;`:

```csharp
        if (_gemSettings != null) _gemController = new GemController(_gemSettings, _playerController, _playerController.Experience);
        else Debug.LogError("GameBootstrap: chua gan GemSettings, gem tat");
```

  - `Update`: thêm `_gemController?.Tick(dt);` ngay sau `_enemyController.Tick(dt);`
  - `HandleEnemyDied`: thêm sau `_killCount++;`:

```csharp
        if (info.Data != null) _gemController?.Drop(info.Position, info.Data.XpValue);
```

- [ ] **Step 6: CRLF + compile** — CRLF cho 3 file mới trong `Pickup/`, rồi `python .git/sdd/compile-check.py`. Expected: `Build succeeded.`, `0 Error(s)`.

---

### Task 3: Chọn nâng cấp vũ khí

**Files:**
- Modify: `Assets/_Game/Scripts/Weapon/WeaponController.cs`
- Create: `Assets/_Game/Scripts/Upgrade/IUpgradeOption.cs`
- Create: `Assets/_Game/Scripts/Upgrade/WeaponUpgradeOption.cs`
- Create: `Assets/_Game/Scripts/Upgrade/UpgradeController.cs`
- Modify: `Assets/_Game/Scripts/Core/GameBootstrap.cs`

**Interfaces:**
- Consumes (Task 1): `LevelingData.MaxWeaponSlots`, `.ChoicesPerLevel`, `.AvailableWeapons`; `PlayerExperience.LeveledUp`, `.PendingLevelUps`, `.ConsumePending()`, `.ClearPending()`. Có sẵn: `WeaponData` (`Id`, `DisplayName`, `Icon`, `Levels[i].UpgradeDescription`, `MaxLevel`), `Weapon` (`Id`, `Level`, `IsMaxLevel`, `TryLevelUp()`).
- Produces: `WeaponController.Acquire(WeaponData)` (public), `.Count`, `.Has(string)`, `.GetWeapon(string)`; `IUpgradeOption`; `WeaponUpgradeOption`; `UpgradeController(LevelingData, PlayerExperience, WeaponController)` với `IsOffering`, `Offered`, `Choose(int)`, `Dispose()`, events `UpgradeOffered(IReadOnlyList<IUpgradeOption>)`, `UpgradeClosed`; `GameBootstrap.Upgrades : UpgradeController`.

- [ ] **Step 1: `WeaponController` mở API** — thay hàm `Acquire` cũ bằng:

```csharp
    public int Count => _weapons.Count;

    public bool Has(string id) => GetWeapon(id) != null;

    public Weapon GetWeapon(string id)
    {
        for (int i = 0; i < _weapons.Count; i++)
        {
            if (_weapons[i].Id == id) return _weapons[i];
        }
        return null;
    }

    // co roi thi len cap, chua co thi them moi
    public void Acquire(WeaponData data)
    {
        Weapon existing = GetWeapon(data.Id);
        if (existing != null)
        {
            existing.TryLevelUp();
            return;
        }
        _weapons.Add(data.CreateRunTime());
    }
```

- [ ] **Step 2: Tạo `Upgrade/IUpgradeOption.cs`**

```csharp
using UnityEngine;

// 1 lua chon tren man len level. Sau nay coin / hoi mau / passive cung implement cai nay
public interface IUpgradeOption
{
    Sprite Icon { get; }
    string Title { get; }
    string Description { get; }
    bool IsNew { get; }   // true = vu khi/item moi
    int NextLevel { get; } // level sau khi chon (moi = 1)
    void Apply();
}
```

- [ ] **Step 3: Tạo `Upgrade/WeaponUpgradeOption.cs`**

```csharp
using UnityEngine;

public class WeaponUpgradeOption : IUpgradeOption
{
    private readonly WeaponData _data;
    private readonly WeaponController _weapons;

    public Sprite Icon => _data.Icon;
    public string Title => _data.DisplayName;
    public string Description { get; }
    public bool IsNew { get; }
    public int NextLevel { get; }

    // currentLevel = 0 la chua co; caller dam bao NextLevel <= data.MaxLevel
    public WeaponUpgradeOption(WeaponData data, WeaponController weapons, int currentLevel)
    {
        _data = data;
        _weapons = weapons;
        IsNew = currentLevel == 0;
        NextLevel = currentLevel + 1;
        Description = data.Levels[NextLevel - 1].UpgradeDescription;
    }

    public void Apply()
    {
        _weapons.Acquire(_data);
    }
}
```

- [ ] **Step 4: Tạo `Upgrade/UpgradeController.cs`**

```csharp
using System;
using System.Collections.Generic;
using UnityEngine;

public class UpgradeController
{
    private readonly LevelingData _data;
    private readonly PlayerExperience _experience;
    private readonly WeaponController _weapons;
    private readonly List<IUpgradeOption> _candidates = new List<IUpgradeOption>();
    private readonly List<IUpgradeOption> _offered = new List<IUpgradeOption>();

    public bool IsOffering { get; private set; }
    public IReadOnlyList<IUpgradeOption> Offered => _offered;

    public event Action<IReadOnlyList<IUpgradeOption>> UpgradeOffered; // UI hien card
    public event Action UpgradeClosed;                                 // UI an panel

    public UpgradeController(LevelingData data, PlayerExperience experience, WeaponController weapons)
    {
        _data = data;
        _experience = experience;
        _weapons = weapons;
        _experience.LeveledUp += HandleLeveledUp;
    }

    public void Dispose()
    {
        _experience.LeveledUp -= HandleLeveledUp;
        if (IsOffering)
        {
            IsOffering = false;
            Time.timeScale = 1f;
        }
    }

    // UI goi khi bam card
    public void Choose(int index)
    {
        if (!IsOffering || index < 0 || index >= _offered.Count) return;
        _offered[index].Apply();
        _experience.ConsumePending();
        if (_experience.PendingLevelUps > 0 && TryOffer()) return;

        IsOffering = false;
        Time.timeScale = 1f;
        UpgradeClosed?.Invoke();
    }

    private void HandleLeveledUp(int level)
    {
        if (!IsOffering) TryOffer();
    }

    // true = dang mo man chon
    private bool TryOffer()
    {
        BuildCandidates();
        if (_candidates.Count == 0)
        {
            _experience.ClearPending(); // chua co fallback (coin/hoi mau)
            return false;
        }

        PickRandom();
        IsOffering = true;
        Time.timeScale = 0f;
        UpgradeOffered?.Invoke(_offered);
        return true;
    }

    private void BuildCandidates()
    {
        _candidates.Clear();
        foreach (WeaponData data in _data.AvailableWeapons)
        {
            if (data == null || data.MaxLevel < 1) continue;
            Weapon owned = _weapons.GetWeapon(data.Id);
            if (owned != null)
            {
                if (!owned.IsMaxLevel) _candidates.Add(new WeaponUpgradeOption(data, _weapons, owned.Level));
            }
            else if (_weapons.Count < _data.MaxWeaponSlots)
            {
                _candidates.Add(new WeaponUpgradeOption(data, _weapons, 0));
            }
        }
    }

    // Fisher-Yates mot phan, lay toi da ChoicesPerLevel khong trung
    private void PickRandom()
    {
        _offered.Clear();
        int count = Mathf.Min(_data.ChoicesPerLevel, _candidates.Count);
        for (int i = 0; i < count; i++)
        {
            int j = UnityEngine.Random.Range(i, _candidates.Count);
            (_candidates[i], _candidates[j]) = (_candidates[j], _candidates[i]);
            _offered.Add(_candidates[i]);
        }
    }
}
```

- [ ] **Step 5: `GameBootstrap` nối upgrade + debug**
  - Thêm `using UnityEngine.InputSystem;` ở đầu file.
  - Field private: `private UpgradeController _upgradeController;`
  - Property dưới `Experience`: `public UpgradeController Upgrades => _upgradeController; // cho UI`
  - `Start`, ngay sau dòng tạo `_weaponController`:

```csharp
        _playerController.Experience.LeveledUp += LogLevelUp;          //temp (dang ky truoc de log level truoc log lua chon)
        _upgradeController = new UpgradeController(_levelingData, _playerController.Experience, _weaponController);
        _upgradeController.UpgradeOffered += LogUpgradeOffered;        //temp: thay bang UI
```

  - `Update`: dòng đầu tiên (trước `float dt`): `DebugUpgradeInput(); //temp: thay bang UI`
  - `OnDestroy`: thêm sau dòng unsubscribe `EnemyDied`:

```csharp
        if (_upgradeController != null)
        {
            _upgradeController.UpgradeOffered -= LogUpgradeOffered;
            _upgradeController.Dispose(); // tra timeScale = 1 neu dang pause
        }
        if (_playerController != null) _playerController.Experience.LeveledUp -= LogLevelUp;
```

  - Thêm 3 hàm debug (trước `OnDrawGizmos`):

```csharp
    private void DebugUpgradeInput() //temp: phim 1/2/3 chon nang cap khi chua co UI
    {
        if (_upgradeController == null || !_upgradeController.IsOffering || Keyboard.current == null) return;
        if (Keyboard.current.digit1Key.wasPressedThisFrame) _upgradeController.Choose(0);
        else if (Keyboard.current.digit2Key.wasPressedThisFrame) _upgradeController.Choose(1);
        else if (Keyboard.current.digit3Key.wasPressedThisFrame) _upgradeController.Choose(2);
    }

    private void LogUpgradeOffered(IReadOnlyList<IUpgradeOption> options) //temp
    {
        for (int i = 0; i < options.Count; i++)
        {
            IUpgradeOption option = options[i];
            string tag = option.IsNew ? "Moi" : $"Lv {option.NextLevel}";
            Debug.Log($"[{i + 1}] {option.Title} ({tag}): {option.Description}");
        }
    }

    private void LogLevelUp(int level) //temp
    {
        Debug.Log($"Level {level}");
    }
```

- [ ] **Step 6: CRLF + compile** — CRLF cho 3 file mới trong `Upgrade/`, rồi `python .git/sdd/compile-check.py`. Expected: `Build succeeded.`, `0 Error(s)`.

---

## Việc trong Editor (người dùng)
1. `.meta` sinh cho `Scripts/Pickup/`, `Scripts/Upgrade/`, `LevelingData.cs`, `PlayerExperience.cs`.
2. 3 prefab gem `Prefabs/Pickup/GemBlue|GemGreen|GemRed` (SpriteRenderer + `GemView`). Tuỳ chọn prefab `GemStorage`.
3. `SO/Leveling/LevelingData.asset`: để mặc định, `AvailableWeapons` = FireBall, Garlick, Rock.
4. `SO/Pickup/GemSettings.asset`: Tiers `[0: GemBlue, 5: GemGreen, 25: GemRed]`, StoragePrefab = GemStorage (hoặc GemRed).
5. `XpValue`: Zombie 1, Shooter 2, ZombieBoss 30. `PlayerStats.PickupRange` = 1.5.
6. `GameBootstrap`: gán `_levelingData`, `_gemSettings`.

## Play test
1. Giết quái rơi gem đúng tier (Zombie → xanh, boss → đỏ).
2. Vào `PickupRange` gem bay về, tăng tốc; chạy xa vẫn đuổi theo.
3. Đủ 5 XP → log `Level 2`, game pause, log 3 lựa chọn; phím 1 → áp dụng, game chạy tiếp.
4. Gem đủ lên 3 level (tạm `XpValue` boss = 100) → chọn 3 lần liên tiếp.
5. Đủ 6 slot → chỉ còn lên cấp; mọi vũ khí max → không pause nữa.
6. Tạm `MaxGems = 5` → gem thứ 6 trở đi dồn vào 1 gem tích trữ; nhặt nhận đủ XP.
7. Thoát Play khi đang pause → `Time.timeScale` về 1.
8. Profiler: không GC alloc mỗi frame từ `GemController`.

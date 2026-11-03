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
    [SerializeField] private LevelingData _levelingData;
    [SerializeField] private GemSettings _gemSettings;
    [SerializeField] private Camera _camera;

    [SerializeField] private MapController _mapController;

    [SerializeField] private ObjectPoolingManager _objectPoolingManager;

    [Header("UI")]
    [SerializeField] private XpBarView _xpBarView;             // de trong = khong co thanh EXP
    [SerializeField] private UpgradeCardsView _upgradeCardsView; // de trong = khong chon duoc nang cap

    private EnemyController _enemyController;
    private EnemySpawner _enemySpawner;
    private GemController _gemController;
    private PlayerController _playerController;
    private WeaponController _weaponController;
    private UpgradeController _upgradeController;
    private ProjectileController _projectileController;

    private SpatialHashGrid _spatialHashGrid;
    private int _killCount;

    public PlayerExperience Experience => _playerController?.Experience; // cho UI
    public UpgradeController Upgrades => _upgradeController; // cho UI

    private void Start() //Havent fixing poolingmanager
    {
        _spatialHashGrid = new SpatialHashGrid(1f);
        if (_levelingData == null)
        {
            Debug.LogError("GameBootstrap: chua gan LevelingData, dung gia tri mac dinh");
            _levelingData = ScriptableObject.CreateInstance<LevelingData>();
        }
        _playerController = new PlayerController(_playerView, _playerStats, _levelingData);
        _projectileController = new ProjectileController(
            new EnemyTargetQuery(_spatialHashGrid),
            new PlayerTargetQuery(_playerController));
        _weaponController = new WeaponController(_playerController, startingWeapons,_projectileController);
        _upgradeController = new UpgradeController(_levelingData, _playerController.Experience, _weaponController);
        _enemyController = new EnemyController(_playerController, _spatialHashGrid, _projectileController);
        _enemyController.EnemyDied += HandleEnemyDied;
        if (_gemSettings != null) _gemController = new GemController(_gemSettings, _playerController, _playerController.Experience);
        else Debug.LogError("GameBootstrap: chua gan GemSettings, gem tat");
        if (_camera == null) _camera = Camera.main;
        if (_stage != null) _enemySpawner = new EnemySpawner(_stage, _enemyController, _playerController, _camera);
        else Debug.LogError("GameBootstrap: chua gan StageData, spawner tat");
        // UI nghe event cua controller -> Bind o CUOI Start: neu thieu slot UI lam Bind nem loi thi controller cua game van da tao xong.
        // UpgradeController da tao o tren nen no dang ky LeveledUp truoc XpBarView.
        if (_xpBarView != null) _xpBarView.Bind(_playerController.Experience);
        if (_upgradeCardsView != null) _upgradeCardsView.Bind(_upgradeController);
    }

    public void Update()
    {
        if (_upgradeController != null && _upgradeController.IsOffering) return; // dang chon nang cap: dung han the gioi
        float dt = Time.deltaTime;
        _playerController.Tick(dt);
        _enemySpawner?.Tick(dt);
        _enemyController.Tick(dt);
        _gemController?.Tick(dt);
        _weaponController.Tick(dt);
        _projectileController.Tick(dt);
    }

    private void OnDestroy()
    {
        if (_enemyController != null) _enemyController.EnemyDied -= HandleEnemyDied;
        if (_xpBarView != null) _xpBarView.Unbind();
        if (_upgradeCardsView != null) _upgradeCardsView.Unbind();
        if (_upgradeController != null) _upgradeController.Dispose(); // tra timeScale = 1 neu dang pause
    }

    private void HandleEnemyDied(EnemyDeathInfo info)
    {
        _killCount++;
        if (info.Data != null) _gemController?.Drop(info.Position, info.Data.XpValue);
    }

    private void OnDrawGizmos() //temp
    {
        _enemyController?.DrawGizmos();
        _enemySpawner?.DrawGizmos();
    }

}

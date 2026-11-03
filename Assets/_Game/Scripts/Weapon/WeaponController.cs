using System.Collections.Generic;
using UnityEngine;

public class WeaponController
{
    private PlayerController _playerController;
    private List<WeaponData>  _startingWeapons;
    private List<Weapon> _weapons = new List<Weapon>();

    private Player _player;
    private bool _initialized = false;
    private IProjectileService _projectileService;
    public IReadOnlyList<Weapon> Weapons => _weapons; //???

    public WeaponController(PlayerController playerController, List<WeaponData> startingWeapons,IProjectileService projectileService)
    {
        _playerController = playerController;
        _startingWeapons = startingWeapons;
        _projectileService = projectileService;
        Init(_playerController.GetPlayer());
    }
    
    public void Init(Player owner)
    {
        _player = owner;
        _weapons.Clear();
        foreach (WeaponData data in _startingWeapons)
        {
            if (data != null) Acquire(data);
        }

        _initialized = true;
    }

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
    
    public void Tick(float dt)
    {
        if (!_initialized || !_playerController.IsAlive)
        {
            return;
        }
        WeaponContext ctx = new WeaponContext(_playerController.PlayerPosition,_playerController.LastMoveDirection,_player.Stats,_projectileService,_playerController);
        float deltaTime = dt;
        for (int i = 0; i < _weapons.Count; i++)
        {
            _weapons[i].Tick(deltaTime,ctx);
        }
    }
}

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

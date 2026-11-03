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

    public event Action<IReadOnlyList<IUpgradeOption>> UpgradeOffered; // UI hien card; co the ban lien tiep (nhieu level) -> thay card, khong giu list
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

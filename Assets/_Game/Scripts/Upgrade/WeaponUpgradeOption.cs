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
    public int MaxLevel => _data.MaxLevel;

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

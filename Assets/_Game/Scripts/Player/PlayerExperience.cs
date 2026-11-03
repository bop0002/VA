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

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

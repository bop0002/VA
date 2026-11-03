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

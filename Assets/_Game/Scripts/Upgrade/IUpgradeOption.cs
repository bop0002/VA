using UnityEngine;

// 1 lua chon tren man len level. Sau nay coin / hoi mau / passive cung implement cai nay
public interface IUpgradeOption
{
    Sprite Icon { get; }
    string Title { get; }
    string Description { get; }
    bool IsNew { get; }   // true = vu khi/item moi
    int NextLevel { get; } // level sau khi chon (moi = 1)
    int MaxLevel { get; }  // so level toi da (UI ve so cham)
    void Apply();
}

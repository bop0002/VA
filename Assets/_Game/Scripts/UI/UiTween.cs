using DG.Tweening;
using UnityEngine;
using UnityEngine.UI;

// Helper DOTween dung chung cho UI.
// - SetUpdate(true): tween chay theo thoi gian that -> van chay khi game pause bang Time.timeScale = 0
//   (man chon nang cap pause game, neu khong co dong nay moi animation se dung im).
// - SetLink(owner): GameObject bi huy thi tween tu kill, khong bao loi "missing target".
public static class UiTween
{
    public static T AsUi<T>(this T tween, GameObject owner) where T : Tween
    {
        return tween.SetUpdate(true).SetLink(owner);
    }

    // Sequence = chuoi tween co moc thoi gian (Insert(t, ...) chen tai giay t, Join chay cung luc)
    public static Sequence NewSequence(GameObject owner)
    {
        return DOTween.Sequence().AsUi(owner);
    }

    // dung tween neu con chay; an toan khi tween da xong (autoKill) hoac null
    public static void Stop<T>(ref T tween) where T : Tween
    {
        if (tween != null && tween.IsActive()) tween.Kill();
        tween = null;
    }

    public static void SetAlpha(Graphic graphic, float alpha)
    {
        Color c = graphic.color;
        c.a = alpha;
        graphic.color = c;
    }
}

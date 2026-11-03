using DG.Tweening;
using TMPro;
using UnityEngine;

// Thanh EXP o day man hinh.
// Cach chay: Fill la Image kieu Tiled (lap sprite 16px), anchor min (0,0) max (ti le, 1).
// Doi anchorMax.x tu 0 -> 1 thi Fill rong tu 0 -> het thanh, Tiled tu cat vien gach cuoi.
// Script khong co Update: chi phan ung khi PlayerExperience ban event (nhat gem / len level).
public class XpBarView : MonoBehaviour
{
    [SerializeField] private RectTransform _fill;       // object Fill (Image Tiled xpbar_fill)
    [SerializeField] private TMP_Text _levelText;       // chu "LV 7" de giua thanh
    [SerializeField] private float _slideDuration = 0.15f; // truot toi gia tri moi
    [SerializeField] private float _wrapDuration = 0.12f;  // chay toi day moi lan len level

    private PlayerExperience _experience;
    private Sequence _sequence;
    private bool _sequenceHasWraps; // sequence dang chay co doan len level chua xong
    private int _pendingWraps;      // so lan len level chua ve len thanh
    private int _latestLevel;

    // GameBootstrap goi sau khi tao PlayerController
    public void Bind(PlayerExperience experience)
    {
        Unbind();
        _experience = experience;
        _experience.XpChanged += HandleXpChanged;
        _experience.LeveledUp += HandleLeveledUp;
        _pendingWraps = 0;
        _latestLevel = _experience.Level;
        SetLevelText(_latestLevel);
        SetFill(Ratio(_experience.CurrentXp, _experience.XpToNextLevel));
    }

    public void Unbind()
    {
        UiTween.Stop(ref _sequence);
        if (_experience == null) return;
        _experience.XpChanged -= HandleXpChanged;
        _experience.LeveledUp -= HandleLeveledUp;
        _experience = null;
    }

    private void OnDestroy()
    {
        Unbind();
    }

    // ban truoc XpChanged (PlayerExperience.Add: len level trong vong lap roi moi bao XP)
    private void HandleLeveledUp(int level)
    {
        _pendingWraps++;
        _latestLevel = level;
    }

    private void HandleXpChanged(float current, float toNext)
    {
        // sequence cu con doan len level: tua het (chu LV dung) roi chay tiep tu do
        if (_sequenceHasWraps && _sequence != null && _sequence.IsActive()) _sequence.Complete(true);
        UiTween.Stop(ref _sequence); // con lai: dung o vi tri dang hien, tween moi chay tiep tu day

        int wraps = _pendingWraps;
        _pendingWraps = 0;
        _sequenceHasWraps = wraps > 0;
        _sequence = UiTween.NewSequence(gameObject);
        for (int i = 0; i < wraps; i++)
        {
            int level = _latestLevel - (wraps - 1 - i); // level sau lan len thu i
            _sequence.Append(_fill.DOAnchorMax(new Vector2(1f, 1f), _wrapDuration));
            _sequence.AppendCallback(() =>
            {
                SetFill(0f);
                SetLevelText(level);
            });
        }
        _sequence.Append(_fill.DOAnchorMax(new Vector2(Ratio(current, toNext), 1f), _slideDuration).SetEase(Ease.OutQuad));
        _sequence.OnComplete(ClearWrapFlag);
    }

    private void ClearWrapFlag()
    {
        _sequenceHasWraps = false;
    }

    private void SetFill(float ratio)
    {
        _fill.anchorMax = new Vector2(ratio, 1f);
    }

    private void SetLevelText(int level)
    {
        _levelText.SetText("LV {0}", level); // SetText co tham so: khong tao string moi
    }

    private static float Ratio(float current, float toNext)
    {
        return toNext > 0f ? Mathf.Clamp01(current / toNext) : 0f;
    }
}

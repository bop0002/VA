using System.Collections.Generic;
using DG.Tweening;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

// Man chon nang cap: nen mo + chu LEVEL UP + 3 card truot tu duoi len. Nghe UpgradeController:
//   UpgradeOffered -> dang an: Intro (nen + chu + card)  | dang mo: chi cho card moi truot len (Enter)
//   UpgradeClosed  -> nen + chu mo dan roi an (Closing)
// Trang thai: Hidden -> Entering -> Choosing -> Leaving -> (Entering -> Choosing) | (Closing -> Hidden)
// Dat script tren object LUON BAT (UpgradeCanvas). _root la con chua toan bo noi dung, bat/tat khi hien/an
// (object bi tat tu dau thi Awake/Start khong chay, de script tren object luon bat cho chac).
// Click vao nen mo (Dim) hoac vao card trong luc card dang truot len -> tua toi cuoi (Complete).
public class UpgradeCardsView : MonoBehaviour, IPointerClickHandler
{
    private enum State { Hidden, Entering, Choosing, Leaving, Closing }

    [Header("Khung")]
    [SerializeField] private CanvasGroup _root;      // fade ca cum + bat/tat nhan chuot
    [SerializeField] private Image _dim;             // nen den full man, chan click xuong game
    [SerializeField] private float _dimAlpha = 0.55f;
    [SerializeField] private RectTransform _title;   // chu "LEVEL UP!"

    [Header("Card")]
    [SerializeField] private UpgradeCardView[] _cards = new UpgradeCardView[3]; // cung 1 cha (CardRow)
    [SerializeField] private float _slotSpacing = 360f; // khoang cach tam 2 card canh nhau
    [SerializeField] private float _slotY = -40f;       // vi tri dung yen (so voi tam CardRow)
    [SerializeField] private float _offscreenY = -900f; // vi tri duoi man hinh (truot tu day len)

    [Header("Thoi gian (giay, thoi gian that)")]
    [SerializeField] private float _dimFade = 0.2f;
    [SerializeField] private float _titlePop = 0.25f;
    [SerializeField] private float _enterTime = 0.35f;
    [SerializeField] private float _enterStagger = 0.07f;
    [SerializeField] private float _pressFlash = 0.1f;
    [SerializeField] private float _leaveTime = 0.25f;
    [SerializeField] private float _closeTime = 0.2f;

    private UpgradeController _upgrades;
    private State _state = State.Hidden;
    private Sequence _main;
    private int _activeCount;
    private int _chosenIndex;

    // GameBootstrap goi sau khi tao UpgradeController
    public void Bind(UpgradeController upgrades)
    {
        Unbind();
        _upgrades = upgrades;
        _upgrades.UpgradeOffered += HandleOffered;
        _upgrades.UpgradeClosed += HandleClosed;
        foreach (UpgradeCardView card in _cards) card.Clicked += HandleCardClicked;
        HideImmediate();
    }

    public void Unbind()
    {
        if (_upgrades == null) return;
        _upgrades.UpgradeOffered -= HandleOffered;
        _upgrades.UpgradeClosed -= HandleClosed;
        foreach (UpgradeCardView card in _cards)
        {
            if (card != null) card.Clicked -= HandleCardClicked;
        }
        _upgrades = null;
        HideImmediate();
    }

    private void OnDestroy()
    {
        Unbind();
    }

    // click vao Dim (event noi bot tu Dim len cha gan nhat co IPointerClickHandler = script nay)
    public void OnPointerClick(PointerEventData eventData)
    {
        SkipIfEntering();
    }

    // ---------- event tu controller ----------

    private void HandleOffered(IReadOnlyList<IUpgradeOption> options)
    {
        FillCards(options);
        if (_state == State.Hidden || _state == State.Closing) PlayIntro();
        else PlayEnter();
    }

    private void HandleClosed()
    {
        UiTween.Stop(ref _main);
        _state = State.Closing;
        _root.blocksRaycasts = false; // Choose da tra timeScale = 1, game chay lai: khong chan chuot nua
        _main = UiTween.NewSequence(gameObject);
        _main.Append(_root.DOFade(0f, _closeTime));
        _main.OnComplete(HideImmediate);
    }

    // ---------- event tu card ----------

    private void HandleCardClicked(UpgradeCardView card)
    {
        if (SkipIfEntering()) return;
        if (_state != State.Choosing) return;
        _chosenIndex = System.Array.IndexOf(_cards, card);
        PlayLeave();
    }

    // ---------- animation ----------

    // lan dau: nen mo hien dan, chu LEVEL UP bat ra, 3 card truot len
    private void PlayIntro()
    {
        UiTween.Stop(ref _main);
        _state = State.Entering;
        _root.gameObject.SetActive(true);
        _root.alpha = 1f;
        _root.blocksRaycasts = true;
        UiTween.SetAlpha(_dim, 0f);
        _title.localScale = Vector3.zero;
        PrepareCards();

        Sequence s = UiTween.NewSequence(gameObject);
        s.Insert(0f, _dim.DOFade(_dimAlpha, _dimFade));
        s.Insert(0f, _title.DOScale(1f, _titlePop).SetEase(Ease.OutBack));
        InsertCardsEnter(s, 0.1f);
        s.OnComplete(OnCardsSettled);
        _main = s;
    }

    // con luot level up: nen + chu giu nguyen, chi cho card moi truot len
    private void PlayEnter()
    {
        UiTween.Stop(ref _main);
        _state = State.Entering;
        PrepareCards();
        Sequence s = UiTween.NewSequence(gameObject);
        InsertCardsEnter(s, 0f);
        s.OnComplete(OnCardsSettled);
        _main = s;
    }

    // card chon chop vien trang, roi ca 3 card truot xuong
    private void PlayLeave()
    {
        UiTween.Stop(ref _main);
        _state = State.Leaving;
        Sequence s = UiTween.NewSequence(gameObject);
        for (int i = 0; i < _activeCount; i++)
        {
            UpgradeCardView c = _cards[i];
            c.Interactable = false;
            c.KillTweens();
            if (i == _chosenIndex) c.SetPressed(true);
            s.Insert(_pressFlash, c.Rect.DOAnchorPosY(_offscreenY, _leaveTime).SetEase(Ease.InBack));
        }
        s.OnComplete(CommitChoice);
        _main = s;
    }

    private void CommitChoice()
    {
        // Choose ban NGAY: UpgradeOffered (con luot -> PlayEnter) hoac UpgradeClosed (-> Closing)
        if (_upgrades != null) _upgrades.Choose(_chosenIndex);
    }

    private void InsertCardsEnter(Sequence s, float at)
    {
        for (int i = 0; i < _activeCount; i++)
        {
            UpgradeCardView c = _cards[i];
            float t = at + i * _enterStagger;
            s.Insert(t, c.Rect.DOAnchorPosY(c.SlotPosition.y, _enterTime).SetEase(Ease.OutBack));
            s.Insert(t, c.Group.DOFade(1f, _enterTime * 0.5f));
        }
    }

    // trang thai cuoi: goi khi sequence xong HOAC bi tua (Complete) -> dat lai moi thu cho chac
    private void OnCardsSettled()
    {
        UiTween.SetAlpha(_dim, _dimAlpha);
        _title.localScale = Vector3.one;
        for (int i = 0; i < _activeCount; i++)
        {
            _cards[i].SnapToSlot();
            _cards[i].Group.alpha = 1f;
            _cards[i].Interactable = true;
        }
        _state = State.Choosing;
    }

    // ---------- tien ich ----------

    private bool SkipIfEntering()
    {
        if (_state != State.Entering) return false;
        if (_main != null && _main.IsActive()) _main.Complete(true); // true: chay ca callback ben trong
        return true;
    }

    // so card = so lua chon (toi da 3), xep deu quanh giua
    private void FillCards(IReadOnlyList<IUpgradeOption> options)
    {
        _activeCount = Mathf.Min(options.Count, _cards.Length);
        float mid = (_activeCount - 1) * 0.5f;
        for (int i = 0; i < _cards.Length; i++)
        {
            bool used = i < _activeCount;
            _cards[i].gameObject.SetActive(used);
            if (!used) continue;
            _cards[i].SetSlot(new Vector2((i - mid) * _slotSpacing, _slotY));
            _cards[i].SetOption(options[i]);
        }
    }

    // card xuong duoi man hinh, trong suot, chua bam duoc
    private void PrepareCards()
    {
        for (int i = 0; i < _activeCount; i++)
        {
            UpgradeCardView c = _cards[i];
            c.KillTweens();
            c.Interactable = false;
            c.SetPressed(false);
            c.Rect.anchoredPosition = new Vector2(c.SlotPosition.x, _offscreenY);
            c.Rect.localScale = Vector3.one;
            c.Group.alpha = 0f;
        }
    }

    private void HideImmediate()
    {
        UiTween.Stop(ref _main);
        foreach (UpgradeCardView card in _cards)
        {
            if (card != null) card.KillTweens();
        }
        if (_root != null)
        {
            _root.alpha = 1f;
            _root.gameObject.SetActive(false);
        }
        _state = State.Hidden;
    }
}

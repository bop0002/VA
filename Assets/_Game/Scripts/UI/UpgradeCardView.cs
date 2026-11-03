using System;
using DG.Tweening;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

// 1 card nang cap. Tu xu ly hover (nhac len), con click thi bao cho UpgradeCardsView.
// Click/hover: EventSystem ban tia tu chuot, trung Graphic tren cung co "Raycast Target" bat,
// roi goi OnPointerEnter/Exit/Click cua script nay (script nam tren object cha cua Graphic do).
// -> Chi khung card (_frame) bat Raycast Target; icon va chu phai TAT de khong "an" click.
[RequireComponent(typeof(CanvasGroup))]
public class UpgradeCardView : MonoBehaviour, IPointerEnterHandler, IPointerExitHandler, IPointerClickHandler
{
    [Header("Khung")]
    [SerializeField] private Image _frame;           // Image Sliced, sprite card_normal
    [SerializeField] private Sprite _normalSprite;   // card_normal
    [SerializeField] private Sprite _pressedSprite;  // card_pressed (vien trang khi chon)

    [Header("Noi dung")]
    [SerializeField] private Image _icon;
    [SerializeField] private TMP_Text _title;
    [SerializeField] private TMP_Text _description;
    [SerializeField] private GameObject _newLabel;   // chu "NEW!", bat khi vu khi moi

    [Header("Hover")]
    [SerializeField] private float _hoverLift = 20f;
    [SerializeField] private float _hoverScale = 1.05f;
    [SerializeField] private float _hoverDuration = 0.12f;

    private RectTransform _rect;
    private CanvasGroup _group;
    private Vector2 _slotPos;
    private Sequence _hoverSequence;

    public event Action<UpgradeCardView> Clicked; // click trai (ke ca luc dang truot: man dung de tua)

    public RectTransform Rect => _rect != null ? _rect : _rect = (RectTransform)transform;
    public CanvasGroup Group => _group != null ? _group : _group = GetComponent<CanvasGroup>();
    public Vector2 SlotPosition => _slotPos;
    public bool Interactable { get; set; } // false = bo qua hover (dang truot / da chon)

    public void SetOption(IUpgradeOption option)
    {
        _icon.sprite = option.Icon;
        _icon.enabled = option.Icon != null;
        _title.SetText(option.Title ?? string.Empty);
        _description.SetText(option.Description ?? string.Empty);
        if (_newLabel != null) _newLabel.SetActive(option.IsNew);
    }

    public void SetSlot(Vector2 position)
    {
        _slotPos = position;
    }

    // dat ngay vao slot, het hover, khung thuong (sau khi truot xong)
    public void SnapToSlot()
    {
        KillTweens();
        Rect.anchoredPosition = _slotPos;
        Rect.localScale = Vector3.one;
        SetPressed(false);
    }

    public void SetPressed(bool pressed)
    {
        Sprite s = pressed ? _pressedSprite : _normalSprite;
        if (s != null) _frame.sprite = s;
    }

    public void KillTweens()
    {
        UiTween.Stop(ref _hoverSequence);
    }

    public void OnPointerEnter(PointerEventData eventData)
    {
        if (Interactable) Hover(true);
    }

    public void OnPointerExit(PointerEventData eventData)
    {
        if (Interactable) Hover(false);
    }

    public void OnPointerClick(PointerEventData eventData)
    {
        if (eventData.button != PointerEventData.InputButton.Left) return;
        Clicked?.Invoke(this);
    }

    private void OnDestroy()
    {
        KillTweens();
    }

    // nhac len + to ra khi hover; ve slot khi chuot ra
    private void Hover(bool on)
    {
        UiTween.Stop(ref _hoverSequence);
        Vector2 pos = on ? _slotPos + Vector2.up * _hoverLift : _slotPos;
        _hoverSequence = UiTween.NewSequence(gameObject)
            .Join(Rect.DOAnchorPos(pos, _hoverDuration))
            .Join(Rect.DOScale(on ? _hoverScale : 1f, _hoverDuration));
    }
}

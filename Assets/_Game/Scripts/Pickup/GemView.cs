using UnityEngine;

public class GemView : MonoBehaviour, IPoolable
{
    public float Value { get; private set; }
    public bool IsAttracted { get; private set; }
    public float Speed { get; private set; }
    public Vector2 Position => transform.position;

    public void Init(float value)
    {
        Value = value;
        IsAttracted = false;
        Speed = 0f;
    }

    public void AddValue(float value)
    {
        Value += value;
    }

    // da bi hut thi bay ve player mai, khong dung lai
    public void Attract(float startSpeed)
    {
        if (IsAttracted) return;
        IsAttracted = true;
        Speed = startSpeed;
    }

    // bay ve target, tra true khi cham
    public bool MoveToward(Vector2 target, float acceleration, float pickupDistance, float deltaTime)
    {
        Speed += acceleration * deltaTime;
        Vector2 next = Vector2.MoveTowards(Position, target, Speed * deltaTime);
        transform.position = next;
        return (target - next).sqrMagnitude <= pickupDistance * pickupDistance;
    }
}

# Exercise 2 – Player Movement Controller

**Course:** GAME-1343 Gaming & Simulation Programming  
**Points:** 100

## Objective

Create a Unity script that moves a player GameObject using keyboard input.

## Requirements

| Requirement | Points |
|---|---|
| A `.cs` script file is submitted | 5 |
| `using UnityEngine;` is present | 5 |
| Class inherits from `MonoBehaviour` | 10 |
| A `speed` field is declared | 10 |
| `Input.GetAxis()` or `Input.GetAxisRaw()` is used | 20 |
| Movement applied via `Transform.Translate`, `Rigidbody`, or `CharacterController` | 20 |
| `Update()` or `FixedUpdate()` method is defined | 15 |
| `Time.deltaTime` is used | 10 |
| At least one comment is present | 5 |

## Instructions

1. In Unity, create a new C# script named `PlayerController.cs`.
2. Attach it to your player GameObject (e.g., a Capsule or Cube).
3. Implement WASD / arrow-key movement.
4. Use `Time.deltaTime` so movement is frame-rate independent.
5. Expose `speed` in the Inspector (either `public float speed` or `[SerializeField] private float speed`).

## Example Starter Code

```csharp
using UnityEngine;

// Exercise 2 – Player Movement Controller
public class PlayerController : MonoBehaviour
{
    [SerializeField] private float speed = 5f;

    void Update()
    {
        // Read horizontal and vertical input axes
        float horizontal = Input.GetAxis("Horizontal");
        float vertical   = Input.GetAxis("Vertical");

        // Build movement vector and apply it
        Vector3 moveDirection = new Vector3(horizontal, 0f, vertical);
        transform.Translate(moveDirection * speed * Time.deltaTime);
    }
}
```

## Submission

```bash
python -m grader grade ./PlayerController.cs rubrics/exercise2_player_movement.json
```

# Exercise 1 – Hello Unity World

**Course:** GAME-1343 Gaming & Simulation Programming  
**Points:** 100

## Objective

Create a Unity MonoBehaviour script that:
1. Prints a greeting message to the Unity Console when the scene starts.
2. Runs some per-frame logic inside `Update()`.

## Requirements

| Requirement | Points |
|---|---|
| A `.cs` script file is submitted | 5 |
| `using UnityEngine;` is present | 10 |
| Class inherits from `MonoBehaviour` | 20 |
| `Start()` method is defined | 20 |
| `Update()` method is defined | 20 |
| `Debug.Log()` is called at least once | 15 |
| At least one comment is present | 10 |

## Instructions

1. In Unity, create a new C# script (e.g., `HelloWorld.cs`).
2. Open the script in your IDE and implement the requirements above.
3. Attach the script to a GameObject in your scene.
4. Press **Play** and confirm the message appears in the Console window.

## Example Starter Code

```csharp
using UnityEngine;

// Exercise 1 – Hello Unity World
public class HelloWorld : MonoBehaviour
{
    // Called once when the scene starts
    void Start()
    {
        Debug.Log("Hello, Unity World!");
    }

    // Called once per frame
    void Update()
    {
        // TODO: Add per-frame logic here
    }
}
```

## Submission

Submit your `.cs` file to the grader:

```bash
python -m grader grade ./HelloWorld.cs rubrics/exercise1_hello_world.json
```

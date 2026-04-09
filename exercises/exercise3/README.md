# Exercise 3 – Score Manager

**Course:** GAME-1343 Gaming & Simulation Programming  
**Points:** 100

## Objective

Create a Unity `ScoreManager` script that tracks the player's score, provides
`AddScore` / `ResetScore` methods, uses a singleton pattern or a `UnityEvent`
for broadcasting score changes, and updates a UI element.

## Requirements

| Requirement | Points |
|---|---|
| A `.cs` script file is submitted | 5 |
| `using UnityEngine;` is present | 5 |
| Class inherits from `MonoBehaviour` | 10 |
| An integer `score` field is declared | 10 |
| `AddScore()` or `AddPoints()` method is defined | 15 |
| `ResetScore()` or `ResetPoints()` method is defined | 10 |
| Singleton (`static instance`) or `UnityEvent` is used | 20 |
| UI Text / TextMeshPro is updated with the score | 15 |
| At least one comment is present | 5 |
| Code is wrapped in a namespace | 5 |

## Instructions

1. In Unity, add the **TextMeshPro** package (Window → Package Manager).
2. Add a `TextMeshProUGUI` element to your Canvas and name it `ScoreText`.
3. Create `ScoreManager.cs` and attach it to an empty `GameManager` GameObject.
4. Wire up the `scoreText` reference in the Inspector.
5. Call `ScoreManager.instance.AddScore(10)` from a collision script to
   increase the score.

## Example Starter Code

```csharp
using UnityEngine;
using TMPro;

// Exercise 3 – Score Manager
namespace MyGame
{
    public class ScoreManager : MonoBehaviour
    {
        // Singleton instance
        public static ScoreManager instance;

        [SerializeField] private TMP_Text scoreText;

        private int score = 0;

        void Awake()
        {
            // Enforce singleton
            if (instance == null)
                instance = this;
            else
                Destroy(gameObject);
        }

        void Start()
        {
            UpdateUI();
        }

        /// <summary>Add <paramref name="points"/> to the current score.</summary>
        public void AddScore(int points)
        {
            score += points;
            UpdateUI();
        }

        /// <summary>Reset the score back to zero.</summary>
        public void ResetScore()
        {
            score = 0;
            UpdateUI();
        }

        private void UpdateUI()
        {
            scoreText.text = "Score: " + score;
        }
    }
}
```

## Submission

```bash
python -m grader grade ./ScoreManager.cs rubrics/exercise3_score_manager.json
```

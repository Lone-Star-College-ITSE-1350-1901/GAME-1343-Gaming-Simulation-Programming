using UnityEngine;
using TMPro;

// Exercise 3 – full solution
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
            if (instance == null)
                instance = this;
            else
                Destroy(gameObject);
        }

        void Start()
        {
            UpdateUI();
        }

        // Add points to the score
        public void AddScore(int points)
        {
            score += points;
            UpdateUI();
        }

        // Reset the score to zero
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

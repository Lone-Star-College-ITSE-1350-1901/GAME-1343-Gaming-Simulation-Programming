using UnityEngine;

// Exercise 2 – full solution
public class PlayerController : MonoBehaviour
{
    [SerializeField] private float speed = 5f;

    // Update is called once per frame
    void Update()
    {
        // Read input axes
        float horizontal = Input.GetAxis("Horizontal");
        float vertical   = Input.GetAxis("Vertical");

        // Build movement vector
        Vector3 moveDirection = new Vector3(horizontal, 0f, vertical);

        // Apply movement using transform.Translate
        transform.Translate(moveDirection * speed * Time.deltaTime);
    }
}

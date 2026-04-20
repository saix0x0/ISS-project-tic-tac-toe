import cv2
import requests
import base64

API_URL = "http://127.0.0.1:8000/login"  # your endpoint

cap = cv2.VideoCapture(0)

print("Press 'q' to quit")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Convert frame → JPEG → bytes
    _, buffer = cv2.imencode('.jpg', frame)
    img_bytes = buffer.tobytes()

    # Convert → base64
    img_base64 = base64.b64encode(img_bytes).decode()

    try:
        response = requests.post(
            API_URL,
            json={"image": img_base64}
        )

        data = response.json()
        print(data)

        # Show result on screen
        if data.get("status") == "success":
            text = f"User: {data.get('user_id')}"
            color = (0, 255, 0)
        else:
            text = "Unknown"
            color = (0, 0, 255)

        cv2.putText(frame, text, (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

    except Exception as e:
        print("API error:", e)

    cv2.imshow("Face Login Client", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
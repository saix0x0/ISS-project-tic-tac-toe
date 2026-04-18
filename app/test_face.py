import cv2
from utils.facial_recognition_module import (
    build_encodings_cache,
    find_closest_match
)

def frame_to_bytes(frame):
    _, buffer = cv2.imencode('.jpg', frame)
    return buffer.tobytes()


def run_face_login_test():
    # 🔥 Step 1: Dummy database (replace later with MongoDB)
    db_images = {
        "user1": open("../pfp.jpg","rb").read(),
    }

    # 🔥 Step 2: Build cache
    encodings_cache = build_encodings_cache(db_images)

    cap = cv2.VideoCapture(0)

    print("Press 'q' to quit")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        image_bytes = frame_to_bytes(frame)

        # 🔥 Step 3: Match face
        uid = find_closest_match(image_bytes, encodings_cache)

        if uid:
            text = f"Matched: {uid}"
            color = (0, 255, 0)
        else:
            text = "Unknown"
            color = (0, 0, 255)

        cv2.putText(frame, text, (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

        cv2.imshow("Face Login", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    run_face_login_test()
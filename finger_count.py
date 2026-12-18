import math

import cv2
import mediapipe as mp


def count_fingers(landmarks, width, height):
    # Convert normalized coordinates to pixels before measuring distances.
    points = [(p.x * width, p.y * height) for p in landmarks]
    wrist = points[0]

    # An open thumb extends sideways, away from the little finger's base.
    thumb_open = (
        math.dist(points[4], points[17]) > math.dist(points[3], points[17])
        and math.dist(points[4], points[5]) > math.dist(points[2], points[5])
    )
    count = int(thumb_open)

    # For each other finger, compare its tip and knuckle with the wrist.
    # An extended fingertip reaches farther from the wrist.
    for tip, knuckle in [(8, 6), (12, 10), (16, 14), (20, 18)]:
        if math.dist(points[tip], wrist) > 1.15 * math.dist(points[knuckle], wrist):
            count += 1

    return count


def main():
    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        print("Could not open the webcam. Check camera access or try camera index 1.")
        return

    hand_tracker = mp.solutions.hands
    drawing = mp.solutions.drawing_utils

    try:
        with hand_tracker.Hands(
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7,
        ) as hands:
            while True:
                success, frame = camera.read()
                if not success:
                    print("Could not read a webcam frame.")
                    break

                frame = cv2.flip(frame, 1)
                height, width = frame.shape[:2]
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result = hands.process(rgb_frame)

                label = "Show one hand"
                if result.multi_hand_landmarks:
                    hand = result.multi_hand_landmarks[0]
                    count = count_fingers(hand.landmark, width, height)
                    label = f"Fingers: {count}"
                    drawing.draw_landmarks(frame, hand, hand_tracker.HAND_CONNECTIONS)

                cv2.rectangle(frame, (10, 10), (300, 65), (30, 30, 30), -1)
                cv2.putText(frame, label, (20, 48), cv2.FONT_HERSHEY_SIMPLEX,
                            1, (0, 255, 0), 2, cv2.LINE_AA)
                cv2.imshow("Finger Counter", frame)

                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
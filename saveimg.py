import cv2
from datetime import datetime
from pathlib import Path

folder = Path("captured_images")
folder.mkdir(exist_ok=True)

camera = cv2.VideoCapture(1)  # 0 selects the default webcam

try:
    if not camera.isOpened():
        raise SystemExit("Could not open the webcam. Check camera permissions.")

    print("Click the camera window. Press S to save a photo or Q to quit.")

    while True:
        success, frame = camera.read()
        if not success:
            print("Could not read a frame from the webcam.")
            break

        cv2.imshow("Webcam - S to save, Q to quit", frame)
        key = cv2.waitKey(1) & 0xFF

        if key in (ord("s"), ord("S")):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            path = folder / f"photo_{timestamp}.jpg"

            if cv2.imwrite(str(path), frame):
                print(f"Photo saved to {path.resolve()}")
            else:
                print("Could not save the photo.")

        elif key in (ord("q"), ord("Q")):
            break
finally:
    camera.release()
    cv2.destroyAllWindows()
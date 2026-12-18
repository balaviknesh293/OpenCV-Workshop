import cv2
import numpy as np

img = cv2.imread("image.jpg")

if img is None:
    raise FileNotFoundError("image.jpg")

# Resize image proportionally
h, w = img.shape[:2]
img = cv2.resize(img, (1000, round(h * 1000 / w)))

hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

colors = [
    ("Blue", (95, 95, 45), (135, 255, 255)),
    ("Green", (35, 60, 35), (94, 255, 255)),
    ("Yellow", (18, 210, 65), (34, 255, 255)),
    ("Red", (0, 75, 45), (12, 255, 255)),
    ("Red", (165, 75, 65), (179, 255, 255))
]

kernel = np.ones((3, 3), np.uint8)

total = 0

for name, lower, upper in colors:

    mask = cv2.inRange(hsv, lower, upper)

    # Remove unwanted noise
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    contours, _ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    for c in contours:

        if cv2.contourArea(c) > 2000:

            x, y, w, h = cv2.boundingRect(c)

            total += 1

            print("\nObject:", total)
            print("Colour:", name)
            print("X:", x)
            print("Y:", y)
            print("Width:", w)
            print("Height:", h)

            cv2.rectangle(
                img, (x, y), (x+w, y+h),
                (0, 255, 0), 2
            )

            cv2.putText(
                img, name, (x, y-10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (0, 255, 0), 2
            )

print("\nTotal Objects:", total)

cv2.imshow("Bounding Box Detection", img)

cv2.waitKey(0)
cv2.destroyAllWindows()
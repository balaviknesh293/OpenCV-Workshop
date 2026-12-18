import cv2
import numpy as np

img = cv2.imread("image.jpg")
if img is None:
    raise FileNotFoundError("Put image.jpg in the same folder.")

# Keep the same scale used for tuning.
h, w = img.shape[:2]
img = cv2.resize(img, (1000, round(h * 1000 / w)),
                 interpolation=cv2.INTER_AREA)

hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
out = img.copy()
counts = {"Red": 0, "Green": 0, "Blue": 0, "Yellow": 0}

def clean(mask, close_size=5):
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN,
                            np.ones((3, 3), np.uint8))
    return cv2.morphologyEx(mask, cv2.MORPH_CLOSE,
                            np.ones((close_size, close_size), np.uint8))

def draw(name, x, y, w, h, color):
    counts[name] += 1
    cv2.rectangle(out, (x, y), (x+w-1, y+h-1), color, 2)
    label = f"{name} {counts[name]}"
    cv2.putText(out, label, (x, max(15, y-5)),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

# IMPORTANT: Process the two red bands separately to avoid merging
# adjacent red and reddish-pink objects in this photograph.
ranges = [
    ("Red",   (0, 75, 45),   (12, 255, 255),  (0, 0, 255), 3),
    ("Red",   (165, 75, 65), (179, 255, 255), (0, 0, 255), 3),
    ("Green", (35, 60, 35),  (94, 255, 255),  (0, 180, 0), 5),
    ("Blimport cv2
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
cv2.destroyAllWindows()ue",  (95, 95, 45),  (135, 255, 255), (255, 0, 0), 5),
]

for name, lower, upper, color, close_size in ranges:
    mask = clean(cv2.inRange(hsv, lower, upper), close_size)

    n, labels, stats, centers = cv2.connectedComponentsWithStats(
        mask, connectivity=8
    )
    for i in range(1, n):
        x, y, bw, bh, area = stats[i]
        if area >= 2000:
            draw(name, int(x), int(y), int(bw), int(bh), color)

# Yellow: strong saturation identifies separate object cores.
# Watershed expands these cores into the full yellow regions.
yellow = clean(cv2.inRange(hsv, (18, 75, 65), (34, 255, 255)))
cores = clean(cv2.inRange(hsv, (18, 210, 65), (34, 255, 255)), 3)

n, labels, stats, centers = cv2.connectedComponentsWithStats(
    cores, connectivity=8
)
markers = np.zeros(yellow.shape, np.int32)
expanded = cv2.dilate(yellow, np.ones((9, 9), np.uint8))
markers[expanded == 0] = 1

next_id = 2
for i in range(1, n):
    if stats[i, cv2.CC_STAT_AREA] > 800:
        markers[labels == i] = next_id
        next_id += 1

cv2.watershed(img, markers)

for i in range(2, next_id):
    region = (markers == i) & (yellow > 0)
    ys, xs = np.where(region)
    if len(xs) >= 2000:
        draw("Yellow", int(xs.min()), int(ys.min()),
             int(xs.max() - xs.min() + 1),
             int(ys.max() - ys.min() + 1), (0, 180, 210))

print("Detected objects:")
for name, count in counts.items():
    print(f"{name}: {count}")
print("Total:", sum(counts.values()))

cv2.imwrite("accurate_detection_output.jpg", out)
cv2.imshow("Accurate Colour Detection", out)
cv2.waitKey(0)
cv2.destroyAllWindows()

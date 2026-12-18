import cv2
from datetime import datetime
from pathlib import Path

folder = Path("captured_images")
folder.mkdir(exist_ok=True)

window = "Camera Color Inspector"
frame = None
selection = None


def color_name(h, s, v):
    # OpenCV HSV ranges: H = 0–179, S and V = 0–255.
    if v < 35:
        return "Black"
    if s < 30:
        if v > 220:
            return "White"
        return "Gray"
    if 5 <= h < 20 and v < 160:
        return "Brown"
    if (h < 12 or h >= 160) and s < 115 and v > 190:
        return "Pink"
    if 90 <= h < 110 and s < 150 and v > 180:
        return "Sky Blue"

    if h < 5 or h >= 170:
        name = "Red"
    elif h < 20:
        name = "Orange"
    elif h < 35:
        name = "Yellow"
    elif h < 85:
        name = "Green"
    elif h < 100:
        name = "Cyan"
    elif h < 130:
        name = "Blue"
    elif h < 155:
        name = "Purple"
    else:
        name = "Magenta"

    return f"Dark {name}" if v < 110 else name


def inspect_color(event, x, y, flags, param):
    global selection

    if event != cv2.EVENT_LBUTTONDOWN or frame is None:
        return

    # Average a 5 x 5 area, clipped at the image edges.
    patch = frame[max(0, y - 2):y + 3, max(0, x - 2):x + 3]
    sample = patch.mean(axis=(0, 1)).round().astype("uint8")
    b, g, r = map(int, sample)

    hsv = cv2.cvtColor(sample.reshape(1, 1, 3), cv2.COLOR_BGR2HSV)
    h, s, v = map(int, hsv[0, 0])

    name = color_name(h, s, v)
    hex_code = f"#{r:02X}{g:02X}{b:02X}"
    selection = ((x, y), (b, g, r), name, hex_code, (h, s, v))
    print(f"{name} | HEX {hex_code} | RGB ({r}, {g}, {b}) | HSV ({h}, {s}, {v})")


camera = cv2.VideoCapture(1)

try:
    if not camera.isOpened():
        raise SystemExit("Could not open the webcam. Check camera permissions.")

    cv2.namedWindow(window)
    cv2.setMouseCallback(window, inspect_color)
    print("Click a color | Space: live view | S: save | Q: quit")

    while True:
        if selection is None:
            ok, frame = camera.read()
            if not ok:
                print("Could not read a camera frame.")
                break

        display = frame.copy()

        if selection is not None:
            point, bgr, name, hex_code, hsv = selection
            b, g, r = bgr
            height, width = frame.shape[:2]

            # Add a panel below the photo for the color swatch and codes.
            display = cv2.copyMakeBorder(
                display, 0, 84, 0, 0, cv2.BORDER_CONSTANT, value=(30, 30, 30)
            )
            cv2.circle(display, point, 7, (0, 0, 0), 3)
            cv2.circle(display, point, 7, (255, 255, 255), 1)
            cv2.rectangle(display, (12, height + 15), (62, height + 65), bgr, -1)

            cv2.putText(display, f"{name}   {hex_code}", (75, height + 32),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 1,
                        cv2.LINE_AA)
            cv2.putText(display, f"RGB ({r}, {g}, {b})   HSV {hsv}",
                        (75, height + 60), cv2.FONT_HERSHEY_SIMPLEX,
                        0.5, (255, 255, 255), 1, cv2.LINE_AA)

        cv2.imshow(window, display)
        key = cv2.waitKey(1) & 0xFF

        if key == ord(" "):
            selection = None
        elif key in (ord("s"), ord("S")):
            if selection is None:
                print("Click a color first, then press S to save its information.")
            else:
                stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                path = folder / f"color_{stamp}.png"
                if cv2.imwrite(str(path), display):
                    print(f"Saved to {path.resolve()}")
        elif key in (ord("q"), ord("Q")):
            break
finally:
    camera.release()
    cv2.destroyAllWindows()
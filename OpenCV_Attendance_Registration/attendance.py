"""Code & Detect workshop: mark a selected student when one face is visible."""
import csv
from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parent
TITLE = "Code & Detect | Workshop attendance"


def load_students(path):
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as source:
        students = [(r["Student ID"].strip(), r["Name"].strip())
                    for r in csv.DictReader(source)]
    if any(not sid or not name for sid, name in students):
        raise ValueError("Give every student an ID and a name in students.csv.")
    if len({sid for sid, _ in students}) != len(students):
        raise ValueError("Student IDs must be unique in students.csv.")
    return students


def register_student(path, sid, name):
    """Save a new roster before changing the selection in the camera window."""
    sid, name = sid.strip(), name.strip()
    if not sid or not name:
        raise ValueError("Enter both a student ID and a name.")
    students = load_students(path)
    if any(existing.casefold() == sid.casefold() for existing, _ in students):
        raise ValueError("ID already registered. Use P/N to select the student.")
    students.append((sid, name))
    # Replace only after the entire updated CSV has been written successfully.
    with NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
    try:
        with temporary.open("w", encoding="utf-8-sig", newline="") as target:
            writer = csv.writer(target)
            writer.writerow(["Student ID", "Name"])
            writer.writerows(students)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return students


def mark_present(folder, student, now):
    path = folder / f"attendance_{now:%Y-%m-%d}.csv"
    with path.open("a+", encoding="utf-8-sig", newline="") as log:
        log.seek(0)
        if any(row["Student ID"] == student[0] for row in csv.DictReader(log)):
            return "Already marked today"
        log.seek(0, 2)
        writer = csv.writer(log)
        if log.tell() == 0:
            writer.writerow(["Student ID", "Name", "Date", "Time"])
        writer.writerow([*student, now.strftime("%Y-%m-%d"), now.strftime("%H:%M:%S")])
    return "Attendance saved"


def run():
    import cv2

    roster = ROOT / "students.csv"
    students = load_students(roster)
    detector = cv2.CascadeClassifier(cv2.data.haarcascades +
                                     "haarcascade_frontalface_default.xml")
    if detector.empty():
        raise RuntimeError("OpenCV could not load its face detector.")

    camera = cv2.VideoCapture(1)
    selected = 0
    message = "Select the student, then face the camera."
    try:
        if not camera.isOpened():
            raise RuntimeError("Cannot open webcam. Check camera access and close other camera apps.")
        while True:
            ok, frame = camera.read()
            if not ok:
                raise RuntimeError("Webcam stopped sending frames.")
            frame = cv2.flip(frame, 1)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = detector.detectMultiScale(gray, 1.1, 5, minSize=(50, 50))
            for x, y, w, h in faces:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (70, 220, 110), 2)

            sid, name = students[selected] if students else ("Empty roster", "Press R to register")
            screen = cv2.copyMakeBorder(frame, 60, 64, 0, 0, cv2.BORDER_CONSTANT,
                                        value=(40, 32, 25))
            lines = [(25, f"{sid} | {name}"), (49, f"Faces detected: {len(faces)}"),
                     (screen.shape[0] - 38, message),
                     (screen.shape[0] - 12, "R: register   P/N: select   SPACE: present   Q: quit")]
            for y, label in lines:
                cv2.putText(screen, label, (12, y), cv2.FONT_HERSHEY_SIMPLEX,
                            0.55, (244, 244, 244), 1, cv2.LINE_AA)
            cv2.imshow(TITLE, screen)
            key = cv2.waitKey(20) & 0xFF
            if key in (27, ord("q"), ord("Q")) or cv2.getWindowProperty(TITLE, cv2.WND_PROP_VISIBLE) < 1:
                break
            if key in (ord("r"), ord("R")):
                cv2.destroyWindow(TITLE)
                print("\nNew student registration (press Enter on a blank field to cancel).", flush=True)
                sid = input("Student ID: ").strip()
                name = input("Student name: ").strip() if sid else ""
                if sid and name:
                    try:
                        students = register_student(roster, sid, name)
                        selected = len(students) - 1
                        message = "Registered. Face the camera and press SPACE."
                    except (ValueError, PermissionError) as error:
                        print(error)
                        message = str(error) if isinstance(error, ValueError) else "Close students.csv and try again."
                else:
                    message = "Registration cancelled."
            elif students and key in (ord("n"), ord("N"), ord("p"), ord("P")):
                step = 1 if chr(key).lower() == "n" else -1
                selected = (selected + step) % len(students)
                message = "Select the student, then face the camera."
            elif key == 32:
                if not students:
                    message = "Press R to register a student first."
                elif len(faces) == 1:
                    try:
                        message = mark_present(ROOT, students[selected], datetime.now())
                    except PermissionError:
                        message = "Close the attendance CSV and try again."
                else:
                    message = "Show exactly one face to mark attendance."
    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    try:
        run()
    except (OSError, RuntimeError, ValueError, KeyError, ImportError) as error:
        raise SystemExit(str(error))

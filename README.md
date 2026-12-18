# OpenCV Workshop — Bala Viknesh (`balaviknesh`)

Author: **Bala Viknesh** ([GitHub @balaviknesh293](https://github.com/balaviknesh293) · `balaviknesh`)  
Workshop Date: 18 December 2026

Hands-on OpenCV and Computer Vision workshop exercises covering image I/O, color spaces, color masking, contour bounding boxes, webcam capture, hand finger counting with MediaPipe, and a face-detection attendance registration demo.

## Contents

- **Image & Color Basics**
  - `oimg.py`, `display.py`, `resize.py`, `save.py` — load, display, resize, and save images with OpenCV.
  - `colorconvert.py`, `convertclr.py`, `filter.py` — grayscale/HSV conversion and filtering.
  - `findblue.py`, `findcolor.py`, `colordetect.py` — HSV color range masking.
  - `boundbox.py`, `objectbound.py`, `objectbound1.py`, `objectboundry.py` — contour detection and bounding boxes.
- **Webcam & Hand Tracking**
  - `camaccess.py`, `saveimg.py` — live webcam capture and image saving.
  - `finger_count.py` — real-time finger counting using OpenCV and MediaPipe Hands.
- **Attendance Registration (`OpenCV_Attendance_Registration/`)**
  - `OpenCV_Attendance_Registration/attendance.py` — webcam face-detection attendance app using Haar cascades with student registration (`R`), navigation (`P`/`N`), and attendance logging (`SPACE`).
- **Workshop Notes**
  - `Open-CV.txt` — step-by-step workshop outline.

## Setup

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
pip install opencv-python mediapipe
```

Run an example script, such as:

```bash
python finger_count.py
python OpenCV_Attendance_Registration/attendance.py
```

## Notes

Local virtual environments, captured webcam images, and local CSV attendance records are excluded via `.gitignore`.

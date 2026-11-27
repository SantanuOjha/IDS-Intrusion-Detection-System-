# Face Detection Frequency

## The change

Face matching used to run on every 3rd frame:

```python
if self.enable_face_detection and self.frame_count % 3 == 0:
```

It now runs on every frame:

```python
if self.enable_face_detection:
```

This applies to `main.py`, `main_no_sms.py` and `demo.py`. Motion detection also runs on every frame. YOLO person detection still runs on every 5th frame.

## Why

With the 3-frame gap, a known face could be missed for up to two frames, which briefly stopped alert suppression. Running on every frame makes suppression more consistent and keeps the on-screen name steady. The 5-second known-face memory in `main.py` covers most remaining gaps.

## Cost

- Face detection now runs about three times as often as before, so its CPU share rises by roughly that factor. This is an estimate from the change, not a measurement.
- Frames are scaled to 25% before detection (`enhanced_face_detector.py`) to keep this affordable. The side effect is that small or distant faces may not be detected at all.
- The camera is set to 640×480 at a requested 30 FPS. The frame rate you actually get depends on your hardware and which detectors are enabled.
- Slower machines may see a lower frame rate.

## Measure it yourself

No benchmark has been recorded for this system. To get real numbers, time the detector on live frames:

```python
import time, cv2
from enhanced_face_detector import EnhancedFaceDetector

det = EnhancedFaceDetector()
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

times = []
for _ in range(200):
    ok, frame = cap.read()
    if not ok:
        break
    t = time.perf_counter()
    det.detect_faces(frame)
    times.append(time.perf_counter() - t)

cap.release()
times.sort()
print(f"median {1000*times[len(times)//2]:.1f} ms, "
      f"p95 {1000*times[int(len(times)*0.95)]:.1f} ms per frame")
```

For whole-system CPU use and frame rate, run `main_no_sms.py` for a few minutes and read CPU use from Task Manager or `psutil`. Record the hardware with the result.

## If it runs too slowly

Go back to every 3rd frame, in `main.py`, `demo.py` and `main_no_sms.py`:

```python
if self.enable_face_detection and self.frame_count % 3 == 0:
```

Other options: lower the camera resolution, or turn off YOLO with the `Y` key.

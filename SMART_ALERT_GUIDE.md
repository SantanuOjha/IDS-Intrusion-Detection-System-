# Smart Alert Logic

How the system decides which detections raise an alert. It is a convenience feature that cuts repeated alerts for a person you have enrolled. It is **not** an authorization system.

## Rules

Face matching runs first, on every frame. Its result decides whether motion and person alerts are suppressed.

| Situation | Face alert | Motion alert | YOLO person alert |
| --- | --- | --- | --- |
| Enrolled face visible, or seen in the last 5 s | none | suppressed | suppressed |
| Unknown face visible | **sent** | sent | sent |
| Enrolled and unknown faces visible together | **sent** (unknown face is never suppressed) | suppressed | suppressed |
| Motion, no face detected | none | sent | none |
| Person (YOLO), no face detected | none | none | sent |

Notes:

- The 5-second memory of an enrolled face (`known_face_cache_duration` in `main.py`) stops alerts from flickering when face matching misses a frame.
- Each alert type (`motion`, `face`, `yolo`) has its own cooldown, 60 s by default (`ALERT_COOLDOWN_SECONDS`). A second event of the same type inside the window sends no SMS.
- SMS is sent from background threads, so sending does not block the video loop.

## Known limitations

- **Recognition is not authorization.** Any enrolled face suppresses motion and person alerts, whoever it is and whatever the situation. A photo or video of an enrolled person may also be accepted.
- **Alerts need `SAVE_DETECTIONS=True`.** In `main.py` the SMS call sits inside `if self.save_detections ...`, so setting `SAVE_DETECTIONS=False` also turns off SMS. Keep it `True`, or change the code so alerts do not depend on saving images.
- **Small or distant faces can be missed.** Face detection runs on a frame scaled to 25% of its size, so a face that is small in the image may not be found. Motion and person alerts are then not suppressed.
- **Matching tolerance is fixed at 0.6** in `enhanced_face_detector.py`. The `FACE_RECOGNITION_THRESHOLD` setting is read by `main.py` but is not passed to the matcher.
- **No error rates have been measured.** How often a known person is missed, or a stranger is accepted, is untested.

## Try it

```bash
python train_faces.py        # enroll yourself (option 1), or test recognition (option 5)
python demo.py               # console log only, no SMS
python main_no_sms.py        # full pipeline, console alerts
python main.py               # full pipeline with Twilio SMS
```

Expected behavior with `main_no_sms.py`:

- You are in view: the screen shows "KNOWN FACE PRESENT - ALERTS SUPPRESSED", and motion and person detections are logged as suppressed.
- You leave the view: motion and person detections raise alerts again after the 5-second memory expires.
- Someone not enrolled appears: an "UNKNOWN PERSON!" alert is raised.

## Adding people

Run `python train_faces.py` and choose option 1 (camera) or 2 (image file). See `FACE_TRAINING_GUIDE.md` for the details and a naming caveat.

## Troubleshooting

**Alerts keep firing while you are in view**

1. Check that face detection is on (`F` toggles it).
2. Make sure your face is large enough in the frame and well lit.
3. Re-enroll with `python train_faces.py`.

**An enrolled person is not recognized**

1. Use a clear, front-facing photo in good light.
2. Move closer to the camera (see the downscaling note above).
3. Use option 5 in `train_faces.py` to test recognition on its own.

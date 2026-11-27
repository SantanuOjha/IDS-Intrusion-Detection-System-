# Vision-Based Intrusion Detection Prototype

A locally run intrusion-detection prototype that combines person detection, motion detection and face matching on a live camera feed, and sends SMS alerts when an unrecognized person or unexpected motion is detected.

Developed during a research internship at DRDO-DESIDOC, Delhi (June–July 2025).

> **Status: prototype.** The detectors are pretrained, off-the-shelf models. No model was trained for this project, and no formal accuracy, false-alarm or latency evaluation has been done. See [Limitations](#limitations).

## How it works

| Component | Method | File |
| --- | --- | --- |
| Person detection | Pretrained YOLOv8n (Ultralytics), run on every 5th frame | `yolo_detector.py` |
| Motion detection | OpenCV background subtraction with an area threshold | `motion_detector.py` |
| Face matching | dlib-based `face_recognition`: the camera face is embedded and compared with enrolled embeddings (tolerance 0.6) | `enhanced_face_detector.py` |
| SMS alerts | Twilio, sent from background threads, with a cooldown between messages (default 60 s) | `sms_alert.py` |

### Alert logic

| Situation | Motion / person alert | Unknown-face alert |
| --- | --- | --- |
| Enrolled face visible (or seen in the last 5 s) | Suppressed | None |
| Unknown face visible | Normal | **Alert** |
| Motion or person, no face | Normal | None |

The 5-second memory of an enrolled face stops alerts flickering when face detection misses a frame.

## Run

```bash
pip install -r requirements.txt     # dlib needs CMake and a C++ compiler

python train_faces.py               # enroll a face from the camera or an image
python demo.py                      # quick test: console output only
python main_no_sms.py               # full pipeline, console alerts
python main.py                      # full pipeline with Twilio SMS
```

Keys while running: `Q` quit, `M` toggle motion, `F` toggle face matching, `Y` toggle YOLO. `S` sends a status SMS (`main.py` only).

## Configuration

Create a `.env` file next to `main.py`. It is not part of the repository, so keep it out of version control.

```env
# Camera and detection
CAMERA_INDEX=0
MOTION_THRESHOLD=500
FACE_RECOGNITION_THRESHOLD=0.6
SAVE_DETECTIONS=True
DETECTION_SAVE_PATH=./detections/

# SMS (only for main.py)
TWILIO_ACCOUNT_SID=...
TWILIO_AUTH_TOKEN=...
TWILIO_PHONE_NUMBER=+10000000000
RECIPIENT_PHONE_NUMBER=+10000000000
ALERT_COOLDOWN_SECONDS=60
```

## Project structure

```
main.py                    full system with SMS alerts
main_no_sms.py             full system, console alerts only
demo.py                    quick demo
train_faces.py             enroll faces
enhanced_face_detector.py  face detection and matching
motion_detector.py         background-subtraction motion detection
yolo_detector.py           YOLOv8 person detection
sms_alert.py               Twilio SMS with cooldown
SMART_ALERT_GUIDE.md       alert-suppression details
FACE_TRAINING_GUIDE.md     enrollment guide
FACE_DETECTION_PERFORMANCE.md  tuning notes
yolov8n.pt                 pretrained YOLOv8n weights
```

Generated at run time and not committed: `face_encodings.pkl` (enrolled embeddings), `detections/` (saved frames), `.env`.

## Performance

On a standard laptop webcam the loop typically runs at about 15–30 FPS using roughly 20–40% CPU. These are informal observations, not benchmark results. Hardware, resolution and enabled detectors change them.

## Limitations

- **No evaluation.** There is no labelled test set, so detection accuracy, false-alarm rate and alert latency are unmeasured.
- **Pretrained components only.** YOLOv8n and the dlib face model are used as released. Behaviour in poor lighting, at an angle or with occlusion has not been tested.
- **Face matching is not authentication.** A photo or video of an enrolled person may be accepted. Do not use this as an access-control system.
- **Single enrolled-face assumption in the suppression logic.** Any recognized face suppresses motion and person alerts, including a recognized person who is not authorized for the current situation.
- **Biometric data stays local.** Face embeddings are saved to `face_encodings.pkl` as an ordinary pickle file (not encrypted). Do not commit it, and do not load a pickle from an untrusted source.
- **Privacy.** Cameras that record people may need consent under local law. Delete `detections/` regularly or set `SAVE_DETECTIONS=False`.

## Security notes

- Keep Twilio credentials in `.env` only, and never commit them.
- Twilio trial accounts have daily message limits.
- The cooldown prevents repeated SMS for the same event, so a second event inside the cooldown window will not send a message.

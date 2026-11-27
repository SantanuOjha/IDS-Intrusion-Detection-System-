# Face Enrollment Guide

How to enroll the faces the system treats as "known". Enrollment stores a 128-number face embedding per person in `face_encodings.pkl`; the camera feed is compared with those embeddings at run time.

## Quick start

```bash
python train_faces.py       # enroll faces
python main_no_sms.py       # run the system (console alerts)
python main.py              # run the system (Twilio SMS)
```

## Menu in `train_faces.py`

| Option | Action |
| --- | --- |
| 1 | Capture a face from the camera (press SPACE to capture) |
| 2 | Add a face from an image file |
| 3 | List known faces |
| 4 | Remove a face |
| 5 | Test face recognition on the live camera |
| 6 | Exit |

## Good enrollment photos

- Clear, front-facing, well lit
- One person per image, eyes visible, little head tilt
- No sunglasses, masks or heavy shadow
- Reasonably large face in the frame

## What is stored where

```
known_faces/        images saved at enrollment (created at run time)
face_encodings.pkl  the embeddings used for matching (created at run time)
```

Both contain biometric data of real people. **Do not commit them to version control** (add them to `.gitignore`), and do not load a pickle file from an untrusted source.

## Behavior to know about

- **Enrolling the same name again replaces that person's embedding.** Option 1 or 2 with an existing name overwrites the stored embedding, so only the newest photo is used while the program runs. It does not average several photos.
- **Rebuilding from the folder uses every photo.** If you delete `face_encodings.pkl` and start the program, it rebuilds embeddings from all images in `known_faces/`, so one person can then have several embeddings.
- **Names change on rebuild.** Enrollment saves images as `Name_YYYYMMDD_HHMMSS.jpg`, but the rebuild step strips only the last part. A rebuilt person is therefore named like `Name_20241205`, not `Name`. Matching and suppression still work, but the label on screen changes. To avoid this, rename images to `Name_123456.jpg` (a six-character last part) or fix the name parsing in `generate_face_encodings()`.
- **Matching tolerance is fixed at 0.6** in `enhanced_face_detector.py`. A lower value is stricter and rejects more faces. The `FACE_RECOGNITION_THRESHOLD` setting is not wired into the matcher.
- **Face detection runs on a frame scaled to 25%.** Stand reasonably close to the camera, or small faces may not be detected.

## Runtime keys

| Key | Action |
| --- | --- |
| `Q` | Quit |
| `M` | Toggle motion detection |
| `F` | Toggle face matching |
| `Y` | Toggle YOLO person detection |
| `S` | Send a status SMS (`main.py` only) |

## SMS alert types

- Unknown person detected
- Motion detected
- Person detected (YOLO)
- System status (manual, `S` key)

There is no SMS for a recognized person. Enrolled faces are shown on screen only.

## Troubleshooting

**"No face found in image"**: use a clearer, front-facing photo with a larger face in the frame.

**Poor recognition**: enroll with a better photo, improve the lighting, move closer, and test with option 5. Making the tolerance higher accepts more matches but also raises the chance of accepting a wrong person. That change has to be made in `enhanced_face_detector.py`.

**Camera not working**: close other apps that use the camera, check permissions, and try other `CAMERA_INDEX` values (0, 1, 2).

## Related files

- `train_faces.py`: enrollment interface
- `enhanced_face_detector.py`: face detection and matching
- `main.py`, `main_no_sms.py`, `demo.py`: the three entry points
- `SMART_ALERT_GUIDE.md`: alert-suppression rules

# 🎯 Face Training Guide for IDS

This guide explains how to train your Intrusion Detection System to recognize known and unknown faces.

## 🚀 Quick Start

### 1. Train Known Faces

Run the face training script:

```bash
python train_faces.py
```

### 2. Run Enhanced IDS

Use the enhanced version with face recognition:

```bash
python main_enhanced.py
```

## 📋 Training Options

### Option 1: Capture from Camera

1. Run `python train_faces.py`
2. Choose option `1` (Capture face from camera)
3. Enter the person's name
4. Look at the camera and press SPACE to capture
5. The system will save the face and create an encoding

### Option 2: Add from Image File

1. Run `python train_faces.py`
2. Choose option `2` (Add face from image file)
3. Provide the path to a clear photo of the person
4. Enter the person's name
5. The system will process and save the face encoding

## 📁 File Structure

```
known_faces/                 # Directory for known face images
├── John_20241205_143022.jpg # Face image for John
├── Mary_20241205_143045.jpg # Face image for Mary
└── ...

face_encodings.pkl           # Saved face encodings (auto-generated)
```

## 🎯 Best Practices for Face Training

### Good Face Photos:

✅ **Clear, front-facing photos**
✅ **Good lighting**
✅ **Single person per image**
✅ **Eyes clearly visible**
✅ **Minimal head tilt**
✅ **High resolution (at least 300x300 pixels)**

### Avoid:

❌ Blurry or dark photos
❌ Multiple people in one image
❌ Heavy shadows on face
❌ Sunglasses or face coverings
❌ Extreme angles or poses

## 🔧 Training Commands

### View Known Faces

```bash
python train_faces.py
# Choose option 3
```

### Remove a Face

```bash
python train_faces.py
# Choose option 4
```

### Test Recognition

```bash
python train_faces.py
# Choose option 5
```

## 🎭 How Face Recognition Works

### Known Faces

- Faces added to the system through training
- Displayed with **GREEN** rectangles
- Shows the person's name
- Alert: "KNOWN: [Name]"

### Unknown Faces

- Faces not in the training database
- Displayed with **RED** rectangles
- Shows "Unknown" label
- Alert: "UNKNOWN PERSON!"
- Triggers SMS alerts (if enabled)

## 📱 SMS Alerts

The system sends different alerts:

- 🚨 **Unknown Person Detected** - For unrecognized faces
- ✅ **Known Person Detected** - For recognized faces (optional)
- 🏃 **Motion Detected** - For movement
- 👁️ **Person Detected (YOLO)** - For general person detection

## ⚙️ Configuration

Edit `.env` file to adjust settings:

```properties
# Face recognition threshold (0.0-1.0, lower = more strict)
FACE_RECOGNITION_THRESHOLD=0.6

# Save detection images
SAVE_DETECTIONS=True
DETECTION_SAVE_PATH=./detections/
```

## 🔄 Updating Face Data

### Add More Photos of Same Person

1. Use `train_faces.py` with the **same name**
2. The system will update the encoding
3. Multiple photos improve recognition accuracy

### Retrain All Faces

1. Delete `face_encodings.pkl`
2. Run `python train_faces.py`
3. The system will rebuild encodings from `known_faces/` folder

## 🎮 Runtime Controls

While the enhanced IDS is running:

- **T**: Show training information
- **F**: Toggle face detection on/off
- **M**: Toggle motion detection on/off
- **Y**: Toggle YOLO detection on/off
- **S**: Send manual status message
- **Q**: Quit system

## 📊 Performance Tips

1. **Lighting**: Ensure good lighting for best recognition
2. **Distance**: Stand 2-6 feet from camera
3. **Angle**: Face the camera directly
4. **Multiple Photos**: Train with 2-3 different photos per person
5. **Updates**: Retrain periodically with new photos

## 🛠️ Troubleshooting

### "No face found in image"

- Use a clearer, front-facing photo
- Ensure the face is large enough in the image
- Check lighting conditions

### Poor Recognition Accuracy

- Add more training photos for the person
- Use photos with different expressions/lighting
- Lower the FACE_RECOGNITION_THRESHOLD value

### Camera Not Working

- Check camera permissions
- Try different CAMERA_INDEX values (0, 1, 2...)
- Restart the application

## 🔗 Related Files

- `main_enhanced.py` - Enhanced IDS with face recognition
- `train_faces.py` - Face training interface
- `enhanced_face_detector.py` - Advanced face detection engine
- `main.py` - Basic IDS (simple face detection)
- `demo.py` - Demo version without SMS alerts

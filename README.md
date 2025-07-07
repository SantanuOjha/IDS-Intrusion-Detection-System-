# 🚨 Smart Intrusion Detection System (IDS)

**An intelligent security system with advanced face recognition, motion detection, and smart alert suppression.**

Built with OpenCV, YOLOv8, face recognition, and Twilio SMS integration.

## ✨ Key Features

### 🧠 **Smart Alert System**

- **Known Face Recognition**: Won't alert when authorized persons are detected
- **Unknown Face Alerts**: Immediately alerts for unrecognized individuals
- **Smart Suppression**: Motion/YOLO alerts suppressed when known faces present
- **Cache System**: Remembers recent face detections for smooth operation

### 🔍 **Advanced Detection**

- **Real-time Face Recognition**: Instant identification using `face_recognition` library
- **Motion Detection**: Precise movement detection with background subtraction
- **YOLO Person Detection**: AI-powered human detection using YOLOv8
- **Multi-threaded Processing**: Efficient real-time video analysis

### 📱 **Communication & Storage**

- **SMS Alerts**: Real-time notifications via Twilio
- **Image Capture**: Timestamped screenshots for all detections
- **Visual Feedback**: Live camera feed with detection overlays and status
- **Console Logging**: Detailed detection logs for monitoring

## 🚀 Quick Start

### Option 1: Demo Mode (No Setup Required)

**Perfect for testing - works immediately!**

```bash
python demo.py
```

**What you get:**

- ✅ All detection features active
- ✅ Real-time video with overlays
- ✅ Console logging of all events
- ❌ No SMS alerts (console only)

### Option 2: Full System (With SMS Alerts)

**Complete security system with notifications:**

```bash
python main.py
```

**What you get:**

- ✅ All detection features active
- ✅ Real-time SMS alerts via Twilio
- ✅ Smart alert suppression for known faces
- ✅ Image saving for all detections

### Option 3: No-SMS Mode (Local Alerts Only)

**Full system without SMS dependency:**

```bash
python main_no_sms.py
```

**What you get:**

- ✅ All detection features active
- ✅ Console alerts instead of SMS
- ✅ Smart alert suppression
- ✅ Image saving for all detections

## 📋 Prerequisites

### Required Dependencies

```bash
pip install -r requirements.txt
```

**Core packages installed:**

- `opencv-python` - Computer vision
- `ultralytics` - YOLOv8 AI detection
- `face-recognition` - Advanced face recognition
- `twilio` - SMS notifications
- `python-dotenv` - Configuration management

## 🎯 Smart Face Recognition Setup

### Train Your Face (Required for Smart Alerts)

**Add yourself and family members to avoid false alarms:**

```bash
python train_faces.py
```

**Interactive training options:**

1. **Capture from camera** - Look at camera and press SPACE
2. **Load from image file** - Use existing photos

**Example training session:**

```
Choose option: 1
Enter person's name: Santanu Ojha
[Look at camera and press SPACE to capture]
✅ Face captured and saved!
```

### Current Status

- ✅ **1 known face trained**: "Santanu Ojha"
- ✅ **Smart suppression active**: No alerts when you're home
- ✅ **Unknown face detection**: Alerts for unrecognized people

## ⚙️ Configuration

### SMS Setup (Optional - for full alerts)

**Get Twilio credentials:**

1. Sign up at [Twilio.com](https://www.twilio.com) (free trial available)
2. Get Account SID, Auth Token, and phone number
3. Update `.env` file:

```env
TWILIO_ACCOUNT_SID=your_account_sid_here
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=+1234567890
RECIPIENT_PHONE_NUMBER=+1234567890
```

### Camera & Detection Settings

```env
# Camera selection (0=built-in, 1=external)
CAMERA_INDEX=0

# Motion sensitivity (lower = more sensitive)
MOTION_THRESHOLD=500

# Face recognition accuracy (lower = stricter matching)
FACE_RECOGNITION_THRESHOLD=0.6

# Save detection images
SAVE_DETECTIONS=True
DETECTION_SAVE_PATH=./detections/
```

## 🎮 Usage & Controls

### Running the System

| Command                 | Purpose                   | SMS Alerts      | Setup Required  |
| ----------------------- | ------------------------- | --------------- | --------------- |
| `python demo.py`        | Testing & Demo            | ❌ Console only | ❌ None         |
| `python main_no_sms.py` | Full system, local alerts | ❌ Console only | ❌ None         |
| `python main.py`        | Complete security system  | ✅ Real SMS     | ✅ Twilio setup |

### Keyboard Controls

**During operation, press these keys:**

- **Q**: Quit the application
- **M**: Toggle motion detection on/off
- **F**: Toggle face detection on/off
- **Y**: Toggle YOLO detection on/off
- **S**: Send manual status SMS (main.py only)

### Visual Interface

**On-screen display shows:**

- 🟢 **"KNOWN FACE PRESENT - ALERTS SUPPRESSED"** when authorized person detected
- 🔴 **"UNKNOWN FACE DETECTED"** for unrecognized individuals
- 🟡 **"MOTION DETECTED"** or **"PERSON DETECTED (YOLO)"** for other alerts
- ⏰ **Current time and system status**
- 👤 **Names of detected faces**

## 🧠 How Smart Detection Works

### Alert Behavior Logic

| Scenario              | Motion Alert  | YOLO Alert    | Face Alert   | SMS Sent |
| --------------------- | ------------- | ------------- | ------------ | -------- |
| **You're visible**    | ❌ Suppressed | ❌ Suppressed | ❌ No alert  | ❌ No    |
| **Unknown person**    | ✅ Normal     | ✅ Normal     | 🚨 **ALERT** | ✅ Yes   |
| **Motion, no person** | ✅ Normal     | ➖ N/A        | ➖ N/A       | ✅ Yes   |
| **You + motion**      | ❌ Suppressed | ❌ Suppressed | ❌ No alert  | ❌ No    |

### Detection Frequency

- **Face Recognition**: Every frame (maximum responsiveness)
- **Motion Detection**: Every frame
- **YOLO Detection**: Every 5th frame (performance optimization)

### Cache System

- **Known Face Cache**: Remembers your presence for 5 seconds
- **Prevents flicker**: Smooth suppression even if face detection varies
- **Instant recognition**: Immediate alert suppression when you appear

## 📁 Project Structure

```
📦 IDS with face detection/
├── 🚀 Core System Files
│   ├── main.py                     # Full system with SMS alerts
│   ├── main_no_sms.py             # Full system, console alerts only
│   └── demo.py                    # Demo mode (no setup required)
│
├── 🔧 Detection Modules
│   ├── enhanced_face_detector.py  # Advanced face recognition
│   ├── motion_detector.py         # Motion detection engine
│   ├── yolo_detector.py          # YOLO person detection
│   └── sms_alert.py              # Twilio SMS integration
│
├── 🎓 Training & Setup
│   └── train_faces.py            # Interactive face training
│
├── 📋 Configuration
│   ├── requirements.txt          # Python dependencies
│   ├── .env                     # System configuration
│   └── install.bat             # Windows installer
│
├── 📚 Documentation
│   ├── README.md                # This file
│   ├── SMART_ALERT_GUIDE.md    # Smart suppression guide
│   ├── FACE_DETECTION_PERFORMANCE.md # Performance details
│   └── PROJECT_SUMMARY.md      # Technical summary
│
├── 🗂️ Data Directories
│   ├── known_faces/            # Face training images
│   ├── detections/            # Saved detection screenshots
│   ├── face_encodings.pkl    # Trained face data
│   └── yolov8n.pt           # YOLO model file
│
└── 🔧 System Files
    ├── .conda/               # Python environment
    └── __pycache__/         # Python cache
```

## 🧪 Testing Your System

### 1. Quick Function Test

```bash
python demo.py
```

- Should open camera window immediately
- Try moving in front of camera
- Check console for detection logs

### 2. Face Recognition Test

```bash
python train_faces.py
```

- Train your face first
- Then test with any system mode
- You should see your name appear on screen

### 3. Full System Test

```bash
python main_no_sms.py
```

- When you're visible: Motion alerts should be suppressed
- When you're not visible: All alerts should work normally
- Check `detections/` folder for saved images

## 🔧 Troubleshooting

### Common Issues & Solutions

#### 🎥 **Camera Problems**

```
❌ Problem: "Failed to open camera"
✅ Solution:
   - Check camera is connected and not used by other apps
   - Try different CAMERA_INDEX values (0, 1, 2) in .env
   - Close other video applications (Zoom, Teams, etc.)
```

#### 👤 **Face Recognition Issues**

```
❌ Problem: "Face not being recognized"
✅ Solution:
   - Ensure good lighting (avoid backlighting)
   - Face camera directly (not at an angle)
   - Re-train face: python train_faces.py
   - Check face_encodings.pkl exists
```

#### 📱 **SMS Alert Problems**

```
❌ Problem: "Failed to send SMS"
✅ Solution:
   - Verify Twilio credentials in .env
   - Check phone number format: +1234567890
   - Try main_no_sms.py for testing without SMS
   - Free Twilio accounts have daily limits
```

#### 🔍 **Detection Issues**

```
❌ Problem: "No detections happening"
✅ Solution:
   - Test with demo.py first
   - Check keyboard controls (M/F/Y to toggle features)
   - Ensure adequate lighting
   - Try adjusting MOTION_THRESHOLD in .env
```

#### 📦 **Installation Problems**

```
❌ Problem: Package installation fails
✅ Solution:
   # Update pip first
   pip install --upgrade pip

   # Install packages individually
   pip install opencv-python
   pip install ultralytics
   pip install face-recognition
   pip install twilio python-dotenv
```

### Performance Optimization

#### 🚀 **If System Runs Slowly**

- **Lower resolution**: Reduce camera resolution in camera initialization
- **Adjust detection frequency**: Modify frame processing intervals
- **Disable unused features**: Turn off YOLO if only need motion/face
- **Check hardware**: Ensure adequate CPU and RAM

#### 🔋 **If High CPU Usage**

- **Face detection**: Currently runs every frame for best responsiveness
- **YOLO detection**: Runs every 5th frame for performance balance
- **Motion detection**: Lightweight, minimal CPU impact

### System Monitoring

#### 📊 **Performance Metrics**

- **Normal CPU usage**: 20-40% on modern systems
- **Memory usage**: ~200-500MB depending on features
- **Frame rate**: 15-30 FPS typical

#### 🗂️ **Log Files & Debugging**

- **Console output**: Real-time detection logs
- **Saved images**: Check `detections/` folder
- **Error messages**: Watch console for specific error details

## 🛡️ Security & Privacy Notes

### 🔒 **Data Security**

- **Local processing**: All face recognition happens on your device
- **Encrypted storage**: Face encodings stored locally in `face_encodings.pkl`
- **No cloud uploads**: Images and data stay on your computer
- **Configurable storage**: Set `SAVE_DETECTIONS=False` to disable image saving

### 📋 **Privacy Compliance**

- **Informed consent**: Ensure people know they're being recorded
- **Local laws**: Check local surveillance and privacy regulations
- **Data retention**: Regularly clean `detections/` folder
- **Access control**: Secure your system and stored data

### 🔑 **Best Practices**

- **Keep .env secure**: Never share Twilio credentials
- **Monitor usage**: Check Twilio billing to avoid unexpected charges
- **Test thoroughly**: Verify system works before deploying for security
- **Update regularly**: Keep dependencies updated for security patches

## 🎉 What Makes This System Smart

### 🧠 **Intelligence Features**

- **learns faces**: Distinguishes between family and strangers
- **Context awareness**: Knows when you're home vs. when you're away
- **Adaptive alerts**: Only sends relevant notifications
- **Multi-modal detection**: Combines motion, face, and AI detection

### 🚀 **Performance Features**

- **Real-time processing**: Instant response to threats
- **Efficient algorithms**: Optimized for continuous operation
- **Low false positives**: Smart suppression reduces noise
- **Scalable**: Easy to add more faces and features

### 💡 **User Experience**

- **Zero configuration demo**: Works immediately out of the box
- **Interactive training**: Easy face setup process
- **Visual feedback**: Clear on-screen status indicators
- **Flexible operation**: Multiple modes for different needs

---

## 📞 Support

For questions about this system, check the documentation files:

- `SMART_ALERT_GUIDE.md` - Detailed smart alert behavior
- `FACE_DETECTION_PERFORMANCE.md` - Performance tuning guide
- `PROJECT_SUMMARY.md` - Technical implementation details

**🎯 Your IDS is now a smart security system that knows the difference between family and intruders!** 🚨

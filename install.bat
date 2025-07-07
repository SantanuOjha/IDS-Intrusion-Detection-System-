@echo off
echo Installing Intrusion Detection System dependencies...
echo.

echo Installing Python packages...
pip install --upgrade pip
pip install opencv-python==4.8.1.78
pip install ultralytics==8.0.196
pip install twilio==8.8.0
pip install numpy==1.24.3
pip install Pillow==10.0.0
pip install imutils==0.5.4
pip install python-dotenv==1.0.0

echo.
echo Installing face_recognition (this may take a while)...
pip install cmake
pip install dlib
pip install face_recognition==1.3.0

echo.
echo Installation complete!
echo.
echo Next steps:
echo 1. Edit the .env file with your Twilio credentials
echo 2. Add known face photos to the known_faces/ directory
echo 3. Run: python setup_faces.py (optional, for interactive face setup)
echo 4. Run: python main.py (to start the IDS system)
echo.
pause

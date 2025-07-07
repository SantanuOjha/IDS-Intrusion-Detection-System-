#!/usr/bin/env python3
"""
Face Training Setup for IDS
This script helps you add known faces to the system
"""

import cv2
import os
import sys
from enhanced_face_detector import EnhancedFaceDetector

class FaceTrainingSetup:
    def __init__(self):
        self.face_detector = EnhancedFaceDetector()
        self.cap = None
    
    def initialize_camera(self):
        """Initialize camera"""
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            print("Error: Could not open camera")
            return False
        return True
    
    def capture_known_face(self, name):
        """Capture a known face using the camera"""
        if not self.initialize_camera():
            return False
        
        print(f"\n📸 Capturing face for: {name}")
        print("Instructions:")
        print("- Look directly at the camera")
        print("- Make sure your face is well-lit")
        print("- Press SPACE to capture when ready")
        print("- Press ESC to cancel")
        
        captured = False
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            # Display the frame
            display_frame = frame.copy()
            cv2.putText(display_frame, f"Capturing: {name}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(display_frame, "SPACE: Capture  ESC: Cancel", (10, display_frame.shape[0] - 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            cv2.imshow('Face Capture', display_frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == 32:  # SPACE key
                # Try to detect faces in current frame
                import face_recognition
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                face_locations = face_recognition.face_locations(rgb_frame)
                
                if len(face_locations) > 0:
                    # Capture the face
                    if self.face_detector.capture_face_for_training(frame, name, face_locations):
                        print(f"✅ Successfully captured face for {name}")
                        captured = True
                        break
                    else:
                        print("❌ Failed to capture face. Try again.")
                else:
                    print("❌ No face detected. Make sure your face is visible and try again.")
            
            elif key == 27:  # ESC key
                print("❌ Capture cancelled")
                break
        
        self.cap.release()
        cv2.destroyAllWindows()
        return captured
    
    def add_face_from_file(self, image_path, name):
        """Add a known face from an image file"""
        if not os.path.exists(image_path):
            print(f"❌ Image file not found: {image_path}")
            return False
        
        print(f"📁 Adding face from file: {image_path}")
        if self.face_detector.add_known_face(image_path, name):
            print(f"✅ Successfully added {name} from {image_path}")
            return True
        else:
            print(f"❌ Failed to add {name} from {image_path}")
            return False
    
    def list_known_faces(self):
        """List all known faces"""
        faces = self.face_detector.list_known_faces()
        if faces:
            print("\n👥 Known faces in the system:")
            for i, name in enumerate(faces, 1):
                print(f"  {i}. {name}")
        else:
            print("\n❌ No known faces in the system")
        return faces
    
    def remove_face(self, name):
        """Remove a known face"""
        faces = self.face_detector.list_known_faces()
        if name in faces:
            confirm = input(f"Are you sure you want to remove '{name}'? (y/N): ")
            if confirm.lower() == 'y':
                self.face_detector.remove_known_face(name)
                print(f"✅ Removed {name} from the system")
                return True
        else:
            print(f"❌ Face '{name}' not found in the system")
        return False
    
    def test_recognition(self):
        """Test face recognition with camera"""
        if not self.initialize_camera():
            return
        
        print("\n🔍 Testing face recognition...")
        print("Press ESC to stop")
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            # Detect faces
            unknown_detected, face_frame, detected_names = self.face_detector.detect_faces(frame)
            
            # Display results
            cv2.putText(face_frame, "Face Recognition Test", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(face_frame, "Press ESC to stop", (10, face_frame.shape[0] - 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            cv2.imshow('Face Recognition Test', face_frame)
            
            if cv2.waitKey(1) & 0xFF == 27:  # ESC key
                break
        
        self.cap.release()
        cv2.destroyAllWindows()

def main():
    """Main training interface"""
    setup = FaceTrainingSetup()
    
    print("🎯 IDS Face Training Setup")
    print("=" * 40)
    
    while True:
        print("\nChoose an option:")
        print("1. 📸 Capture face from camera")
        print("2. 📁 Add face from image file")
        print("3. 👥 List known faces")
        print("4. 🗑️  Remove a face")
        print("5. 🔍 Test face recognition")
        print("6. 🚪 Exit")
        
        choice = input("\nEnter your choice (1-6): ").strip()
        
        if choice == '1':
            name = input("Enter person's name: ").strip()
            if name:
                setup.capture_known_face(name)
            else:
                print("❌ Name cannot be empty")
        
        elif choice == '2':
            image_path = input("Enter path to image file: ").strip()
            name = input("Enter person's name: ").strip()
            if name and image_path:
                setup.add_face_from_file(image_path, name)
            else:
                print("❌ Both name and image path are required")
        
        elif choice == '3':
            setup.list_known_faces()
        
        elif choice == '4':
            setup.list_known_faces()
            name = input("Enter name to remove: ").strip()
            if name:
                setup.remove_face(name)
        
        elif choice == '5':
            setup.test_recognition()
        
        elif choice == '6':
            print("👋 Goodbye!")
            break
        
        else:
            print("❌ Invalid choice. Please try again.")

if __name__ == "__main__":
    main()

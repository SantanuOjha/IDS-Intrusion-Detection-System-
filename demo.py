#!/usr/bin/env python3
"""
Demo script for the Intrusion Detection System
This script runs the IDS in demo mode without requiring Twilio credentials
"""

import cv2
import numpy as np
import time
from datetime import datetime
import os

# Import our custom modules  
from motion_detector import MotionDetector
from enhanced_face_detector import EnhancedFaceDetector
from yolo_detector import YOLODetector

class IDSDemo:
    def __init__(self):
        """Initialize the IDS Demo"""
        print("Initializing IDS Demo...")
        
        # Initialize detectors
        self.motion_detector = MotionDetector(threshold=500)
        self.face_detector = EnhancedFaceDetector()
        self.yolo_detector = YOLODetector()
        
        # Demo settings
        self.camera_index = 0
        self.frame_count = 0
        self.detection_save_path = "./detections/"
        
        # Create detections directory
        if not os.path.exists(self.detection_save_path):
            os.makedirs(self.detection_save_path)
        
        # Detection modes
        self.enable_motion_detection = True
        self.enable_face_detection = True
        self.enable_yolo_detection = True
        
        # Known face cache (to remember recent detections)
        self.last_known_face_time = 0
        self.known_face_cache_duration = 5.0  # Remember known faces for 5 seconds
        
        # Key press timing (to prevent rapid toggling)
        self.last_key_time = 0
        self.key_press_delay = 0.5  # 500ms delay between key presses
        
        print("IDS Demo initialized successfully!")
    
    def initialize_camera(self):
        """Initialize camera capture"""
        self.cap = cv2.VideoCapture(self.camera_index)
        if not self.cap.isOpened():
            raise Exception(f"Failed to open camera at index {self.camera_index}")
        
        # Set camera properties
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        print(f"Camera initialized at index {self.camera_index}")
    
    def process_frame(self, frame):
        """Process frame through all detectors"""
        detection_results = {
            'motion': False,
            'face': False,
            'yolo_person': False,
            'faces': [],
            'yolo_detections': 0
        }
        
        processed_frame = frame.copy()
        
        # Face Detection first (to check for known faces) - Run on EVERY frame
        if self.enable_face_detection:
            face_detected, face_frame, detected_names = self.face_detector.detect_faces(frame)
            if face_detected:
                detection_results['face'] = True
                detection_results['faces'] = detected_names
                processed_frame = face_frame
                
                # Show all face detections
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Faces detected: {detected_names}")
        
        # Check if known faces are present (suppress other logs if true)
        known_faces_present = self.has_known_faces_present(detection_results)
        
        # Motion Detection
        if self.enable_motion_detection:
            motion_detected, motion_frame = self.motion_detector.detect_motion(frame)
            if motion_detected:
                detection_results['motion'] = True
                processed_frame = motion_frame
                
                # Only log motion if no known faces are present
                if not known_faces_present:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] Motion detected!")
        
        # YOLO Detection (every 5th frame)
        if self.enable_yolo_detection and self.frame_count % 5 == 0:
            person_detected, yolo_frame, detections = self.yolo_detector.detect_persons(frame)
            if person_detected:
                detection_results['yolo_person'] = True
                detection_results['yolo_detections'] = len(detections)
                processed_frame = yolo_frame
                
                # Only log YOLO if no known faces are present
                if not known_faces_present:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] YOLO detected {len(detections)} person(s)")
        
        return processed_frame, detection_results
    
    def draw_system_info(self, frame, detection_results):
        """Draw system information on frame"""
        height, width = frame.shape[:2]
        
        # System status
        cv2.putText(frame, "IDS DEMO", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        # Current time
        current_time = datetime.now().strftime("%H:%M:%S")
        cv2.putText(frame, current_time, (10, height - 20), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Detection status
        y_offset = 70
        if detection_results['motion']:
            cv2.putText(frame, "MOTION DETECTED", (10, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            y_offset += 30
        
        if detection_results['face']:
            cv2.putText(frame, "FACE DETECTED", (10, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            y_offset += 30
        
        if detection_results['yolo_person']:
            cv2.putText(frame, f"PERSON DETECTED: {detection_results['yolo_detections']}", 
                       (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
        
        # Controls info
        cv2.putText(frame, "Controls: Q-Quit, M-Motion, F-Face, Y-YOLO", 
                   (10, height - 50), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
        
        return frame
    
    def handle_keyboard_input(self, key):
        """Handle keyboard input"""
        current_time = time.time()
        
        # Check if enough time has passed since last key press
        if current_time - self.last_key_time < self.key_press_delay:
            return True  # Ignore rapid key presses
            
        if key == ord('q') or key == ord('Q'):
            return False
        elif key == ord('m') or key == ord('M'):
            self.enable_motion_detection = not self.enable_motion_detection
            print(f"Motion detection {'enabled' if self.enable_motion_detection else 'disabled'}")
            self.last_key_time = current_time
        elif key == ord('f') or key == ord('F'):
            self.enable_face_detection = not self.enable_face_detection
            print(f"Face detection {'enabled' if self.enable_face_detection else 'disabled'}")
            self.last_key_time = current_time
        elif key == ord('y') or key == ord('Y'):
            self.enable_yolo_detection = not self.enable_yolo_detection
            print(f"YOLO detection {'enabled' if self.enable_yolo_detection else 'disabled'}")
            self.last_key_time = current_time
        
        return True
    
    def run(self):
        """Main demo loop"""
        try:
            self.initialize_camera()
            
            print("\n=== Starting IDS Demo ===")
            print("This is a demo version without SMS alerts")
            print("Press 'Q' to quit")
            print("Press 'M' to toggle motion detection")
            print("Press 'F' to toggle face detection") 
            print("Press 'Y' to toggle YOLO detection")
            print("Detection events will be logged to console")
            
            while True:
                ret, frame = self.cap.read()
                if not ret:
                    print("Failed to capture frame")
                    break
                
                self.frame_count += 1
                
                # Process frame
                processed_frame, detection_results = self.process_frame(frame)
                
                # Draw system info
                display_frame = self.draw_system_info(processed_frame, detection_results)
                
                # Display
                cv2.imshow("IDS Demo - Intrusion Detection System", display_frame)
                
                # Handle input
                key = cv2.waitKey(1) & 0xFF
                if not self.handle_keyboard_input(key):
                    break
                
                # Small delay
                time.sleep(0.01)
                
        except KeyboardInterrupt:
            print("\nDemo interrupted by user")
        except Exception as e:
            print(f"Demo error: {e}")
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources"""
        print("Shutting down IDS Demo...")
        
        if hasattr(self, 'cap'):
            self.cap.release()
        
        cv2.destroyAllWindows()
        print("Demo stopped")
    
    def has_known_faces_present(self, detection_results):
        """Check if any known faces are present in current detection"""
        if 'faces' in detection_results and detection_results['faces']:
            # Check if any detected face is not 'Unknown'
            known_faces = [name for name in detection_results['faces'] if name != 'Unknown']
            return len(known_faces) > 0
        return False

def main():
    """Main function"""
    try:
        demo = IDSDemo()
        demo.run()
    except Exception as e:
        print(f"Failed to start demo: {e}")

if __name__ == "__main__":
    main()


import cv2
import numpy as np
import threading
import time
from datetime import datetime
import os
from dotenv import load_dotenv

# Import custom modules
from motion_detector import MotionDetector
from enhanced_face_detector import EnhancedFaceDetector
from yolo_detector import YOLODetector
from sms_alert import SMSAlert

class IntrusionDetectionSystem:
    def __init__(self):
        """Initialize the Intrusion Detection System"""
        # Load environment variables
        load_dotenv(override=True)  # Force override existing env vars
        
        # System configuration
        self.camera_index = int(os.getenv('CAMERA_INDEX', 0))
        self.motion_threshold = int(os.getenv('MOTION_THRESHOLD', 500))
        self.face_threshold = float(os.getenv('FACE_RECOGNITION_THRESHOLD', 0.6))
        self.save_detections = os.getenv('SAVE_DETECTIONS', 'True').lower() == 'true'
        self.detection_save_path = os.getenv('DETECTION_SAVE_PATH', './detections/')
        
        # Create detections directory if it doesn't exist
        if self.save_detections and not os.path.exists(self.detection_save_path):
            os.makedirs(self.detection_save_path)
        
        # Initialize detectors
        print("Initializing detectors...")
        self.motion_detector = MotionDetector(threshold=self.motion_threshold)
        self.face_detector = EnhancedFaceDetector()
        self.yolo_detector = YOLODetector()
        self.sms_alert = SMSAlert()
        
        # System state
        self.running = False
        self.cap = None
        self.frame_count = 0
        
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
        
        print("Intrusion Detection System initialized successfully!")
    
    def initialize_camera(self):
        """Initialize camera capture"""
        self.cap = cv2.VideoCapture(self.camera_index)
        if not self.cap.isOpened():
            raise Exception(f"Failed to open camera at index {self.camera_index}")
        
        # Set camera properties for better performance
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        print(f"Camera initialized successfully at index {self.camera_index}")
    
    def process_frame(self, frame):
        """Process a single frame through all detectors"""
        detection_results = {
            'motion': False,
            'unknown_face': False,
            'yolo_person': False,
            'faces': [],
            'yolo_detections': 0
        }
        
        processed_frame = frame.copy()
        
        # Face Detection first (to check for known faces) - Run on EVERY frame
        if self.enable_face_detection:
            unknown_face_detected, face_frame, detected_names = self.face_detector.detect_faces(frame)
            if detected_names:  # If any faces detected
                detection_results['unknown_face'] = unknown_face_detected
                detection_results['faces'] = detected_names
                processed_frame = face_frame
                
                # Only send alerts for unknown faces
                if self.save_detections and unknown_face_detected:
                    saved_path = self.face_detector.save_unknown_face(
                        face_frame, self.detection_save_path
                    )
                    threading.Thread(
                        target=self.sms_alert.send_face_alert,
                        args=(detected_names, saved_path),
                        daemon=True
                    ).start()
        
        # Check if known faces are present (suppress other alerts if true)
        known_faces_present = self.has_known_faces_present(detection_results)
        
        # Motion Detection
        if self.enable_motion_detection:
            motion_detected, motion_frame = self.motion_detector.detect_motion(frame)
            if motion_detected:
                detection_results['motion'] = True
                processed_frame = motion_frame
                
                # Only send motion alerts if no known faces are present
                if self.save_detections and not known_faces_present:
                    saved_path = self.motion_detector.save_motion_frame(
                        motion_frame, self.detection_save_path
                    )
                    threading.Thread(
                        target=self.sms_alert.send_motion_alert,
                        args=(saved_path,),
                        daemon=True
                    ).start()
        
        # YOLO Detection (every 5th frame for performance)
        if self.enable_yolo_detection and self.frame_count % 5 == 0:
            person_detected, yolo_frame, detections = self.yolo_detector.detect_persons(frame)
            if person_detected:
                detection_results['yolo_person'] = True
                detection_results['yolo_detections'] = len(detections)
                processed_frame = yolo_frame
                
                # Only send YOLO alerts if no known faces are present
                if self.save_detections and not known_faces_present:
                    saved_path = self.yolo_detector.save_detection_frame(
                        yolo_frame, self.detection_save_path
                    )
                    threading.Thread(
                        target=self.sms_alert.send_yolo_alert,
                        args=(len(detections), saved_path),
                        daemon=True
                    ).start()
        
        return processed_frame, detection_results
    
    def draw_system_info(self, frame, detection_results):
        """Draw system information and status on frame"""
        height, width = frame.shape[:2]
        
        # System status
        cv2.putText(frame, "IDS ACTIVE", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        # Current time
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(frame, current_time, (10, height - 20), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Known faces status
        known_faces_present = self.has_known_faces_present(detection_results)
        if known_faces_present:
            cv2.putText(frame, "KNOWN FACE PRESENT - ALERTS SUPPRESSED", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            y_offset = 90
        else:
            y_offset = 70
        
        # Detection status
        if detection_results['motion']:
            status_text = "MOTION DETECTED"
            if known_faces_present:
                status_text += " (No Alert - Known Face)"
            cv2.putText(frame, status_text, (10, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            y_offset += 30
        
        if detection_results['unknown_face']:
            cv2.putText(frame, "UNKNOWN FACE DETECTED", (10, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            y_offset += 30
        
        if detection_results['yolo_person']:
            status_text = f"PERSON DETECTED (YOLO): {detection_results['yolo_detections']}"
            if known_faces_present:
                status_text += " (No Alert)"
            cv2.putText(frame, status_text, (10, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
        
        # Show detected faces
        if detection_results['faces']:
            faces_text = f"Faces: {', '.join(detection_results['faces'])}"
            cv2.putText(frame, faces_text, (10, height - 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
        
        # Controls info
        cv2.putText(frame, "Controls: Q-Quit, M-Motion, F-Face, Y-YOLO, S-Status", 
                   (10, height - 50), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
        
        return frame
    
    def handle_keyboard_input(self, key):
        """Handle keyboard input for system control"""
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
        elif key == ord('s') or key == ord('S'):
            self.sms_alert.send_system_status("Manual status check")
            self.last_key_time = current_time
        
        return True
    
    def run(self):
        """Main system loop"""
        try:
            self.initialize_camera()
            self.running = True
            
            # Send startup notification
            self.sms_alert.send_system_status("IDS System Started")
            
            print("Starting Intrusion Detection System...")
            print("Press 'Q' to quit, 'M' to toggle motion detection")
            print("Press 'F' to toggle face detection, 'Y' to toggle YOLO detection")
            print("Press 'S' to send status message")
            
            while self.running:
                ret, frame = self.cap.read()
                if not ret:
                    print("Failed to capture frame")
                    break
                
                self.frame_count += 1
                
                # Process frame through all detectors
                processed_frame, detection_results = self.process_frame(frame)
                
                # Draw system information
                display_frame = self.draw_system_info(processed_frame, detection_results)
                
                # Display frame
                cv2.imshow("Intrusion Detection System", display_frame)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                if not self.handle_keyboard_input(key):
                    break
                
                # Small delay to prevent excessive CPU usage
                time.sleep(0.01)
                
        except KeyboardInterrupt:
            print("\nSystem interrupted by user")
        except Exception as e:
            print(f"System error: {e}")
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources"""
        print("Shutting down Intrusion Detection System...")
        self.running = False
        
        if self.cap:
            self.cap.release()
        
        cv2.destroyAllWindows()
        
        # Send shutdown notification
        self.sms_alert.send_system_status("IDS System Stopped")
        
        print("System shutdown complete")
    
    def has_known_faces_present(self, detection_results):
        """Check if any known faces are present in current detection or recent cache"""
        current_time = time.time()
        
        # Check current frame for known faces
        if 'faces' in detection_results and detection_results['faces']:
            known_faces = [name for name in detection_results['faces'] if name != 'Unknown']
            if len(known_faces) > 0:
                # Update cache with current detection
                self.last_known_face_time = current_time
                return True
        
        # Check if we have recent known face detection in cache
        if current_time - self.last_known_face_time < self.known_face_cache_duration:
            return True
            
        return False

def main():
    """Main function to start the IDS"""
    try:
        ids = IntrusionDetectionSystem()
        ids.run()
    except Exception as e:
        print(f"Failed to start IDS: {e}")
        print("Please check your configuration and dependencies")

if __name__ == "__main__":
    main()

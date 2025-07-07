import cv2
import numpy as np
from datetime import datetime
import os

class MotionDetector:
    def __init__(self, threshold=500, min_area=5000):
        """
        Initialize motion detector
        
        Args:
            threshold: Sensitivity threshold for motion detection
            min_area: Minimum area of contour to be considered as motion
        """
        self.threshold = threshold
        self.min_area = min_area
        self.background_subtractor = cv2.createBackgroundSubtractorMOG2(
            detectShadows=True
        )
        self.motion_detected = False
        
    def detect_motion(self, frame):
        """
        Detect motion in the given frame
        
        Args:
            frame: Current video frame
            
        Returns:
            bool: True if motion detected, False otherwise
            frame: Frame with motion rectangles drawn
        """
        # Apply background subtraction
        fg_mask = self.background_subtractor.apply(frame)
        
        # Remove noise and fill holes
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(
            fg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        
        motion_detected = False
        motion_frame = frame.copy()
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > self.min_area:
                motion_detected = True
                # Draw rectangle around motion
                x, y, w, h = cv2.boundingRect(contour)
                cv2.rectangle(motion_frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                cv2.putText(motion_frame, "MOTION DETECTED", (x, y - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        self.motion_detected = motion_detected
        return motion_detected, motion_frame
    
    def save_motion_frame(self, frame, save_path):
        """Save frame when motion is detected"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"motion_{timestamp}.jpg"
        filepath = os.path.join(save_path, filename)
        cv2.imwrite(filepath, frame)
        return filepath

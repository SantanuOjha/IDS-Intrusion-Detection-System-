from ultralytics import YOLO
import cv2
import numpy as np
from datetime import datetime
import os

class YOLODetector:
    def __init__(self, model_path="yolov8n.pt", confidence_threshold=0.5):
        """
        Initialize YOLO detector
        
        Args:
            model_path: Path to YOLO model file
            confidence_threshold: Minimum confidence for detections
        """
        self.model = YOLO(model_path)
        self.confidence_threshold = confidence_threshold
        self.person_class_id = 0  # Person class in COCO dataset
        
    def detect_persons(self, frame):
        """
        Detect persons in the given frame using YOLO
        
        Args:
            frame: Current video frame
            
        Returns:
            bool: True if person detected, False otherwise
            frame: Frame with detection boxes
            list: List of detection coordinates
        """
        results = self.model(frame, verbose=False)
        person_detected = False
        detection_frame = frame.copy()
        detections = []
        
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for box in boxes:
                    # Get class ID and confidence
                    class_id = int(box.cls[0])
                    confidence = float(box.conf[0])
                    
                    # Check if it's a person with sufficient confidence
                    if class_id == self.person_class_id and confidence > self.confidence_threshold:
                        person_detected = True
                        
                        # Get bounding box coordinates
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        detections.append((x1, y1, x2, y2, confidence))
                        
                        # Draw bounding box
                        cv2.rectangle(detection_frame, (x1, y1), (x2, y2), (255, 0, 0), 2)
                        cv2.putText(detection_frame, f"Person {confidence:.2f}", 
                                   (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
        
        return person_detected, detection_frame, detections
    
    def save_detection_frame(self, frame, save_path):
        """Save frame when person is detected"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"yolo_detection_{timestamp}.jpg"
        filepath = os.path.join(save_path, filename)
        cv2.imwrite(filepath, frame)
        return filepath

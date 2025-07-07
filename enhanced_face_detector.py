import cv2
import numpy as np
import face_recognition
import os
import pickle
from datetime import datetime

class EnhancedFaceDetector:
    def __init__(self, known_faces_path="known_faces", encodings_file="face_encodings.pkl"):
        """
        Initialize enhanced face detector with real face recognition
        
        Args:
            known_faces_path: Path to directory containing known face images
            encodings_file: File to store/load face encodings
        """
        self.known_faces_path = known_faces_path
        self.encodings_file = encodings_file
        self.known_face_encodings = []
        self.known_face_names = []
        
        # Create known faces directory if it doesn't exist
        if not os.path.exists(self.known_faces_path):
            os.makedirs(self.known_faces_path)
            print(f"Created {self.known_faces_path} directory")
        
        # Load existing face encodings or create new ones
        self.load_known_faces()
        
        print(f"Enhanced Face Detector initialized with {len(self.known_face_names)} known faces")
    
    def load_known_faces(self):
        """Load face encodings from file or generate them from images"""
        # Try to load existing encodings
        if os.path.exists(self.encodings_file):
            try:
                with open(self.encodings_file, 'rb') as f:
                    data = pickle.load(f)
                    self.known_face_encodings = data['encodings']
                    self.known_face_names = data['names']
                print(f"Loaded {len(self.known_face_names)} face encodings from {self.encodings_file}")
                return
            except Exception as e:
                print(f"Error loading encodings: {e}")
        
        # Generate new encodings from images
        self.generate_face_encodings()
    
    def generate_face_encodings(self):
        """Generate face encodings from images in known_faces directory"""
        print("Generating face encodings from images...")
        self.known_face_encodings = []
        self.known_face_names = []
        
        # Process each image in the known_faces directory
        for filename in os.listdir(self.known_faces_path):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                # Extract name from filename (remove extension and timestamp if present)
                name = os.path.splitext(filename)[0]
                # Remove timestamp pattern if present (e.g., "John_20241205_143022.jpg" -> "John")
                if '_' in name and len(name.split('_')[-1]) == 6:  # Check if last part looks like timestamp
                    name = '_'.join(name.split('_')[:-1])
                
                image_path = os.path.join(self.known_faces_path, filename)
                
                try:
                    # Load image and get encoding
                    image = face_recognition.load_image_file(image_path)
                    encodings = face_recognition.face_encodings(image)
                    
                    if len(encodings) > 0:
                        # Use the first face found in the image
                        self.known_face_encodings.append(encodings[0])
                        self.known_face_names.append(name)
                        print(f"Added face encoding for: {name}")
                    else:
                        print(f"No face found in {filename}")
                        
                except Exception as e:
                    print(f"Error processing {filename}: {e}")
        
        # Save encodings to file
        self.save_encodings()
    
    def save_encodings(self):
        """Save face encodings to file"""
        try:
            data = {
                'encodings': self.known_face_encodings,
                'names': self.known_face_names
            }
            with open(self.encodings_file, 'wb') as f:
                pickle.dump(data, f)
            print(f"Saved {len(self.known_face_names)} face encodings to {self.encodings_file}")
        except Exception as e:
            print(f"Error saving encodings: {e}")
    
    def add_known_face(self, image_path, name):
        """Add a new known face from an image file"""
        try:
            # Load and process the image
            image = face_recognition.load_image_file(image_path)
            encodings = face_recognition.face_encodings(image)
            
            if len(encodings) == 0:
                print(f"No face found in {image_path}")
                return False
            
            # Add the first face encoding found
            encoding = encodings[0]
            
            # Check if this person already exists
            if name in self.known_face_names:
                # Update existing encoding
                index = self.known_face_names.index(name)
                self.known_face_encodings[index] = encoding
                print(f"Updated face encoding for {name}")
            else:
                # Add new person
                self.known_face_encodings.append(encoding)
                self.known_face_names.append(name)
                print(f"Added new face encoding for {name}")
            
            # Copy image to known_faces directory
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            new_filename = f"{name}_{timestamp}.jpg"
            new_path = os.path.join(self.known_faces_path, new_filename)
            
            # Convert and save image
            cv_image = cv2.imread(image_path)
            if cv_image is not None:
                cv2.imwrite(new_path, cv_image)
                print(f"Saved face image as {new_filename}")
            
            # Save updated encodings
            self.save_encodings()
            return True
            
        except Exception as e:
            print(f"Error adding known face: {e}")
            return False
    
    def detect_faces(self, frame):
        """
        Detect and recognize faces in the given frame
        
        Args:
            frame: Current video frame
            
        Returns:
            bool: True if unknown faces detected
            frame: Frame with face rectangles and labels
            list: List of detected face names
        """
        # Resize frame for faster processing
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
        
        # Find face locations and encodings
        face_locations = face_recognition.face_locations(rgb_small_frame)
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
        
        face_frame = frame.copy()
        detected_names = []
        unknown_face_detected = False
        
        for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
            # Scale back up face locations since the frame we detected in was scaled down
            top *= 4
            right *= 4
            bottom *= 4
            left *= 4
            
            # See if the face is a match for any known face
            matches = face_recognition.compare_faces(self.known_face_encodings, face_encoding, tolerance=0.6)
            name = "Unknown"
            
            # Use the known face with the smallest distance to the new face
            face_distances = face_recognition.face_distance(self.known_face_encodings, face_encoding)
            
            if len(face_distances) > 0:
                best_match_index = np.argmin(face_distances)
                if matches[best_match_index]:
                    name = self.known_face_names[best_match_index]
            
            detected_names.append(name)
            
            # Set unknown flag if we found an unknown face
            if name == "Unknown":
                unknown_face_detected = True
            
            # Draw rectangle and label
            if name == "Unknown":
                color = (0, 0, 255)  # Red for unknown
                label_text = "UNKNOWN PERSON!"
            else:
                color = (0, 255, 0)  # Green for known
                label_text = f"KNOWN: {name}"
            
            # Draw face rectangle
            cv2.rectangle(face_frame, (left, top), (right, bottom), color, 2)
            
            # Draw label background
            cv2.rectangle(face_frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
            cv2.putText(face_frame, name, (left + 6, bottom - 6),
                       cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
            
            # Draw alert text above face
            cv2.putText(face_frame, label_text, (left, top - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        return unknown_face_detected, face_frame, detected_names
    
    def save_unknown_face(self, frame, save_path):
        """Save frame when unknown face is detected"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"unknown_face_{timestamp}.jpg"
        filepath = os.path.join(save_path, filename)
        cv2.imwrite(filepath, frame)
        return filepath
    
    def capture_face_for_training(self, frame, name, face_locations):
        """Capture and save a face for training purposes"""
        if len(face_locations) == 0:
            return False
        
        # Get the largest face (assume it's the main subject)
        areas = [(bottom - top) * (right - left) for top, right, bottom, left in face_locations]
        largest_face_index = np.argmax(areas)
        top, right, bottom, left = face_locations[largest_face_index]
        
        # Extract face region with some padding
        padding = 50
        face_image = frame[max(0, top-padding):min(frame.shape[0], bottom+padding),
                          max(0, left-padding):min(frame.shape[1], right+padding)]
        
        # Save face image
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{name}_{timestamp}.jpg"
        filepath = os.path.join(self.known_faces_path, filename)
        cv2.imwrite(filepath, face_image)
        
        print(f"Captured face for {name}: {filename}")
        
        # Add to known faces
        self.add_known_face(filepath, name)
        return True
    
    def list_known_faces(self):
        """Return list of known face names"""
        return list(set(self.known_face_names))  # Remove duplicates
    
    def remove_known_face(self, name):
        """Remove a known face"""
        indices_to_remove = [i for i, face_name in enumerate(self.known_face_names) if face_name == name]
        
        for index in reversed(indices_to_remove):  # Remove in reverse order to maintain indices
            del self.known_face_encodings[index]
            del self.known_face_names[index]
        
        # Remove image files
        for filename in os.listdir(self.known_faces_path):
            if filename.startswith(f"{name}_") and filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                os.remove(os.path.join(self.known_faces_path, filename))
        
        # Save updated encodings
        self.save_encodings()
        print(f"Removed {len(indices_to_remove)} encodings for {name}")

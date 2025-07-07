from twilio.rest import Client
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

class SMSAlert:
    def __init__(self):
        """Initialize SMS alert system with Twilio"""
        load_dotenv(override=True)  # Force override existing env vars
        
        self.account_sid = os.getenv('TWILIO_ACCOUNT_SID')
        self.auth_token = os.getenv('TWILIO_AUTH_TOKEN')
        self.twilio_number = os.getenv('TWILIO_PHONE_NUMBER')
        self.recipient_number = os.getenv('RECIPIENT_PHONE_NUMBER')
        
        # Initialize Twilio client
        if all([self.account_sid, self.auth_token, self.twilio_number, self.recipient_number]):
            self.client = Client(self.account_sid, self.auth_token)
            self.enabled = True
        else:
            print("Warning: Twilio credentials not configured. SMS alerts disabled.")
            self.enabled = False
        
        # Alert cooldown to prevent spam
        self.last_alert_time = {}
        self.cooldown_seconds = int(os.getenv('ALERT_COOLDOWN_SECONDS', 60))
    
    def can_send_alert(self, alert_type):
        """Check if enough time has passed since last alert of this type"""
        if alert_type not in self.last_alert_time:
            return True
        
        time_since_last = datetime.now() - self.last_alert_time[alert_type]
        return time_since_last.total_seconds() > self.cooldown_seconds
    
    def send_motion_alert(self, image_path=None):
        """Send SMS alert for motion detection"""
        if not self.enabled or not self.can_send_alert('motion'):
            return False
        
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            message_body = f"🚨 MOTION DETECTED 🚨\nTime: {timestamp}\nLocation: Security Camera"
            
            if image_path:
                message_body += f"\nImage saved: {os.path.basename(image_path)}"
            
            message = self.client.messages.create(
                body=message_body,
                from_=self.twilio_number,
                to=self.recipient_number
            )
            
            self.last_alert_time['motion'] = datetime.now()
            print(f"Motion alert sent successfully. SID: {message.sid}")
            return True
            
        except Exception as e:
            print(f"Failed to send motion alert: {e}")
            return False
    
    def send_face_alert(self, detected_faces, image_path=None):
        """Send SMS alert for unknown face detection"""
        if not self.enabled or not self.can_send_alert('face'):
            return False
        
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            unknown_faces = [name for name in detected_faces if name == "Unknown"]
            
            if unknown_faces:
                message_body = f"🚨 INTRUDER ALERT 🚨\nTime: {timestamp}\nUnknown face(s) detected: {len(unknown_faces)}"
            else:
                message_body = f"👤 FACE DETECTED\nTime: {timestamp}\nKnown faces: {', '.join(detected_faces)}"
            
            if image_path:
                message_body += f"\nImage saved: {os.path.basename(image_path)}"
            
            message = self.client.messages.create(
                body=message_body,
                from_=self.twilio_number,
                to=self.recipient_number
            )
            
            self.last_alert_time['face'] = datetime.now()
            print(f"Face alert sent successfully. SID: {message.sid}")
            return True
            
        except Exception as e:
            print(f"Failed to send face alert: {e}")
            return False
    
    def send_yolo_alert(self, detections_count, image_path=None):
        """Send SMS alert for YOLO person detection"""
        if not self.enabled or not self.can_send_alert('yolo'):
            return False
        
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            message_body = f"👁️ PERSON DETECTED (YOLO)\nTime: {timestamp}\nPersons detected: {detections_count}"
            
            if image_path:
                message_body += f"\nImage saved: {os.path.basename(image_path)}"
            
            message = self.client.messages.create(
                body=message_body,
                from_=self.twilio_number,
                to=self.recipient_number
            )
            
            self.last_alert_time['yolo'] = datetime.now()
            print(f"YOLO alert sent successfully. SID: {message.sid}")
            return True
            
        except Exception as e:
            print(f"Failed to send YOLO alert: {e}")
            return False
    
    def send_system_status(self, status="System Online"):
        """Send system status message"""
        if not self.enabled:
            return False
        
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            message_body = f"🔐 IDS STATUS\nTime: {timestamp}\nStatus: {status}"
            
            message = self.client.messages.create(
                body=message_body,
                from_=self.twilio_number,
                to=self.recipient_number
            )
            
            print(f"Status message sent successfully. SID: {message.sid}")
            return True
            
        except Exception as e:
            print(f"Failed to send status message: {e}")
            return False

import threading
import time
import cv2
import numpy as np
import mediapipe as mp
from utils import is_hand_open, estimate_distance, calculate_hand_angle

# Detect if we are on Raspberry Pi or PC
try:
    from picamera2 import Picamera2 # type: ignore
    ON_RASPBERRY_PI = True
    print("System: Raspberry Pi detected (Using Picamera2)")
except ImportError:
    ON_RASPBERRY_PI = False
    print("System: PC/Windows detected (Using OpenCV Webcam)")

class CameraWorker(threading.Thread):
    def __init__(self, resolution=(640, 480)):
        super().__init__()
        self.resolution = resolution
        self.running = True
        self.lock = threading.Lock()
        
        # Placeholder for data
        # self.output_data = {
        #     "frame": None, 
        #     "frame_ready": False ,
        #     "landmarks": [],       # To draw the green box
        #     "handedness": "None",  # Left vs Right
        #     "is_open": False,      # Fist vs Palm
        #     "tracking": False      # True if a hand is visible
        # }

        # Placeholder for data
        self.output_data = {
            "frame": None, 
            "frame_ready": False,
            # We removed "landmarks", "handedness", "is_open", "tracking"
            # Instead, we now store a list of valid hands here:
            "hands_list": [] 
        }

        # Initialize MediaPipe Hands
        self.mp_hands = mp.solutions.hands.Hands(
            static_image_mode=False,     # False = Treat as video (faster)
            max_num_hands=2,             # Only track 1 hand
            model_complexity=0,          # 0 = Fastest model (for Raspberry Pi)
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )

        # --- CAMERA INITIALIZATION ---
        if ON_RASPBERRY_PI:
            self.picam2 = Picamera2()
            config = self.picam2.create_preview_configuration(
                main={"size": self.resolution, "format": "RGB888"}
            )
            self.picam2.configure(config)
            self.picam2.start()
            print("Camera: PiCamera2 Started")
            
        else:
            self.cap = cv2.VideoCapture(0)
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.resolution[0])
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.resolution[1])
            if not self.cap.isOpened():
                print("Error: Could not open webcam.")
            else:
                print("Camera: OpenCV Webcam Started")
        
    
    def run(self):
        while self.running:
            # 1. Get Frame
            frame = None
            if ON_RASPBERRY_PI:
                try:
                    frame = self.picam2.capture_array()
                except:
                    pass
            else:
                ret, raw = self.cap.read()
                if ret:
                    frame = cv2.cvtColor(raw, cv2.COLOR_BGR2RGB)
                    frame = cv2.flip(frame, 1)

           # 2. Process with AI (If we have a frame)
            if frame is not None:
                results = self.mp_hands.process(frame)
                
                valid_hands = [] # Temporary list for this frame

                if results.multi_hand_landmarks:
                    # Zip landmarks together with handedness (Left/Right)
                    # Note: MediaPipe sometimes mismatches handedness count, so we check lengths
                    count = len(results.multi_hand_landmarks)
                    
                    for i in range(count):
                        lms_obj = results.multi_hand_landmarks[i]
                        lms = lms_obj.landmark
                        
                        # A. Calculate Distance
                        dist_cm = estimate_distance(lms, self.resolution[0], self.resolution[1])
                        
                        # B. Filter: Only keep if within 110 cm
                        if dist_cm <= 110:
                            is_open = is_hand_open(lms)
                            angle = calculate_hand_angle(lms, self.resolution[0], self.resolution[1])
                                
                            label = "Unknown"
                            if results.multi_handedness and i < len(results.multi_handedness):
                                label = results.multi_handedness[i].classification[0].label

                            valid_hands.append({
                                "landmarks": lms,
                                "handedness": label,
                                "is_open": is_open,
                                "distance": int(dist_cm),
                                "angle": angle 
                            })

                # 3. Save to Shared Mailbox
                with self.lock:
                    self.output_data["frame"] = frame
                    self.output_data["frame_ready"] = True
                    self.output_data["hands_list"] = valid_hands # Save the list

            time.sleep(0.01)

   
    def stop(self):
        """Call this to shut down the camera safely."""
        self.running = False
        if ON_RASPBERRY_PI:
            self.picam2.stop()
        else:
            if self.cap.isOpened():
                self.cap.release()
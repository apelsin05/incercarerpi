# utils.py

import mediapipe as mp
import mediapipe as mp
import math

def get_bounding_box(landmarks, frame_width, frame_height):
    """
    Calculates the green box coordinates (x, y, w, h) around the hand.
    """
    x_coords = [lm.x for lm in landmarks]
    y_coords = [lm.y for lm in landmarks]

    min_x = int(min(x_coords) * frame_width)
    max_x = int(max(x_coords) * frame_width)
    min_y = int(min(y_coords) * frame_height)
    max_y = int(max(y_coords) * frame_height)

    padding = 20
    min_x = max(0, min_x - padding)
    min_y = max(0, min_y - padding)
    width = (max_x - min_x) + (padding * 2)
    height = (max_y - min_y) + (padding * 2)

    return (min_x, min_y, width, height)

def is_hand_open(landmarks):
    """
     check: Are fingers extended?
    Returns True if Open Palm, False if Fist/Closed.
    Returns True if at least 4 fingers are open.
    """
    # Finger tips IDs: 8 (Index), 12 (Middle), 16 (Ring), 20 (Pinky)
    # Finger base IDs: 6, 10, 14, 18
    # If the Tip is higher (smaller Y) than the Base, the finger is open.
    
    # 0 = Wrist
    # Tips: 8, 12, 16, 20
    # PIP Joints (Middle Knuckles): 6, 10, 14, 18
    tips = [8, 12, 16, 20]
    pips = [6, 10, 14, 18]
    wrist = landmarks[0]

    open_fingers = 0
    for i in range(4):
        tip = landmarks[tips[i]]
        pip = landmarks[pips[i]]

        # Calculate distance from wrist to tip vs wrist to PIP
        # We don't need square root for comparison, sum of squares is enough
        dist_wrist_tip = (tip.x - wrist.x)**2 + (tip.y - wrist.y)**2
        dist_wrist_pip = (pip.x - wrist.x)**2 + (pip.y - wrist.y)**2

        # If Tip is further from wrist than the knuckle, it's open
        if dist_wrist_tip > dist_wrist_pip:
            open_fingers += 1

    # Thumb logic (optional but good): Check if tip is away from palm center
    # For now, 4 fingers is a solid "Open" state
    return open_fingers >= 4

def calculate_hand_angle(landmarks, frame_width, frame_height):
    """
    Calculates rotation (degrees) relative to vertical.
    Fixes aspect ratio distortion and forces:
    - Left Tilt = Negative (-)
    - Right Tilt = Positive (+)
    """
    wrist = landmarks[0]
    middle_base = landmarks[9]

    # 1. Convert to Pixels (Critical for correct angle on non-square windows)
    w_x, w_y = wrist.x * frame_width, wrist.y * frame_height
    m_x, m_y = middle_base.x * frame_width, middle_base.y * frame_height

    # 2. Calculate vector
    dx = m_x - w_x
    dy = m_y - w_y

    # 3. Calculate Angle in Degrees
    # We use -dy because screen Y increases downwards
    rads = math.atan2(dx, -dy) 
    degrees = math.degrees(rads)

    # 4. Filter Noise (Optional: force 0 if very straight)
    if abs(degrees) < 3: 
        degrees = 0
        
    return int(degrees)

def estimate_distance(landmarks, frame_width, frame_height):
    """
    Estimates distance (cm) using the Pinhole Camera Model.
    Formula: Distance = (Real_Width * Focal_Length) / Apparent_Width_in_Pixels
    """
    # 1. Calculate the width of the palm in pixels
    # We use landmarks 5 (Index Base) and 17 (Pinky Base) for stability
    x1, y1 = landmarks[5].x * frame_width, landmarks[5].y * frame_height
    x2, y2 = landmarks[17].x * frame_width, landmarks[17].y * frame_height
    
    # Euclidean distance between 5 and 17 in pixels
    pixel_width = ((x2 - x1)**2 + (y2 - y1)**2)**0.5

    # 2. Real world constants
    REAL_HAND_WIDTH = 9.0  # cm (approx avg palm width)
    FOCAL_LENGTH = 600     # Approximate focal length for 640x480 webcam (Tune this!)

    if pixel_width == 0: return 0 # Avoid division by zero
    
    distance = (REAL_HAND_WIDTH * FOCAL_LENGTH) / pixel_width
    return distance
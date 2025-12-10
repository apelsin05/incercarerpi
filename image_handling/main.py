import pygame
import sys
import numpy as np
from camera_thread import CameraWorker
from utils import get_bounding_box # <--- Import our math function

# --- CONFIGURATION ---
WINDOW_WIDTH = 640
WINDOW_HEIGHT = 480

def main():
    # 1. Initialize Pygame
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Hand Tracker v1")
    clock = pygame.time.Clock()
    
    # <--- Setup Font for writing text on screen
    font = pygame.font.SysFont("Arial", 24, bold=True)

    # 2. Start the Background Worker
    print("Starting Camera Thread...")
    worker = CameraWorker(resolution=(WINDOW_WIDTH, WINDOW_HEIGHT))
    worker.start()

    running = True
    while running:
        # --- A. Event Handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        # --- B. Get Data from Worker ---
        current_hands = [] # Default to empty
        frame_surface = None
        
        if worker.output_data["frame_ready"]:
            with worker.lock:
                # 1. Get the frame
                frame_data = worker.output_data["frame"].copy()
                
                # 2. Get the list of hands (Deep copy to be safe)
                current_hands = list(worker.output_data["hands_list"]) 

            # Prepare the video surface
            frame_data = frame_data.swapaxes(0, 1)
            frame_surface = pygame.surfarray.make_surface(frame_data)

        # --- C. Draw Video Feed (Background) ---
        if frame_surface:
            screen.blit(frame_surface, (0, 0))
        else:
            # Optional: Draw black screen if camera isn't ready
            screen.fill((0, 0, 0))

        # --- D. Draw Overlay (The New Logic) ---
        # Loop through the list we got from the worker
        for hand in current_hands:
            landmarks = hand["landmarks"]
            is_open = hand["is_open"]
            hand_type = hand["handedness"]
            dist = hand["distance"]
            angle = hand["angle"]  # <--- RETRIEVE ANGLE

            # 1. Get Coordinates
            x, y, w, h = get_bounding_box(landmarks, WINDOW_WIDTH, WINDOW_HEIGHT)
            
            # 2. Pick Color
            color = (0, 255, 0) if is_open else (255, 0, 0)
            status_text = "OPEN" if is_open else "CLOSED"

            # 3. Draw Box
            pygame.draw.rect(screen, color, (x, y, w, h), 3)


            # 4. Draw Text (Status + Distance)
            label_1 = f"{hand_type}: {status_text} ({dist}cm)"
            text_surf_1 = font.render(label_1, True, color)
            screen.blit(text_surf_1, (x, y - 30))

            # 5. Draw Angle (Only if open, or always - your choice)
            if is_open:
                label_2 = f"Angle: {angle}°"
                text_surf_2 = font.render(label_2, True, (255, 255, 0)) # Yellow color
                screen.blit(text_surf_2, (x, y - 55)) # Draw slightly above the previous text

        # --- E. Update Display ---
        pygame.display.flip()
        clock.tick(60)

    # --- CLEANUP ---
    print("Stopping Camera Thread...")
    worker.stop()
    worker.join()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
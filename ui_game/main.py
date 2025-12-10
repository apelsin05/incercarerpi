import sys
import os
import cv2
import numpy as np
from PySide6 import QtCore, QtWidgets, QtGui

# --- 1. REZOLVARE IMPORTURI (Folder Vecin 'image_handling') ---
# Aflăm unde este acest fișier (main.py)
current_dir = os.path.dirname(os.path.abspath(__file__))
# Construim calea către folderul vecin
image_handling_path = os.path.join(current_dir, '..', 'image_handling')
# Adăugăm calea în sistem pentru ca Python să găsească camera_thread și utils
sys.path.append(os.path.abspath(image_handling_path))
# -----------------------------------------------------------

from camera_thread import CameraWorker
from utils import get_bounding_box
from radio_app import MainWindow

class DebugWindow(QtWidgets.QWidget):
    """
    Fereastră de debug care arată ce vede camera:
    - Bounding Box-uri (Verde/Roșu)
    - Distanța și Unghiul
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Hand Tracker Debug")
        self.resize(640, 480)
        self.label = QtWidgets.QLabel(self)
        self.label.setGeometry(0, 0, 640, 480)

    def update_frame(self, frame, hands_list):
        if frame is None:
            return

        # Copiem frame-ul pentru a desena pe el fără a afecta originalul
        debug_frame = frame.copy()
        h, w, c = debug_frame.shape

        for hand in hands_list:
            landmarks = hand["landmarks"]
            is_open = hand["is_open"]
            hand_type = hand["handedness"] # Label-ul softului (Right/Left)
            dist = hand["distance"]
            angle = hand["angle"]

            # 1. Calculăm Bounding Box
            bx, by, bw, bh = get_bounding_box(landmarks, w, h)
            color = (0, 255, 0) if is_open else (255, 0, 0)
            
            # 2. Desenăm cutia
            cv2.rectangle(debug_frame, (bx, by), (bx + bw, by + bh), color, 3)

            # 3. Text Info (Tip mână, Distanță)
            label_1 = f"{hand_type}: {dist}cm"
            cv2.putText(debug_frame, label_1, (bx, by - 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

            # 4. Unghiul (Galben)
            if is_open:
                label_2 = f"Angle: {angle} deg"
                cv2.putText(debug_frame, label_2, (bx, by - 55), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

        # Conversie imagine OpenCV (BGR) -> Qt (RGB) pentru afișare
        bytes_per_line = 3 * w
        q_img = QtGui.QImage(debug_frame.data, w, h, bytes_per_line, QtGui.QImage.Format_RGB888)
        self.label.setPixmap(QtGui.QPixmap.fromImage(q_img))


class RadioController:
    """
    Creierul aplicației: Leagă Camera (Senzorii) de Interfață (UI).
    """
    def __init__(self):
        self.app = QtWidgets.QApplication(sys.argv)
        
        # 1. Pornim Interfața Jocului (Radio UI)
        self.window = MainWindow()
        self.window.show()

        # 2. Pornim Fereastra de Debug
        self.debug_window = DebugWindow()
        self.debug_window.show()

        # 3. Pornim Camera în fundal
        print("System: Starting Camera Thread...")
        self.worker = CameraWorker(resolution=(640, 480))
        self.worker.start()

        # 4. Timer care rulează bucla principală (30 FPS)
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.update_loop)
        self.timer.start(33) 

    def update_loop(self):
        """Bucla care verifică mâinile și trimite comenzi."""
        if self.worker.output_data["frame_ready"]:
            
            # Citim datele în siguranță
            with self.worker.lock:
                hands = list(self.worker.output_data["hands_list"])
                frame = self.worker.output_data["frame"]

            # A. Update Vizual (Debug Window)
            self.debug_window.update_frame(frame, hands)
            
            # B. LOGICA DE CONTROL
            for hand in hands:
                label = hand["handedness"] 
                
                # Inversăm unghiul (-angle) pentru a corecta efectul de oglindă
                # Astfel, rotirea naturală spre dreapta devine pozitivă
                angle = hand["angle"]

                # --- CAZUL 1: Label "Left" ---
                # Cerință: Mâna stângă funcționează ca un SWITCH BOOLEAN (fără grade)
                if label == "Left": 
                    current_mode = self.window.phone.wave.mode
                    
                    # Prag mic (5 grade) doar pentru a evita tremurul mâinii
                    # În rest, funcționează instantaneu stânga/dreapta
                    if angle < -5: 
                        # Înclinare Stânga -> AM
                        if current_mode != "AM":
                            self.window.phone.action_am()
                            
                    elif angle > 5:
                        # Înclinare Dreapta -> FM
                        if current_mode != "FM":
                            self.window.phone.action_fm()

                # --- CAZUL 2: Label "Right" ---
                # Cerință: Mâna dreaptă controlează TUNERUL (Analogic/Grade)
                elif label == "Right":
                    self.window.phone.btn_right.set_angle(angle)

    def run(self):
        """Rulează aplicația."""
        try:
            sys.exit(self.app.exec())
        except SystemExit:
            print("System: Shutting down...")
            self.worker.stop()
            self.worker.join()

if __name__ == "__main__":
    controller = RadioController()
    controller.run()
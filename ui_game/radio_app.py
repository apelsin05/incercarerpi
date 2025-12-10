import sys
import random
import string
import os
import time  # <--- IMPORT NECESAR PENTRU CRONOMETRU
from PySide6 import QtCore, QtWidgets
from widgets import GridBackground, MessageCard, RadioWaveWidget, HalfCircleControl
from styles import COLOR_BG_DARK

class PhoneCanvas(QtWidgets.QWidget):
    """Main container that mimics a mobile screen."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.bg = GridBackground(self)
        self.card = MessageCard(self)
        self.wave = RadioWaveWidget(self)
        self.btn_left = HalfCircleControl("left", self)
        self.btn_right = HalfCircleControl("right", self)
        
        # --- GAME LOGIC VARIABLES ---
        self.original_phrase = ""      # Fraza corectă
        self.target_angle = 0          # Unghiul secret (-90 la 90)
        self.target_mode = "AM"        # Modulul corect (AM sau FM)
        self.reception_range = 15      # Marja de eroare
        
        # Variabile de stare
        self.last_update_angle = -999 
        self.level_solved = False      # Dacă nivelul a fost terminat
        self.start_time = 0            # Când a început nivelul
        
        self.btn_left.singleClicked.connect(self.action_am)
        self.btn_left.doubleClicked.connect(self.action_fm)
        
        # Conectăm rotirea butonului din dreapta la logica de noise
        self.btn_right.angleChanged.connect(self.update_tuner_noise)

        # <--- SETUP GAME ON LAUNCH --->
        self.setup_game()

    def setup_game(self):
        """Initializes the game state."""
        # 1. Încarcă fraza
        self.load_fortune()
        
        # 2. Alege unghiul secret random (-80 la 80)
        self.target_angle = random.randint(-80, 80)
        
        # 3. Alege modulul corect random (AM sau FM)
        self.target_mode = random.choice(["AM", "FM"])
        
        # 4. Resetăm starea
        self.level_solved = False
        self.card.setSuccess(False) # Resetăm chenarul la culoarea normală
        
        print(f"DEBUG: Target Angle: {self.target_angle} | Target Mode: {self.target_mode}")
        
        # 5. Pornim Cronometrul
        self.start_time = time.time()
        
        # 6. Aplică noise-ul inițial
        self.update_tuner_noise(0, force=True)

    def load_fortune(self):
        """Reads a random line from fortunes.txt relative to this script file."""
        script_dir = os.path.dirname(os.path.abspath(__file__))
        filename = os.path.join(script_dir, "fortunes.txt")
        
        if not os.path.exists(filename):
            self.original_phrase = "No fortune file found."
            return

        try:
            with open(filename, "r", encoding="utf-8") as f:
                lines = f.readlines()
            if lines:
                self.original_phrase = random.choice(lines).strip()
            else:
                self.original_phrase = "Ghinion. File is empty."
        except Exception as e:
            print(f"Error reading fortunes: {e}")
            self.original_phrase = "Error loading fortune."

    def update_tuner_noise(self, current_angle, force=False):
        """
        Calculates noise level.
        Updates ONLY if moved > 10 degrees OR if inside the 'Sweet Spot'.
        Also Checks for WIN CONDITION.
        """
        # Dacă nivelul e deja rezolvat, nu mai facem nimic
        if self.level_solved:
            return

        # 1. Distanța până la țintă
        diff = abs(current_angle - self.target_angle)
        
        # 2. Sensitivity Check (Optimizare performanță vizuală)
        is_sweet_spot = diff < 5
        moved_enough = abs(current_angle - self.last_update_angle) >= 10
        
        if not force and not is_sweet_spot and not moved_enough:
            return 

        self.last_update_angle = current_angle

        # 3. Calcul Nivel Noise (0.0 = Clar, 1.0 = Zgomot)
        if diff < 3:
            noise_level = 0.0
        elif diff > self.reception_range:
            noise_level = 1.0
        else:
            noise_level = (diff - 3) / (self.reception_range - 3)

        # 4. Verificăm dacă suntem pe modul corect
        current_mode = self.wave.mode
        is_mode_correct = (current_mode == self.target_mode)
        
        # Dacă modul e greșit, noise-ul nu scade niciodată la 0
        if not is_mode_correct:
            noise_level = max(0.5, noise_level) # Păstrăm măcar 50% noise

        # 5. Generează textul
        scrambled_text = self.apply_static_to_text(self.original_phrase, noise_level)
        self.card.setText(scrambled_text)
        
        # 6. --- WIN CONDITION ---
        # Dacă textul e perfect clar (noise 0) și modul e corect
        if noise_level == 0.0 and is_mode_correct:
            self.finish_level()

    def finish_level(self):
        """Se apelează când jucătorul a găsit soluția."""
        self.level_solved = True
        
        # Calculăm timpul
        elapsed_time = time.time() - self.start_time
        print(f"NIVEL COMPLET! Timp: {elapsed_time:.2f} secunde")
        
        # Facem chenarul verde
        self.card.setSuccess(True)
        
        # Declanșăm închiderea după 2 secunde (2000 ms)
        QtCore.QTimer.singleShot(2000, self.close_application)

    def close_application(self):
        """Închide aplicația."""
        print("Closing application...")
        QtWidgets.QApplication.quit()

    def apply_static_to_text(self, text, noise_level):
        """
        Scrambles letters based on noise_level.
        """
        if noise_level <= 0:
            return text

        result = []
        
        current_mode = self.wave.mode 
        
        if current_mode == self.target_mode:
            noise_pool = string.ascii_letters
        else:
            noise_pool = string.digits + string.ascii_letters

        for char in text:
            if char.isspace():
                result.append(" ")
            elif char in ".,!?-":
                result.append(char)
            else:
                if random.random() < noise_level:
                    result.append(random.choice(noise_pool))
                else:
                    result.append(char)
        
        return "".join(result)

    def action_am(self):
        self.btn_left.set_selection("AM")
        self.wave.set_mode("AM")
        self.update_tuner_noise(self.btn_right.current_angle, force=True)

    def action_fm(self):
        self.btn_left.set_selection("FM")
        self.wave.set_mode("FM")
        self.update_tuner_noise(self.btn_right.current_angle, force=True)

    def resizeEvent(self, event):
        w, h = self.width(), self.height()
        self.bg.setGeometry(0, 0, w, h)
        
        card_h = int(h * 0.15)
        card_w = int(w * 0.85)
        self.card.setGeometry((w - card_w)//2, int(h * 0.05), card_w, card_h)
        
        wave_h = int(h * 0.25)
        wave_w = int(w * 0.9)
        self.wave.setGeometry((w - wave_w)//2, int(h * 0.3), wave_w, wave_h)
        
        btn_w = int(w * 0.35) 
        btn_h = int(btn_w * 0.5)
        spacing = int(w * 0.1)
        center_x = w // 2
        
        self.btn_left.setGeometry(center_x - spacing//2 - btn_w, h - btn_h - 20, btn_w, btn_h)
        self.btn_right.setGeometry(center_x + spacing//2, h - btn_h - 20, btn_w, btn_h)
        super().resizeEvent(event)


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Radio UI")
        self.resize(450, 800)
        
        central = QtWidgets.QWidget()
        central.setStyleSheet(f"background-color: {COLOR_BG_DARK.name()};")
        self.setCentralWidget(central)
        
        layout = QtWidgets.QVBoxLayout(central)
        layout.setContentsMargins(0,0,0,0)
        
        self.phone = PhoneCanvas()
        layout.addWidget(self.phone)
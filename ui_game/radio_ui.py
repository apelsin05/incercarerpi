# import sys
# import math
# from PySide6 import QtCore, QtGui, QtWidgets

# # --- Color Palette ---
# COLOR_BG_DARK = QtGui.QColor("#0f172a")      # Slate 900
# COLOR_BG_PANEL = QtGui.QColor("#1e293b")     # Slate 800
# COLOR_GRID = QtGui.QColor("#334155")         # Slate 700
# COLOR_ACCENT_BLUE = QtGui.QColor("#3b82f6")  # Blue 500
# COLOR_ACCENT_PINK = QtGui.QColor("#ec4899")  # Pink 500
# COLOR_NEON_GREEN = QtGui.QColor("#39FF14")
# COLOR_TEXT_MAIN = QtCore.Qt.GlobalColor.white
# COLOR_TEXT_DIM = QtGui.QColor("#94a3b8")     # Slate 400


# class GridBackground(QtWidgets.QWidget):
#     """Draws a tech-grid background that scales with the window."""
#     def paintEvent(self, event):
#         p = QtGui.QPainter(self)
#         p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing, True)

#         # 1. Fill Dark Background with Rounded Corners
#         r = min(self.width(), self.height()) * 0.05
#         path = QtGui.QPainterPath()
#         path.addRoundedRect(self.rect(), r, r)
#         p.fillPath(path, COLOR_BG_PANEL)
        
#         # 2. Draw Grid
#         p.setClipPath(path)
#         p.setPen(QtGui.QPen(COLOR_GRID, 1))
#         p.setOpacity(0.3)

#         step_x = max(20, int(self.width() * 0.1))
#         step_y = max(20, int(self.height() * 0.1))

#         for x in range(0, self.width(), step_x):
#             p.drawLine(x, 0, x, self.height())
#         for y in range(0, self.height(), step_y):
#             p.drawLine(0, y, self.width(), y)
            
#         p.end()


# class MessageCard(QtWidgets.QWidget):
#     """Top display card showing the current mode."""
#     def __init__(self, parent=None):
#         super().__init__(parent)
#         self._text = "AM Radio"
#         # Shadow effect
#         self.shadow = QtWidgets.QGraphicsDropShadowEffect()
#         self.shadow.setBlurRadius(20)
#         self.shadow.setColor(QtGui.QColor(0, 0, 0, 80))
#         self.shadow.setOffset(0, 4)
#         self.setGraphicsEffect(self.shadow)

#     def setText(self, text):
#         self._text = text
#         self.update()

#     def paintEvent(self, event):
#         p = QtGui.QPainter(self)
#         p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing, True)
        
#         rect = self.rect().adjusted(4, 4, -4, -4)
        
#         # Background
#         brush = QtGui.QBrush(QtGui.QColor("#1e293b"))
#         p.setBrush(brush)
#         p.setPen(QtCore.Qt.PenStyle.NoPen)
#         p.drawRoundedRect(rect, 12, 12)
        
#         # Border
#         p.setBrush(QtCore.Qt.BrushStyle.NoBrush)
#         p.setPen(QtGui.QPen(QtGui.QColor("#334155"), 2))
#         p.drawRoundedRect(rect, 12, 12)

#         # Text
#         p.setPen(COLOR_NEON_GREEN)
#         font = QtGui.QFont("Arial", 10, QtGui.QFont.Weight.Bold)
#         # Dynamic font sizing
#         font_size = max(10, int(self.height() * 0.35))
#         font.setPixelSize(font_size)
#         p.setFont(font)
        
#         p.drawText(rect, QtCore.Qt.AlignmentFlag.AlignCenter, self._text)
#         p.end()


# class RadioWaveWidget(QtWidgets.QWidget):
#     """
#     Visualizes AM vs FM modulation.
#     AM: Varying Amplitude, Constant Frequency.
#     FM: Constant Amplitude, Varying Frequency.
#     """
#     def __init__(self, parent=None):
#         super().__init__(parent)
#         self.offset = 0.0
#         self.mode = "AM"
        
#         # Animation timer
#         self.timer = QtCore.QTimer(self)
#         self.timer.timeout.connect(self.tick)
#         self.timer.start(16) # ~60 FPS

#     def set_mode(self, mode):
#         self.mode = mode

#     def tick(self):
#         self.offset += 0.15
#         self.update()

#     def paintEvent(self, event):
#         p = QtGui.QPainter(self)
#         p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing, True)

#         w = self.width()
#         h = self.height()
#         cy = h / 2

#         # Draw axis line
#         p.setPen(QtGui.QPen(COLOR_GRID, 1, QtCore.Qt.PenStyle.DashLine))
#         p.drawLine(0, int(cy), w, int(cy))

#         path = QtGui.QPainterPath()
#         path.moveTo(0, cy)

#         # Wave Parameters
#         # A_c: Carrier Amplitude
#         # f_c: Carrier Frequency
#         A_c = h * 0.35 
#         f_c = 0.05     

#         for x in range(w):
#             t = x + self.offset * 20 # time factor
            
#             # Modulating signal (the "voice")
#             m_t = math.sin(t * 0.02) 

#             if self.mode == "AM":
#                 # AM: y = (1 + m*sin(wt)) * sin(wt)
#                 # Amplitude changes, frequency stays same
#                 instant_amp = A_c * (1 + 0.5 * m_t)
#                 y = cy + instant_amp * math.sin(t * f_c)
            
#             else: # FM
#                 # FM: y = A * sin(w_c*t + beta*sin(w_m*t))
#                 # Amplitude stays same, frequency (phase) changes
#                 beta = 10.0 
#                 y = cy + A_c * math.sin(t * f_c + beta * m_t)

#             path.lineTo(x, y)

#         # Draw the wave
#         glow = QtGui.QPen(COLOR_ACCENT_BLUE, 3)
#         glow.setCapStyle(QtCore.Qt.PenCapStyle.RoundCap)
#         p.setPen(glow)
#         p.drawPath(path)
#         p.end()


# class HalfCircleControl(QtWidgets.QWidget):
#     """
#     A unified Half-Circle button.
#     - Left Mode: AM/FM Selector (Single vs Double click).
#     - Right Mode: Interactive Tuner with drag-to-slide arrow (-90° to +90°).
#     """
#     singleClicked = QtCore.Signal()
#     doubleClicked = QtCore.Signal()
#     angleChanged = QtCore.Signal(int) # Emits the new angle when changed

#     def __init__(self, direction="left", parent=None):
#         super().__init__(parent)
#         self.direction = direction
#         self.is_pressed = False
        
#         # Left Button State
#         self.selected_side = "AM" 
#         self._click_timer = QtCore.QTimer(self)
#         self._click_timer.setSingleShot(True)
#         self._click_timer.setInterval(250)
#         self._click_timer.timeout.connect(self._emit_single_click)

#         # Right Button State
#         self.current_angle = 0  # Degrees: -90 (Left) to +90 (Right)

#     def mousePressEvent(self, e):
#         self.is_pressed = True
        
#         if self.direction == "right":
#             # Allow instant jump to position on click
#             self._update_angle_from_mouse(e.position().x())
            
#         self.update()
#         super().mousePressEvent(e)

#     def mouseMoveEvent(self, e):
#         # Only relevant for the tuner (Right button)
#         if self.direction == "right" and self.is_pressed:
#             self._update_angle_from_mouse(e.position().x())
#         super().mouseMoveEvent(e)

#     def mouseReleaseEvent(self, e):
#         self.is_pressed = False
#         self.update()
        
#         if self.direction == "left":
#             if self._click_timer.isActive():
#                 self._click_timer.stop()
#                 self.doubleClicked.emit()
#             else:
#                 self._click_timer.start()
        
#         super().mouseReleaseEvent(e)

#     def _emit_single_click(self):
#         self.singleClicked.emit()

#     def _update_angle_from_mouse(self, mouse_x):
#         """Calculates angle based on X position relative to center."""
#         w = self.width()
#         center_x = w / 2
        
#         # Calculate offset (-1.0 to 1.0)
#         # We clamp it slightly inside the edges so the user doesn't have to hit the exact pixel
#         offset = (mouse_x - center_x) / (w / 2)
        
#         # Clamp to -1 to 1
#         offset = max(-1.0, min(1.0, offset))
        
#         # Map to -90 to 90 degrees
#         self.current_angle = int(offset * 90)
#         self.angleChanged.emit(self.current_angle)
#         self.update()

#     def set_selection(self, side):
#         self.selected_side = side
#         self.update()

#     def set_angle(self, angle):
#         """Can be called externally (e.g. by the Camera)"""
#         self.current_angle = max(-90, min(90, int(angle)))
#         self.update()

#     def paintEvent(self, event):
#         p = QtGui.QPainter(self)
#         p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing, True)

#         w, h = self.width(), self.height()
#         cx, cy = w / 2, h
        
#         # 1. Draw Background (Half Circle)
#         path = QtGui.QPainterPath()
#         path.moveTo(0, h)
#         path.arcTo(0, 0, w, h * 2, 180, -180)
#         path.closeSubpath()

#         grad = QtGui.QLinearGradient(w/2, h, w/2, 0)
#         grad.setColorAt(0.0, QtGui.QColor("#1e3a8a")) 
#         grad.setColorAt(1.0, QtGui.QColor("#3b82f6")) 
        
#         if self.is_pressed and self.direction == "left":
#              grad.setColorAt(0.0, QtGui.QColor("#0f172a"))

#         p.setBrush(grad)
#         p.setPen(QtGui.QPen(QtGui.QColor("#64748b"), 2))
#         p.drawPath(path)

#         # 2. Draw Decorations
#         p.setPen(COLOR_TEXT_MAIN)
#         font = QtGui.QFont("Arial", 10, QtGui.QFont.Weight.Bold)
#         font.setPixelSize(max(10, int(h * 0.25)))
#         p.setFont(font)

#         if self.direction == "left":
#             # --- LEFT BUTTON LOGIC (unchanged) ---
#             rect_am = QtCore.QRectF(0, h*0.3, w/2, h*0.5)
#             rect_fm = QtCore.QRectF(w/2, h*0.3, w/2, h*0.5)
            
#             p.setPen(COLOR_ACCENT_PINK if self.selected_side == "AM" else COLOR_TEXT_DIM)
#             p.drawText(rect_am, QtCore.Qt.AlignmentFlag.AlignCenter, "AM")
            
#             p.setPen(COLOR_ACCENT_PINK if self.selected_side == "FM" else COLOR_TEXT_DIM)
#             p.drawText(rect_fm, QtCore.Qt.AlignmentFlag.AlignCenter, "FM")
            
#             bar_w = w * 0.2
#             bar_h = h * 0.08
#             bar_y = h * 0.85
#             bar_x = (w * 0.25) - (bar_w/2) if self.selected_side == "AM" else (w * 0.75) - (bar_w/2)
            
#             p.setPen(QtCore.Qt.PenStyle.NoPen)
#             p.setBrush(COLOR_ACCENT_PINK)
#             p.drawRoundedRect(bar_x, bar_y, bar_w, bar_h, 2, 2)

#         else:
#             # --- RIGHT BUTTON LOGIC (Tuner) ---
            
#             # A. Draw Ticks (Background)
#             p.setPen(QtGui.QPen(QtCore.Qt.GlobalColor.white, 2))
#             for angle_deg in range(10, 171, 10): 
#                 rad = math.radians(180 - angle_deg)
#                 tick_len = h * 0.15
#                 if angle_deg % 30 == 0: tick_len = h * 0.25
                
#                 r_outer = (w/2) - 4
#                 r_inner = r_outer - tick_len
                
#                 x_out = cx + r_outer * math.cos(rad)
#                 y_out = cy - r_outer * math.sin(rad)
#                 x_in = cx + r_inner * math.cos(rad)
#                 y_in = cy - r_inner * math.sin(rad)
                
#                 p.drawLine(QtCore.QPointF(x_in, y_in), QtCore.QPointF(x_out, y_out))

#             # B. Draw The Needle (Arrow)
#             # Map -90..90 to radians. 
#             # -90 (Left) -> 180 deg. 0 (Up) -> 90 deg. +90 (Right) -> 0 deg.
#             # Formula: qt_angle = 90 - user_angle
#             needle_rad = math.radians(90 - self.current_angle)
            
#             needle_len = h * 0.85
#             nx = cx + needle_len * math.cos(needle_rad)
#             ny = cy - needle_len * math.sin(needle_rad) # Y is inverted in screens
            
#             # Draw Line
#             arrow_pen = QtGui.QPen(COLOR_NEON_GREEN, 3)
#             arrow_pen.setCapStyle(QtCore.Qt.PenCapStyle.RoundCap)
#             p.setPen(arrow_pen)
#             p.drawLine(QtCore.QPointF(cx, cy), QtCore.QPointF(nx, ny))
            
#             # Draw Pivot Circle
#             p.setBrush(COLOR_BG_DARK)
#             p.drawEllipse(QtCore.QPointF(cx, cy), 5, 5)

#             # Draw Digital Readout
#             p.setPen(COLOR_NEON_GREEN)
#             readout_rect = QtCore.QRectF(cx - 30, h - 30, 60, 20)
#             font_small = p.font()
#             font_small.setPixelSize(12)
#             p.setFont(font_small)
#             p.drawText(readout_rect, QtCore.Qt.AlignmentFlag.AlignCenter, f"{self.current_angle}°")

#         p.end()


# class PhoneCanvas(QtWidgets.QWidget):
#     """
#     Main container that mimics a mobile screen.
#     Handles layout manually to ensure correct proportions on any screen.
#     """
#     def __init__(self, parent=None):
#         super().__init__(parent)
        
#         # 1. Background
#         self.bg = GridBackground(self)
        
#         # 2. Message Card
#         self.card = MessageCard(self)
        
#         # 3. Waveform
#         self.wave = RadioWaveWidget(self)
        
#         # 4. Controls
#         self.btn_left = HalfCircleControl("left", self)
#         self.btn_right = HalfCircleControl("right", self)
        
#         # Connections
#         self.btn_left.singleClicked.connect(self.action_am)
#         self.btn_left.doubleClicked.connect(self.action_fm)

#     def action_am(self):
#         print("Switching to AM")
#         self.card.setText("AM RADIO")
#         self.btn_left.set_selection("AM")
#         self.wave.set_mode("AM")

#     def action_fm(self):
#         print("Switching to FM")
#         self.card.setText("FM RADIO")
#         self.btn_left.set_selection("FM")
#         self.wave.set_mode("FM")

#     def resizeEvent(self, event):
#         """Responsive Layout Logic"""
#         w, h = self.width(), self.height()
        
#         # Background fills area
#         self.bg.setGeometry(0, 0, w, h)
        
#         # Card: Top 5%, height 15%
#         card_h = int(h * 0.15)
#         card_w = int(w * 0.85)
#         self.card.setGeometry((w - card_w)//2, int(h * 0.05), card_w, card_h)
        
#         # Wave: Center, height 25%
#         wave_h = int(h * 0.25)
#         wave_w = int(w * 0.9)
#         self.wave.setGeometry((w - wave_w)//2, int(h * 0.3), wave_w, wave_h)
        
#         # Buttons: Bottom aligned
#         # Button width based on screen width
#         btn_w = int(w * 0.35) 
#         btn_h = int(btn_w * 0.5) # Maintain 2:1 aspect ratio for half-circle
        
#         # Spacing
#         spacing = int(w * 0.1)
        
#         # Calculate X positions
#         center_x = w // 2
        
#         # Left Button
#         self.btn_left.setGeometry(center_x - spacing//2 - btn_w, h - btn_h - 20, btn_w, btn_h)
        
#         # Right Button
#         self.btn_right.setGeometry(center_x + spacing//2, h - btn_h - 20, btn_w, btn_h)
        
#         super().resizeEvent(event)


# class MainWindow(QtWidgets.QMainWindow):
#     def __init__(self):
#         super().__init__()
#         self.setWindowTitle("Radio UI")
#         self.resize(450, 800) # Default vertical ratio
        
#         # Central Widget acts as the black void holding the "Phone"
#         central = QtWidgets.QWidget()
#         central.setStyleSheet(f"background-color: {COLOR_BG_DARK.name()};")
#         self.setCentralWidget(central)
        
#         layout = QtWidgets.QVBoxLayout(central)
#         layout.setContentsMargins(0,0,0,0)
        
#         # Add the Phone Canvas
#         self.phone = PhoneCanvas()
        
#         # Add stretchers to keep phone centered if window is huge
#         # layout.addStretch()
#         layout.addWidget(self.phone)
#         # layout.addStretch()

# if __name__ == "__main__":
#     app = QtWidgets.QApplication(sys.argv)
#     window = MainWindow()
#     window.show()
#     sys.exit(app.exec())
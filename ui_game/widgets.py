import math
from PySide6 import QtCore, QtGui, QtWidgets
from styles import * # Import all colors

class GridBackground(QtWidgets.QWidget):
    """Draws a tech-grid background that scales with the window."""
    def paintEvent(self, event):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing, True)

        r = min(self.width(), self.height()) * 0.05
        path = QtGui.QPainterPath()
        path.addRoundedRect(self.rect(), r, r)
        p.fillPath(path, COLOR_BG_PANEL)
        
        p.setClipPath(path)
        p.setPen(QtGui.QPen(COLOR_GRID, 1))
        p.setOpacity(0.3)

        step_x = max(20, int(self.width() * 0.1))
        step_y = max(20, int(self.height() * 0.1))

        for x in range(0, self.width(), step_x):
            p.drawLine(x, 0, x, self.height())
        for y in range(0, self.height(), step_y):
            p.drawLine(0, y, self.width(), y)
        p.end()


class MessageCard(QtWidgets.QWidget):
    """Top display card with auto-resizing text."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self._text = "AM Radio"
        
        # Stare pentru culoarea conturului
        self.border_color = COLOR_GRID 
        
        self.shadow = QtWidgets.QGraphicsDropShadowEffect()
        self.shadow.setBlurRadius(20)
        self.shadow.setColor(QtGui.QColor(0, 0, 0, 80))
        self.shadow.setOffset(0, 4)
        self.setGraphicsEffect(self.shadow)

    def setText(self, text):
        self._text = text
        self.update()

    def setSuccess(self, active):
        """Schimbă culoarea conturului în Verde Neon dacă nivelul e gata."""
        if active:
            self.border_color = COLOR_NEON_GREEN
        else:
            self.border_color = COLOR_GRID
        self.update()

    def paintEvent(self, event):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing, True)
        
        rect = self.rect().adjusted(4, 4, -4, -4)
        
        # 1. Draw Background
        p.setBrush(QtGui.QBrush(COLOR_BG_PANEL))
        p.setPen(QtCore.Qt.PenStyle.NoPen)
        p.drawRoundedRect(rect, 12, 12)
        
        # 2. Draw Border (Dinamică acum)
        p.setBrush(QtCore.Qt.BrushStyle.NoBrush)
        p.setPen(QtGui.QPen(self.border_color, 2)) # <--- Folosim variabila self.border_color
        p.drawRoundedRect(rect, 12, 12)

        # 3. Text Fitting Logic
        p.setPen(COLOR_NEON_GREEN)
        font = QtGui.QFont("Arial", 10, QtGui.QFont.Weight.Bold)
        
        max_height_size = int(self.height() * 0.40)
        font.setPixelSize(max(10, max_height_size))
        
        metrics = QtGui.QFontMetrics(font)
        available_width = rect.width() - 20 
        
        pixel_size = font.pixelSize()
        while metrics.horizontalAdvance(self._text) > available_width and pixel_size > 8:
            pixel_size -= 1
            font.setPixelSize(pixel_size)
            metrics = QtGui.QFontMetrics(font)

        p.setFont(font)
        p.drawText(rect, QtCore.Qt.AlignmentFlag.AlignCenter, self._text)
        p.end()

# ... (Restul claselor: RadioWaveWidget, HalfCircleControl rămân NESCHIMBATE ca în versiunea anterioară)
# Asigură-te că le păstrezi în fișier! 
# Pentru simplitate, nu le copiez iar aici, dar ele trebuie să existe în widgets.py
class RadioWaveWidget(QtWidgets.QWidget):
    # ... (CODUL TAU VECHI AICI) ...
    def __init__(self, parent=None):
        super().__init__(parent)
        self.offset = 0.0
        self.mode = "AM"
        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(16)

    def set_mode(self, mode):
        self.mode = mode

    def tick(self):
        self.offset += 0.15
        self.update()

    def paintEvent(self, event):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing, True)

        w, h = self.width(), self.height()
        cy = h / 2

        p.setPen(QtGui.QPen(COLOR_GRID, 1, QtCore.Qt.PenStyle.DashLine))
        p.drawLine(0, int(cy), w, int(cy))

        path = QtGui.QPainterPath()
        path.moveTo(0, cy)

        A_c = h * 0.35 
        f_c = 0.05     

        for x in range(w):
            t = x + self.offset * 20
            m_t = math.sin(t * 0.02) 

            if self.mode == "AM":
                instant_amp = A_c * (1 + 0.5 * m_t)
                y = cy + instant_amp * math.sin(t * f_c)
            else:
                beta = 10.0 
                y = cy + A_c * math.sin(t * f_c + beta * m_t)

            path.lineTo(x, y)

        p.setPen(QtGui.QPen(COLOR_ACCENT_BLUE, 3, QtCore.Qt.PenStyle.SolidLine, QtCore.Qt.PenCapStyle.RoundCap))
        p.drawPath(path)
        p.end()


class HalfCircleControl(QtWidgets.QWidget):
    singleClicked = QtCore.Signal()
    doubleClicked = QtCore.Signal()
    angleChanged = QtCore.Signal(int)

    def __init__(self, direction="left", parent=None):
        super().__init__(parent)
        self.direction = direction
        self.is_pressed = False
        self.selected_side = "AM"
        self.current_angle = 0 
        
        self._click_timer = QtCore.QTimer(self)
        self._click_timer.setSingleShot(True)
        self._click_timer.setInterval(250)
        self._click_timer.timeout.connect(self._emit_single_click)

    def mousePressEvent(self, e):
        self.is_pressed = True
        if self.direction == "right":
            self._update_angle_from_mouse(e.position().x())
        self.update()
        super().mousePressEvent(e)

    def mouseMoveEvent(self, e):
        if self.direction == "right" and self.is_pressed:
            self._update_angle_from_mouse(e.position().x())
        super().mouseMoveEvent(e)

    def mouseReleaseEvent(self, e):
        self.is_pressed = False
        self.update()
        if self.direction == "left":
            if self._click_timer.isActive():
                self._click_timer.stop()
                self.doubleClicked.emit()
            else:
                self._click_timer.start()
        super().mouseReleaseEvent(e)

    def _emit_single_click(self):
        self.singleClicked.emit()

    def _update_angle_from_mouse(self, mouse_x):
        w = self.width()
        center_x = w / 2
        offset = (mouse_x - center_x) / (w / 2)
        offset = max(-1.0, min(1.0, offset))
        self.current_angle = int(offset * 90)
        self.angleChanged.emit(self.current_angle)
        self.update()

    def set_selection(self, side):
        self.selected_side = side
        self.update()

    def set_angle(self, angle):
        """Can be called externally (e.g. by the Camera)"""
        new_angle = max(-90, min(90, int(angle)))
        if self.current_angle != new_angle:
            self.current_angle = new_angle
            self.angleChanged.emit(self.current_angle) 
            self.update()

    def paintEvent(self, event):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing, True)
        w, h = self.width(), self.height()
        cx, cy = w / 2, h

        # Draw Background
        path = QtGui.QPainterPath()
        path.moveTo(0, h)
        path.arcTo(0, 0, w, h * 2, 180, -180)
        path.closeSubpath()

        grad = QtGui.QLinearGradient(w/2, h, w/2, 0)
        grad.setColorAt(0.0, QtGui.QColor("#1e3a8a")) 
        grad.setColorAt(1.0, COLOR_ACCENT_BLUE) 
        if self.is_pressed and self.direction == "left":
             grad.setColorAt(0.0, COLOR_BG_DARK)

        p.setBrush(grad)
        p.setPen(QtGui.QPen(QtGui.QColor("#64748b"), 2))
        p.drawPath(path)

        # Draw Decorations
        base_font = QtGui.QFont("Arial", 10, QtGui.QFont.Weight.Normal)
        base_font.setPixelSize(max(10, int(h * 0.25)))
        p.setFont(base_font)

        if self.direction == "left":
            rect_am = QtCore.QRectF(0, h*0.3, w/2, h*0.5)
            rect_fm = QtCore.QRectF(w/2, h*0.3, w/2, h*0.5)
            
            font_am = QtGui.QFont(base_font)
            if self.selected_side == "AM":
                font_am.setBold(True) 
                p.setPen(COLOR_ACCENT_PINK)
            else:
                p.setPen(COLOR_TEXT_DIM)
            p.setFont(font_am)
            p.drawText(rect_am, QtCore.Qt.AlignmentFlag.AlignCenter, "AM")
            
            font_fm = QtGui.QFont(base_font)
            if self.selected_side == "FM":
                font_fm.setBold(True)
                p.setPen(COLOR_ACCENT_PINK)
            else:
                p.setPen(COLOR_TEXT_DIM)
            p.setFont(font_fm)
            p.drawText(rect_fm, QtCore.Qt.AlignmentFlag.AlignCenter, "FM")
            
            bar_w = w * 0.2
            bar_h = h * 0.08
            bar_y = h * 0.85
            bar_x = (w * 0.25) - (bar_w/2) if self.selected_side == "AM" else (w * 0.75) - (bar_w/2)
            p.setPen(QtCore.Qt.PenStyle.NoPen)
            p.setBrush(COLOR_ACCENT_PINK)
            p.drawRoundedRect(bar_x, bar_y, bar_w, bar_h, 2, 2)

        else:
            # RIGHT BUTTON (TUNER)
            p.setFont(base_font) 
            p.setPen(QtGui.QPen(QtCore.Qt.GlobalColor.white, 2))
            for angle_deg in range(10, 171, 10): 
                rad = math.radians(180 - angle_deg)
                tick_len = h * 0.15 if angle_deg % 30 != 0 else h * 0.25
                r_outer = (w/2) - 4
                r_inner = r_outer - tick_len
                x_out = cx + r_outer * math.cos(rad)
                y_out = cy - r_outer * math.sin(rad)
                x_in = cx + r_inner * math.cos(rad)
                y_in = cy - r_inner * math.sin(rad)
                p.drawLine(QtCore.QPointF(x_in, y_in), QtCore.QPointF(x_out, y_out))

            needle_rad = math.radians(90 - self.current_angle)
            needle_len = h * 0.85
            nx = cx + needle_len * math.cos(needle_rad)
            ny = cy - needle_len * math.sin(needle_rad)
            
            arrow_pen = QtGui.QPen(COLOR_NEON_GREEN, 3)
            arrow_pen.setCapStyle(QtCore.Qt.PenCapStyle.RoundCap)
            p.setPen(arrow_pen)
            p.drawLine(QtCore.QPointF(cx, cy), QtCore.QPointF(nx, ny))
            p.setBrush(COLOR_BG_DARK)
            p.drawEllipse(QtCore.QPointF(cx, cy), 5, 5)

            p.setPen(COLOR_NEON_GREEN)
            readout_rect = QtCore.QRectF(cx - 30, h - 30, 60, 20)
            font_small = p.font()
            font_small.setPixelSize(12)
            p.setFont(font_small)
            p.drawText(readout_rect, QtCore.Qt.AlignmentFlag.AlignCenter, f"{self.current_angle}°")
        p.end()
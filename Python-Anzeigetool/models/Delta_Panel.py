from PyQt5 import QtWidgets, QtCore, QtGui
import ctypes


class DeltaPanel(QtWidgets.QWidget):
    def __init__(self, game_state):
        super().__init__()
        self.game_state = game_state

        # 🔹 Skalierungsfaktor (HIER ändern!)
        self.scale = 0.85

        self.setWindowFlags(
            QtCore.Qt.FramelessWindowHint |
            QtCore.Qt.WindowStaysOnTopHint |
            QtCore.Qt.Tool
        )
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground)
        self.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents)

        # 🔹 Größe berechnen (skaliert)
        screen = QtWidgets.QApplication.primaryScreen().geometry()
        panel_w = int(screen.width() * 0.30 * self.scale)
        panel_h = int(80 * self.scale)
        x = (screen.width() - panel_w) // 2
        self.setGeometry(x, int(150 * self.scale), panel_w, panel_h)

        # 🔹 gespeichertes Delta (langsamer updated)
        self.display_delta = None

        # 🔹 Timer 1: Smooth Rendering (Balken etc.)
        self.render_timer = QtCore.QTimer()
        self.render_timer.timeout.connect(self.update)
        self.render_timer.start(16)

        # 🔹 Timer 2: Delta Update (ruhiger)
        self.data_timer = QtCore.QTimer()
        self.data_timer.timeout.connect(self.update_delta)
        self.data_timer.start(50)

    def update_delta(self):
        delta_raw = self.game_state.delta
        self.display_delta = None if delta_raw is None else delta_raw - 42

    def paintEvent(self, event):
        with self.game_state.lock:
            painter = QtGui.QPainter(self)
            painter.setRenderHint(QtGui.QPainter.Antialiasing)

            w = self.width()
            h = self.height()

            # 🔹 Hintergrund
            painter.setBrush(QtGui.QColor(0, 0, 0, 160))
            painter.setPen(QtCore.Qt.NoPen)
            painter.drawRoundedRect(0, 0, w, h, int(12 * self.scale), int(12 * self.scale))

            delta = self.display_delta

            # 🔹 Farbe
            if delta is None or delta == 0.0:
                color = QtGui.QColor(160, 160, 160)
            elif delta > 0:
                color = QtGui.QColor(220, 60, 60)
            else:
                color = QtGui.QColor(60, 200, 80)

            # 🔹 Text
            delta_text = "---" if delta is None else f"{delta:+.2f}"
            number_font = QtGui.QFont("Arial", int(22 * self.scale))
            number_font.setBold(True)
            painter.setFont(number_font)
            painter.setPen(color)

            fm = QtGui.QFontMetrics(number_font)
            text_w = fm.horizontalAdvance(delta_text)
            painter.drawText((w - text_w) // 2, int(38 * self.scale), delta_text)

            # 🔹 Balken
            bar_area_w = int((w - 40 * self.scale))
            bar_x_start = int(20 * self.scale)
            bar_y = int(52 * self.scale)
            bar_h = int(12 * self.scale)
            bar_radius = int(5 * self.scale)
            center_x = bar_x_start + bar_area_w // 2

            # Hintergrund
            painter.setBrush(QtGui.QColor(50, 50, 50, 180))
            painter.setPen(QtCore.Qt.NoPen)
            painter.drawRoundedRect(bar_x_start, bar_y, bar_area_w, bar_h, bar_radius, bar_radius)

            # 🔹 Füllung
            if delta is not None and delta != 0.0:
                ratio = max(-1.0, min(1.0, delta))
                fill_w = int(abs(ratio) * (bar_area_w // 2))

                painter.setBrush(color)

                if delta > 0:
                    painter.drawRoundedRect(center_x - fill_w, bar_y, fill_w, bar_h, bar_radius, bar_radius)
                else:
                    painter.drawRoundedRect(center_x, bar_y, fill_w, bar_h, bar_radius, bar_radius)

            # 🔹 Mittellinie
            pen = QtGui.QPen(QtGui.QColor(200, 200, 200, 180), int(2 * self.scale))
            painter.setPen(pen)
            painter.drawLine(center_x, bar_y - int(2 * self.scale),
                             center_x, bar_y + bar_h + int(2 * self.scale))
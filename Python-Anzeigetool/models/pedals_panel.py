from PyQt5 import QtWidgets, QtCore, QtGui


class PedalsPanel(QtWidgets.QWidget):
    def __init__(self, game_state):
        super().__init__()
        self.game_state = game_state

        self.setWindowFlags(
            QtCore.Qt.FramelessWindowHint |
            QtCore.Qt.WindowStaysOnTopHint |
            QtCore.Qt.Tool
        )
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground)
        self.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents)

        # Position: Mitte, 1/3 von unten
        screen = QtWidgets.QApplication.primaryScreen().geometry()
        panel_w = 220
        panel_h = 180

        x = (screen.width() - panel_w) // 2
        y = int(screen.height() * (2/3)) - panel_h // 2

        self.setGeometry(x, y, panel_w, panel_h)

        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.update)
        self.timer.start(16)

    def paintEvent(self, event):
        with self.game_state.lock:
            painter = QtGui.QPainter(self)
            painter.setRenderHint(QtGui.QPainter.Antialiasing)

            telemetry = self.game_state.telemetry

            # Hintergrund
            painter.setBrush(QtGui.QColor(0, 0, 0, 160))
            painter.setPen(QtCore.Qt.NoPen)
            painter.drawRoundedRect(0, 0, self.width(), self.height(), 12, 12)

            if telemetry is None:
                return

            # Werte holen (0.0 - 1.0)
            throttle = telemetry.throttle or 0.0
            brake = telemetry.brake or 0.0
            speed = telemetry.speed or 0.0

            # Speed → km/h
            speed_kmh = int(speed * 3.6)

            # Layout
            margin = 15
            bar_w = self.width() - 2 * margin
            bar_h = 18

            # --- GAS ---
            self.draw_bar(
                painter,
                x=margin,
                y=30,
                width=bar_w,
                height=bar_h,
                value=throttle,
                color=QtGui.QColor(60, 200, 80),
                label="GAS"
            )

            # --- BRAKE ---
            self.draw_bar(
                painter,
                x=margin,
                y=85,
                width=bar_w,
                height=bar_h,
                value=brake,
                color=QtGui.QColor(220, 60, 60),
                label="BRAKE"
            )

            # --- SPEED ---
            speed_font = QtGui.QFont("Arial", 20)
            speed_font.setBold(True)
            painter.setFont(speed_font)
            painter.setPen(QtGui.QColor(255, 255, 255))

            speed_text = str(speed_kmh)
            fm = QtGui.QFontMetrics(speed_font)
            text_w = fm.horizontalAdvance(speed_text)

            painter.drawText((self.width() - text_w) // 2, 150, speed_text)

            unit_font = QtGui.QFont("Arial", 10)
            painter.setFont(unit_font)
            painter.setPen(QtGui.QColor(180, 180, 180))

            unit_text = "km/h"
            fm2 = QtGui.QFontMetrics(unit_font)
            unit_w = fm2.horizontalAdvance(unit_text)

            painter.drawText((self.width() - unit_w) // 2, 165, unit_text)

    def draw_bar(self, painter, x, y, width, height, value, color, label):
        # Hintergrund
        painter.setBrush(QtGui.QColor(50, 50, 50, 180))
        painter.setPen(QtCore.Qt.NoPen)
        painter.drawRoundedRect(x, y, width, height, 5, 5)

        # Füllung
        fill_w = int(width * max(0.0, min(1.0, value)))

        painter.setBrush(color)
        painter.drawRoundedRect(x, y, fill_w, height, 5, 5)

        # Prozent-Text
        percent = int(value * 100)

        font = QtGui.QFont("Arial", 11)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(color)

        text = f"{label} {percent}%"
        fm = QtGui.QFontMetrics(font)
        text_w = fm.horizontalAdvance(text)

        painter.drawText(x + (width - text_w) // 2, y - 5)
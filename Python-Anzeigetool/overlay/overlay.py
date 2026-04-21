from PyQt5 import QtWidgets, QtCore, QtGui
import sys
import ctypes


class TelemetryOverlay(QtWidgets.QWidget):
    def __init__(self, game_state):
        super().__init__()
        self.game_state = game_state

        # Fenstereigenschaften
        self.setWindowFlags(
            QtCore.Qt.FramelessWindowHint |
            QtCore.Qt.WindowStaysOnTopHint |
            QtCore.Qt.Tool                  # kein Taskbar-Eintrag
        )
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground)
        self.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents)  # Klicks gehen durch
        self.setGeometry(50, 50, 300, 230)

        # ~60 FPS Update-Timer
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.update)
        self.timer.start(16)

    def paintEvent(self, event):
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.Antialiasing)

        telemetry = self.game_state.telemetry
        scoring   = self.game_state.scoring

        # Hintergrund-Panel
        painter.setBrush(QtGui.QColor(0, 0, 0, 160))
        painter.setPen(QtCore.Qt.NoPen)
        painter.drawRoundedRect(0, 0, self.width(), self.height(), 12, 12)

        if not telemetry:
            painter.setPen(QtGui.QColor(200, 200, 200))
            painter.setFont(QtGui.QFont("Arial", 13))
            painter.drawText(15, 30, "Waiting for data...")
            return

        speed    = int(telemetry.speed)   if telemetry.speed    else 0
        gear     = str(telemetry.gear)    if telemetry.gear is not None else "-"
        rpm      = int(telemetry.rpm)     if telemetry.rpm      else 0
        fuel     = round(telemetry.fuel, 1) if telemetry.fuel   else 0
        throttle = int((telemetry.throttle or 0) * 100)
        brake    = int((telemetry.brake   or 0) * 100)

        entries = [
            (f"Speed",    f"{speed} km/h",  QtGui.QColor(255, 255, 255)),
            (f"Gear",     gear,             QtGui.QColor(255, 255, 255)),
            (f"RPM",      f"{rpm}",         QtGui.QColor(255, 220, 80)),
            (f"Fuel",     f"{fuel} L",      QtGui.QColor(80, 200, 255)),
            (f"Throttle", f"{throttle}%",   QtGui.QColor(80, 255, 100)),
            (f"Brake",    f"{brake}%",      QtGui.QColor(255, 80, 80)),
        ]

        label_font = QtGui.QFont("Arial", 11)
        label_font.setBold(False)
        value_font = QtGui.QFont("Arial", 13)
        value_font.setBold(True)

        y = 18
        for label, value, color in entries:
            y += 28

            # Label (links, grau)
            painter.setFont(label_font)
            painter.setPen(QtGui.QColor(150, 150, 150))
            painter.drawText(15, y, label)

            # Wert (rechts, farbig)
            painter.setFont(value_font)
            painter.setPen(color)
            fm = QtGui.QFontMetrics(value_font)
            text_w = fm.horizontalAdvance(value)
            painter.drawText(self.width() - text_w - 15, y, value)

        # Strecken-Info unten
        if scoring and scoring.track:
            painter.setFont(label_font)
            painter.setPen(QtGui.QColor(120, 120, 180))
            painter.drawText(15, self.height() - 10, f"{scoring.track}  |  {scoring.session or ''}")


def run_overlay(game_state):
    app = QtWidgets.QApplication(sys.argv)

    # Windows: Fenster als "layered window" markieren (nötig für Transparenz)
    window = TelemetryOverlay(game_state)
    window.show()

    # Fenster nach ganz vorne zwingen
    hwnd = int(window.winId())
    HWND_TOPMOST = -1
    ctypes.windll.user32.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0, 0x0003)

    sys.exit(app.exec_())
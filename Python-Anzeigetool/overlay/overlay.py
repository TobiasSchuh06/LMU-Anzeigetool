from PyQt5 import QtWidgets, QtCore, QtGui
import ctypes


class GameInfoPanel(QtWidgets.QWidget):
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

        # Rechts oben
        screen = QtWidgets.QApplication.primaryScreen().geometry()
        panel_w = 300
        panel_h = 200
        x = screen.width() - panel_w - 20
        self.setGeometry(x, 20, panel_w, panel_h)

        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.update)
        self.timer.start(16)

    def paintEvent(self, event):
        with self.game_state.lock:
            painter = QtGui.QPainter(self)
            painter.setRenderHint(QtGui.QPainter.Antialiasing)

            scoring   = self.game_state.scoring
            telemetry = self.game_state.telemetry

            if telemetry is None:
                return

            # harte Absicherung
            if not hasattr(telemetry, "throttle"):
                return

            # Hintergrund
            painter.setBrush(QtGui.QColor(0, 0, 0, 160))
            painter.setPen(QtCore.Qt.NoPen)
            painter.drawRoundedRect(0, 0, self.width(), self.height(), 12, 12)

            if not scoring and not telemetry:
                painter.setPen(QtGui.QColor(200, 200, 200))
                painter.setFont(QtGui.QFont("Arial", 13))
                painter.drawText(15, 30, "Waiting for data...")
                return

            # Werte auslesen
            position   = str(scoring.player_vehicle.position) if scoring and scoring.player_vehicle and scoring.player_vehicle.position is not None else "-"
            current_lap = scoring.player_vehicle.lap if scoring and scoring.player_vehicle else None
            laps_current = str(current_lap) if current_lap is not None else "-"

            laps = f"{laps_current}"

            lap_time  = self._fmt_time(self.game_state.current_lap_time)
            best_lap  = self._fmt_time(self.game_state.best_lap_time)
            last_lap  = self._fmt_time(self.game_state.last_lap_time)

            entries = [
                ("Position",      position,  QtGui.QColor(255, 220, 80)),
                ("Runde",         laps,      QtGui.QColor(255, 255, 255)),
                ("Rundenzeit",    lap_time,  QtGui.QColor(255, 255, 255)),
                ("Schnellste",    best_lap,  QtGui.QColor(180, 100, 255)),
                ("Letzte Runde",  last_lap,  QtGui.QColor(150, 200, 255)),
            ]

            label_font = QtGui.QFont("Arial", 11)
            label_font.setBold(False)
            value_font = QtGui.QFont("Arial", 13)
            value_font.setBold(True)

            y = 18
            for label, value, color in entries:
                y += 32

                painter.setFont(label_font)
                painter.setPen(QtGui.QColor(150, 150, 150))
                painter.drawText(15, y, label)

                painter.setFont(value_font)
                painter.setPen(color)
                fm = QtGui.QFontMetrics(value_font)
                text_w = fm.horizontalAdvance(value)
                painter.drawText(self.width() - text_w - 15, y, value)

    @staticmethod
    def _fmt_time(seconds):
        if seconds is None or seconds <= 0:
            return "--:--.---"
        minutes = int(seconds // 60)
        secs    = int(seconds % 60)
        millis  = int((seconds % 1) * 1000)
        return f"{minutes}:{secs:02d}.{millis:03d}"


def run_overlay(game_state):
    app = QtWidgets.QApplication.__new__(QtWidgets.QApplication)
    import sys
    app = QtWidgets.QApplication(sys.argv)

    window = GameInfoPanel(game_state)
    window.show()

    hwnd = int(window.winId())
    HWND_TOPMOST = -1
    ctypes.windll.user32.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0, 0x0003)

    import sys
    sys.exit(app.exec_())
import threading

from models.telemetry import TelemetryData
from models.scoring import ScoringData
import math


class GameState:
    def __init__(self):
        self.lock = threading.Lock()
        self.telemetry = None
        self.scoring = None

        # Rundenzeit-Tracking
        self.current_lap_time = None
        self.best_lap_time = None
        self.last_lap_time = None

        # Delta (aktuell vs. beste Runde) in Sekunden
        self.delta = None

        # --- Interne Tracking-Felder ---
        self._last_lap_number = None
        self._elapsed_at_lap_start = None   # mElapsedTime beim Start der aktuellen Runde

        # Aktuelle Runde: Liste von (time_in_lap, x, z)
        self._current_lap_trace = []

        # Beste Runde: Liste von (time_in_lap, x, z)
        self._best_lap_trace = []

    def update(self, json_data):
        with self.lock:
            msg_type = json_data.get("Type") or json_data.get("type")

            if msg_type == "TelemInfoV01":
                self.telemetry = TelemetryData(json_data)
                self._update_lap_tracking(json_data)

            elif msg_type == "ScoringInfoV01":
                self.scoring = ScoringData(json_data)
                self._update_scoring_times()

    def _update_lap_tracking(self, data):
        elapsed = data.get("mElapsedTime", 0)
        lap_num = data.get("mLapNumber", 0)
        pos     = data.get("mPos", {})
        px, pz  = pos.get("x", 0), pos.get("z", 0)

        # Erste Initialisierung
        if self._last_lap_number is None:
            self._last_lap_number = lap_num
            self._elapsed_at_lap_start = elapsed
            return

        # Neue Runde erkannt
        if lap_num != self._last_lap_number:
            finished_lap_time = elapsed - self._elapsed_at_lap_start

            if finished_lap_time > 10:  # Plausibilitäts-Check
                self.last_lap_time = finished_lap_time
                if self.best_lap_time is None or finished_lap_time < self.best_lap_time:
                    self.best_lap_time = finished_lap_time
                    self._best_lap_trace = list(self._current_lap_trace)

            # Neue Runde starten
            self._current_lap_trace = []
            self._elapsed_at_lap_start = elapsed
            self._last_lap_number = lap_num

        # Aktuelle Rundenzeit
        self.current_lap_time = elapsed - self._elapsed_at_lap_start

        # Spur aufzeichnen – nur alle ~5 Meter einen Punkt speichern
        if not self._current_lap_trace or \
                self._dist(self._current_lap_trace[-1][1], self._current_lap_trace[-1][2], px, pz) >= 5:
            self._current_lap_trace.append((self.current_lap_time, px, pz))

        # Delta berechnen
        self.delta = self._calc_delta(self.current_lap_time, px, pz)

    def _calc_delta(self, current_time, px, pz):
        """Nächsten Punkt auf der besten Runde finden und Delta berechnen."""
        if not self._best_lap_trace or current_time is None:
            return None

        best_idx  = 0
        best_dist = float("inf")
        for i, (t, x, z) in enumerate(self._best_lap_trace):
            d = self._dist(x, z, px, pz)
            if d < best_dist:
                best_dist = d
                best_idx  = i

        # Zu weit weg vom gespeicherten Trace = kein sinnvolles Delta
        if best_dist > 50:
            return None

        best_time_at_pos = self._best_lap_trace[best_idx][0]
        return round(current_time - best_time_at_pos, 2)

    @staticmethod
    def _dist(x1, z1, x2, z2):
        return math.sqrt((x1 - x2) ** 2 + (z1 - z2) ** 2)

    def _update_scoring_times(self):
        if not self.scoring or not self.scoring.player_vehicle:
            return
        v = self.scoring.player_vehicle
        if v.last_lap_time and v.last_lap_time > 0:
            self.last_lap_time = v.last_lap_time
            if self.best_lap_time is None or v.last_lap_time < self.best_lap_time:
                self.best_lap_time = v.last_lap_time
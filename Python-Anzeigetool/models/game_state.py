from models.telemetry import TelemetryData
from models.scoring import ScoringData

class GameState:
    def __init__(self):
        self.telemetry = None
        self.scoring = None

    def update(self, json_data):
        if json_data["type"] == "TelemInfoV01":
            self.telemetry = TelemetryData(json_data)

        elif json_data["type"] == "ScoringInfoV01":
            self.scoring = ScoringData(json_data)
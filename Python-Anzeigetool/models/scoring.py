from models.vehicle_data import VehicleData

class ScoringData:
    def __init__(self, data: dict):
        self.track = data.get("mTrackName")
        self.session = data.get("mSession")
        self.current_time = data.get("mCurrentET")

        self.player_name = data.get("mPlayerName")

        vehicles = data.get("mVehicles", [])
        self.player_vehicle = self._find_player(vehicles)

    def _find_player(self, vehicles):
        for v in vehicles:
            if v.get("mIsPlayer"):
                return VehicleData(v)
        return None
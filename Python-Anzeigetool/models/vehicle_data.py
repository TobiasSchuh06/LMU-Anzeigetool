class VehicleData:
    def __init__(self, data: dict):
        self.driver_name = data.get("mDriverName")
        self.vehicle_name = data.get("mVehicleName")
        self.position = data.get("mPlace")

        self.lap = data.get("mTotalLaps")
        self.last_lap_time = data.get("mLastLapTime")

        self.in_pits = data.get("mInPits")
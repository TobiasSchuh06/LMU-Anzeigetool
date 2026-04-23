class TelemetryData:
    def __init__(self, data: dict):
        self.lap_number = data.get("mLapNumber")
        self.speed = self._calc_speed(data.get("mLocalVel", {}))
        self.gear = data.get("mGear")
        self.rpm = data.get("mEngineRPM")
        self.fuel = data.get("mFuel")

        self.throttle = getattr(data, "throttle", 0.0) or 0.0
        self.brake = getattr(data, "brake", 0.0) or 0.0
        self.speed = self._calc_speed(data.get("mLocalVel", {}))

        self.sector = data.get("mCurrentSector")

    def _calc_speed(self, vel):
        if not vel:
            return 0
        return (vel.get("x", 0)**2 + vel.get("z", 0)**2) ** 0.5 * 3.6
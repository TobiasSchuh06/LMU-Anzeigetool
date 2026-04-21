const dgram = require("dgram");

const PORT = 5000;
const HOST = "127.0.0.1";

const client = dgram.createSocket("udp4");

function generateTelemetry() {
    return {
        type: "TelemInfoV01",
        mID: 1,
        mLapNumber: Math.floor(Math.random() * 20),
        mElapsedTime: Date.now() / 1000,
        mVehicleName: "Porsche 963",
        mTrackName: "Le Mans",

        mPos: {
            x: Math.random() * 1000,
            y: 0,
            z: Math.random() * 1000
        },

        mLocalVel: {
            x: Math.random() * 80,
            y: 0,
            z: Math.random() * 80
        },

        mGear: Math.floor(Math.random() * 8),
        mEngineRPM: 3000 + Math.random() * 6000,
        mFuel: 50 - Math.random() * 10,

        mUnfilteredThrottle: Math.random(),
        mUnfilteredBrake: Math.random(),

        mSpeedLimiter: false,
        mCurrentSector: Math.floor(Math.random() * 3),

        mWheel: [
            { temperature: [80, 85, 90], wear: Math.random() },
            { temperature: [80, 85, 90], wear: Math.random() },
            { temperature: [80, 85, 90], wear: Math.random() },
            { temperature: [80, 85, 90], wear: Math.random() }
        ]
    };
}

function generateScoring() {
    return {
        type: "ScoringInfoV01",
        mTrackName: "Le Mans",
        mSession: "Race",
        mCurrentET: Date.now() / 1000,
        mNumVehicles: 20,

        mPlayerName: "Player1",

        mVehicles: [
            {
                mID: 1,
                mDriverName: "Player1",
                mVehicleName: "Porsche 963",
                mPlace: Math.floor(Math.random() * 10) + 1,

                mTotalLaps: Math.floor(Math.random() * 20),
                mLastLapTime: 210 + Math.random() * 5,

                mInPits: false
            }
        ]
    };
}

setInterval(() => {
    const telemetry = Buffer.from(JSON.stringify(generateTelemetry()));
    client.send(telemetry, PORT, HOST);

    const scoring = Buffer.from(JSON.stringify(generateScoring()));
    client.send(scoring, PORT, HOST);

}, 1000);

console.log(`📡 UDP Telemetrie Simulator läuft auf ${HOST}:${PORT}`);
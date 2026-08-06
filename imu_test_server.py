from fastapi import FastAPI, WebSocket
import time

app = FastAPI()

# Keeps the most recent IMU reading in memory
latest_imu_reading = {"yaw": 0, "pitch": 0, "roll": 0, "t": 0, "received_at": 0}

@app.websocket("/ws/imu")
async def imu_ws(websocket: WebSocket):
    global latest_imu_reading
    await websocket.accept()
    print("ESP32 connected!")
    try:
        while True:
            data = await websocket.receive_json()   # changed from receive_text
            data["received_at"] = time.time()
            latest_imu_reading = data
            print(latest_imu_reading)
    except Exception as e:
        print("Disconnected:", e)

# NEW: a regular HTTP endpoint so you can check the latest reading anytime
@app.get("/imu/latest")
def get_latest_imu():
    return latest_imu_reading
"""
IMU Receiver (Production Code)
Features: 
1. Time-Bound Start (3 seconds countdown taake bazu set ho jaye)
2. Unlimited Exercise Duration (Stops manually with Ctrl+C)
"""
import requests
import time
from exercise_config import EXERCISE_CONFIG

# Partner ke laptop ka IP (FastAPI Server)
FASTAPI_URL = "http://10.220.202.182:8000/imu/latest"

def fetch_latest_reading():
    """FastAPI server se current IMU data fetch karta hai."""
    try:
        response = requests.get(FASTAPI_URL, timeout=2)
        if response.status_code == 200:
            return response.json()
    except requests.exceptions.RequestException:
        pass
    return None

def wait_for_position_lock(countdown_seconds=3):
    """
    Simple 3-second countdown dega taake user aaram se haath set kar le.
    """
    print("\n" + "="*50)
    print("🧘‍♂️ Sensor pehan lein aur bazu ko STARTING POSITION mein set kar lein.")
    print("="*50)
    
    for i in range(countdown_seconds, 0, -1):
        # 👇 Yahan flush=True aur extra spaces add kiye hain 👇
        print(f"⏳ Recording shuru hone mein {i} seconds baqi hain...    ", end='\r', flush=True)
        time.sleep(1)
    
    print("\n✅ Position set! Get ready...                  ")
    time.sleep(0.5)
    return True

def get_live_imu_sequence(exercise_name):
    """
    [USER MODE] Aam user ka live data record karta hai. (Unlimited Time)
    """
    if exercise_name not in EXERCISE_CONFIG:
        raise ValueError(f"Error: '{exercise_name}' config file mein nahi mili.")

    config = EXERCISE_CONFIG[exercise_name]
    tracking_axes = config.get("tracking_axes", ["pitch"])

    print(f"\n🏃‍♂️ [LIVE MODE] '{exercise_name.upper()}' Initialization...")
    
    if not fetch_latest_reading():
        print("⚠️ ERROR: FastAPI server se data nahi aa raha. Connection check karein.")
        return None

    # Step 1: 3-second countdown
    wait_for_position_lock(countdown_seconds=3)

    # Step 2: Start unlimited recording
    print("\n🟢 START EXERCISE NOW! (Unlimited Time - Jitne marzi reps lagayen)")
    print("🛑 PRESS 'Ctrl + C' when you want to finish your set.\n")
    
    live_sequence = {axis: [] for axis in tracking_axes}
    last_timestamp = -1
    
    try:
        while True:
            sensor_values = fetch_latest_reading()
            
            if sensor_values and sensor_values.get("t") != last_timestamp:
                last_timestamp = sensor_values.get("t")
                
                # Sirf required axes ka data record karein
                for axis in tracking_axes:
                    if axis in sensor_values:
                        live_sequence[axis].append(sensor_values[axis])
                        
            time.sleep(0.02)
            
    except KeyboardInterrupt:
        print("\n⏹️ Set Complete! Recording stopped by user.")

    total_frames = len(next(iter(live_sequence.values()))) if live_sequence else 0
    if total_frames == 0:
        print("⚠️ WARNING: IMU Sensor se koi data receive nahi hua.")
    else:
        print(f"📊 Session Summary: {total_frames} frames per axis recorded.")
    
    return live_sequence

# --- Testing Block ---
if __name__ == "__main__":
    test_exercise = "wrist_circle"
    user_data = get_live_imu_sequence(test_exercise)
    
    if user_data:
        print("\n[Data Sent to DTW Pipeline Successfully!]")
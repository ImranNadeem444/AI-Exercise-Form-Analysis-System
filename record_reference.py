"""
Helper Script: Sirf Perfect Rep (Reference) record karne ke liye.
Isay main system mein integrate nahi karna.
"""
import requests
import json
import time
import os
from exercise_config import EXERCISE_CONFIG

FASTAPI_URL = "http://10.220.202.182:8000/imu/latest"

def fetch_latest_reading():
    try:
        response = requests.get(FASTAPI_URL, timeout=2)
        if response.status_code == 200:
            return response.json()
    except requests.exceptions.RequestException:
        pass
    return None

def record_single_rep(exercise_name):
    if exercise_name not in EXERCISE_CONFIG:
        print(f"Error: '{exercise_name}' config mein nahi hai.")
        return

    config = EXERCISE_CONFIG[exercise_name]
    tracking_axes = config.get("tracking_axes", ["pitch"]) 
    save_path = config.get("reference_data", f"reference_data/{exercise_name}_ref.json")

    os.makedirs(os.path.dirname(save_path), exist_ok=True)

    print(f"\n[REFERENCE RECORDING] '{exercise_name}' ke liye reference ban raha hai.")
    print(f"Tracking Axes: {tracking_axes}")
    
    if not fetch_latest_reading():
        print("⚠️ ERROR: FastAPI server se data nahi aa raha. Server aur ESP32 check karein.")
        return

    # Pehle yahan time.sleep(3) tha, usay hata kar yeh line add karein:
    print("\n" + "="*50)
    print("🧘‍♂️ Sensor pehan lein aur bazu ko STARTING POSITION mein set karein.")
    input("👉 Jab bilkul ready hon, toh recording shuru karne ke liye 'ENTER' dabayen...")
    print("="*50)
    
    # Iske baad aapka wahi Try/While wala loop aayega...
    
    print("\n🟢 RECORDING STARTED: Perform EXACTLY ONE perfect rep!")
    print("🛑 PRESS 'Ctrl + C' when the rep is complete.\n")
    
    recorded_data = {axis: [] for axis in tracking_axes}
    last_timestamp = -1
    
    try:
        while True:
            sensor_values = fetch_latest_reading()
            if sensor_values and sensor_values.get("t") != last_timestamp:
                last_timestamp = sensor_values.get("t")
                
                # 👇 YEH LINE ADD KAREIN LIVE VALUES DEKHNE KE LIYE 👇
                print(f"Recording Live... Yaw: {sensor_values.get('yaw')}, Pitch: {sensor_values.get('pitch')}, Roll: {sensor_values.get('roll')}", end='\r')
                
                for axis in tracking_axes:
                    if axis in sensor_values:
                        recorded_data[axis].append(sensor_values[axis])
            
            time.sleep(0.02) # Hardware polling rate

    except KeyboardInterrupt:
        print("\n⏹️ Recording stopped.")
    
    if any(len(values) > 0 for values in recorded_data.values()):
        with open(save_path, 'w') as f:
            json.dump(recorded_data, f, indent=4)
        print(f"✅ Reference Successfully Saved at: {save_path}")
        print("Ab aap is path ko exercise_config.py mein use kar sakte hain.")
    else:
        print("⚠️ Koi data receive nahi hua.")

if __name__ == "__main__":
    ex_name = input("Enter exercise name to record (e.g., wrist_circle): ").strip()
    record_single_rep(ex_name)
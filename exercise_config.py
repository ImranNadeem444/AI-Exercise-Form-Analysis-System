EXERCISE_CONFIG = {
    # 1. BICEP CURL
    "bicep_curl": {
        "type": "dynamic",
        "driver_angle": {
            "name": "elbow_bend",
            "joints": ["shoulder", "elbow", "wrist"]
        },
        "form_checks": [
            {
                "check_name": "body_jerking",
                "joints": ["shoulder", "hip", "ankle"],
                "rule": "must_be_greater_than",
                "threshold": "db_user_baseline_standing_posture", # Dynamic
                "error_message": "Don't lean back! Keep your body still."
            },
            {
                "check_name": "elbow_flaring",
                "joints": ["hip", "shoulder", "elbow"],
                "rule": "must_be_less_than",
                "threshold": "db_user_baseline_elbow_flare", # Dynamic
                "error_message": "Keep your elbows tucked into your sides!"
            }
        ],
        "reference_video": "Ecercises/biceps.mp4"
    },

    # 2. SQUAT
    "squat": {
        "type": "dynamic",
        "driver_angle": {
            "name": "knee_bend",
            "joints": ["hip", "knee", "ankle"]
        },
        "form_checks": [
            {
                "check_name": "spine_alignment",
                "joints": ["ear", "shoulder", "hip"],
                "rule": "must_be_greater_than",
                "threshold": "db_user_baseline_spine", # Dynamic
                "error_message": "Keep your back straight! (Chest up)"
            },
            {
                "check_name": "squat_depth",
                "joints": ["hip", "knee", "ankle"],
                "rule": "must_be_less_than",
                "threshold": "db_user_min_knee_bend", # Dynamic
                "error_message": "Go deeper! Half-rep detected."
            }
        ],
        "reference_video": "Ecercises/Squat.mp4"
    },

    # 3. BENCH PRESS
    "bench_press": {
        "type": "dynamic",
        "driver_angle": {
            "name": "elbow_bend",
            "joints": ["shoulder", "elbow", "wrist"]
        },
        "form_checks": [
            {
                "check_name": "wrist_alignment",
                "joints": ["elbow", "wrist", "index"],
                "rule": "must_be_greater_than",
                "threshold": 160, # Universal rule: Wrist straight honi chahiye
                "error_message": "Keep your wrists straight! Don't bend them back."
            },
            {
                "check_name": "bar_path_over_chest",
                "joints": ["hip", "shoulder", "elbow"],
                "rule": "must_be_less_than",
                "threshold": 75, # 90 degree ka matlab bar mun(face) par hai
                "error_message": "Lower the bar to your chest, not your face!"
            }
        ],
        "reference_video": "Ecercises/DumbBell Bench.mp4"
    },

    # 4. PUSHUP
    "pushup": {
        "type": "dynamic",
        "driver_angle": {
            "name": "elbow_bend",
            "joints": ["shoulder", "elbow", "wrist"]
        },
        "form_checks": [
            {
                "check_name": "body_line",
                "joints": ["shoulder", "hip", "ankle"],
                "rule": "must_be_greater_than",
                "threshold": 160, # Universal rule: Body line 180 k qareeb ho
                "error_message": "Don't drop your hips! Keep your core tight."
            }
        ],
        "reference_video": "Ecercises/pushup.mp4"
    },

    # 5. LUNGES
    "lunges": {
        "type": "dynamic",
        "driver_angle": {
            "name": "front_knee_bend",
            "joints": ["hip", "knee", "ankle"]
        },
        "form_checks": [
            {
                "check_name": "torso_upright",
                "joints": ["shoulder", "hip", "knee"],
                "rule": "must_be_greater_than",
                "threshold": "db_user_baseline_lunge_torso", # Dynamic: Har koi bilkul straight nahi reh sakta
                "error_message": "Keep your chest up, don't lean forward!"
            }
        ],
        "reference_video": "Ecercises/Lunge.mp4"
    },

    # 6. PLANK (Static Hold)
    "plank": {
        "type": "static",
        "driver_angle": None, # DTW bypass hoga
        "form_checks": [
            {
                "check_name": "body_line",
                "joints": ["shoulder", "hip", "ankle"],
                "rule": "must_be_greater_than",
                "threshold": 160, # Universal rule
                "error_message": "Don't drop your hips, maintain a straight line!"
            }
        ],
        "reference_video": "Ecercises/Plank.mp4"
    },
    # ==========================================
    # IMU SENSOR BASED EXERCISES (ROTATION)
    # ==========================================
    "wrist_circle": {
        "type": "dynamic",
        "source": "imu_sensor",
        # Wrist circle mein kalai oopar/neeche (pitch) aur side-to-side (roll) dono taraf ghoomti hai
        "tracking_axes": ["pitch", "roll"], 
        # Video (.mp4) ki bajaye ab reference data sensor ki JSON/CSV file se aayega
        "reference_data": "reference_data/imu_wrist_circle.json", 
        "min_rom_degree": 45.0  # Kam se kam itne degree rotation lazmi hai ek rep ke liye
    },
    
    "neck_rotation_lr": { # Neck Left-Right Rotation
        "type": "dynamic",
        "source": "imu_sensor",
        # Neck left/right ghoomna Yaw (Z-axis) kehlata hai
        "tracking_axes": ["yaw"],
        "reference_data": "reference_data/imu_neck_lr.json",
        "min_rom_degree": 60.0 
    },
    
    "neck_nodding": { # Neck Up-Down (Yes motion)
        "type": "dynamic",
        "source": "imu_sensor",
        # Oopar/neeche dekhna Pitch (Y-axis) kehlata hai
        "tracking_axes": ["pitch"],
        "reference_data": "reference_data/imu_neck_updown.json",
        "min_rom_degree": 40.0 
    }
}
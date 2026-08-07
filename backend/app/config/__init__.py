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
        "reference_video": "reference_videos/bicep_ref.mp4"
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
        "reference_video": "reference_videos/squat_ref.mp4"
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
        "reference_video": "reference_videos/bench_press_ref.mp4"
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
        "reference_video": "reference_videos/pushup_ref.mp4"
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
        "reference_video": "reference_videos/lunges_ref.mp4"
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
        "reference_video": None
    }
}
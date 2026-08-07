# ==========================================================
# Exercise Configuration
# live_feedback.py reads this dynamically
# Frontend exercise IDs must match these keys
# ==========================================================


EXERCISE_CONFIG = {


    # ======================================================
    # 1. BICEP CURL
    # ======================================================
    "bicep": {

        "type": "dynamic",

        "driver_angle": {
            "name": "elbow_bend",
            "joints": [
                "shoulder",
                "elbow",
                "wrist"
            ]
        },

        "rep_rules": {
            "start_angle": 140,
            "min_rom": 100,
            "max_start_angle": 130,
            "min_end_angle": 90
        },

        "form_checks": [

            {
                "check_name": "body_jerking",

                "joints": [
                    "shoulder",
                    "hip",
                    "ankle"
                ],

                "rule": "angle_min",

                # Temporary fixed value
                # Later replace with database calibration
                "threshold": 160,

                "error_message":
                    "Don't lean back! Keep your body still."
            },


            {
                "check_name": "elbow_flaring",

                "joints": [
                    "hip",
                    "shoulder",
                    "elbow"
                ],

                "rule": "distance_max",

                # Temporary fixed value
                "threshold": 0.45,

                "error_message":
                    "Keep your elbows tucked into your sides!"
            }

        ],

        "reference_video":
            "reference_videos/bicep_ref.mp4"

    },



    # ======================================================
    # 2. SQUATS
    # ======================================================
    "squats": {

        "type": "dynamic",

        "driver_angle": {

            "name": "knee_bend",

            "joints": [
                "hip",
                "knee",
                "ankle"
            ]

        },


        "rep_rules": {
            "start_angle": 160,
            "min_rom": 60,
            "max_start_angle": 170,
            "min_end_angle": 100
        },


        "form_checks": [

            {
                "check_name":
                    "spine_alignment",

                "joints": [
                    "ear",
                    "shoulder",
                    "hip"
                ],

                "rule":
                    "angle_min",

                "threshold":
                    145,

                "error_message":
                    "Keep your back straight! Chest up."
            },


            {
                "check_name":
                    "squat_depth",

                "joints": [
                    "hip",
                    "knee",
                    "ankle"
                ],

                "rule":
                    "angle_max",

                "threshold":
                    100,

                "error_message":
                    "Go deeper! Half-rep detected."
            }

        ],

        "reference_video":
            "reference_videos/squat_ref.mp4"

    },



    # ======================================================
    # 3. PUSHUPS
    # ======================================================
    "pushups": {

        "type": "dynamic",

        "driver_angle": {

            "name":
                "elbow_bend",

            "joints": [
                "shoulder",
                "elbow",
                "wrist"
            ]

        },


        "rep_rules": {
            "start_angle": 150,
            "min_rom": 40,
            "max_start_angle": 150,
            "min_end_angle": 110
        },


        "form_checks": [

            {
                "check_name":
                    "body_line",

                "joints": [
                    "shoulder",
                    "hip",
                    "ankle"
                ],

                "rule":
                    "angle_min",

                "threshold":
                    160,

                "error_message":
                    "Don't drop your hips! Keep your core tight."
            }

        ],


        "reference_video":
            "reference_videos/pushup_ref.mp4"

    },



    # ======================================================
    # 4. LUNGES
    # ======================================================
    "lunges": {

        "type":
            "dynamic",

        "score_threshold": 65,
        "driver_angle": {

            "name":
                "front_knee_bend",

            "joints": [
                "hip",
                "knee",
                "ankle"
            ]

        },


        "rep_rules": {
            "start_angle": 160,
            "min_rom": 60,
            "max_start_angle": 170,
            "min_end_angle": 90
        },


        "form_checks": [

            {
                "check_name":
                    "torso_upright",

                "joints": [
                    "shoulder",
                    "hip",
                    "knee"
                ],

                "rule":
                    "angle_min",

                "threshold":
                    150,

                "error_message":
                    "Keep your chest up, don't lean forward."
            }

        ],


        "reference_video":
            "reference_videos/lunges_ref.mp4"

    },



    # ======================================================
    # 5. PLANK
    # ======================================================
    "plank": {

        "type":
            "static",

        "driver_angle":
            None,


        "rep_rules": {
            "hold_based": True
        },


        "form_checks": [

            {
                "check_name":
                    "body_line",

                "joints": [
                    "shoulder",
                    "hip",
                    "ankle"
                ],

                "rule":
                    "angle_min",

                "threshold":
                    160,

                "error_message":
                    "Don't drop your hips, maintain a straight line."
            }

        ],


        "reference_video":
            None

    },



    # ======================================================
    # 6. DUMBBELL BENCH PRESS
    # ======================================================
    "dumbbell-bench": {

        "type":
            "dynamic",


        "driver_angle": {

            "name":
                "elbow_bend",

            "joints": [
                "shoulder",
                "elbow",
                "wrist"
            ]

        },


        "rep_rules": {
            "start_angle": 160,
            "min_rom": 50,
            "max_start_angle": 170,
            "min_end_angle": 90
        },


        "form_checks": [

            {
                "check_name":
                    "wrist_alignment",

                "joints": [
                    "elbow",
                    "wrist",
                    "index"
                ],


                "rule":
                    "angle_min",

                "threshold":
                    160,


                "error_message":
                    "Keep your wrists straight! Don't bend them back."
            },


            {
                "check_name":
                    "bar_path_over_chest",

                "joints": [
                    "hip",
                    "shoulder",
                    "elbow"
                ],


                "rule":
                    "angle_max",

                "threshold":
                    75,


                "error_message":
                    "Lower the dumbbells to your chest, not your face."
            }

        ],


        "reference_video":
            "reference_videos/bench_press_ref.mp4"

    }

}
<<<<<<< HEAD
# AI-Exercise-Form-Analysis-System
=======
# AI Exercise Form Analysis System

An AI-powered computer vision fitness assistant that analyzes exercise movements, evaluates workout form, compares user performance with reference exercise patterns, and provides intelligent feedback to help users perform exercises correctly and safely.

The system uses pose estimation, biomechanical analysis, and exercise-specific rules to detect incorrect movements, calculate joint angles, evaluate exercise quality, and guide users toward better form.

---

# Overview

The AI Exercise Form Analysis System is a full-stack AI fitness platform designed to provide automated exercise coaching using computer vision.

The system analyzes human body movements from uploaded workout videos and live exercise sessions by extracting body landmarks, calculating joint angles, analyzing movement patterns, and comparing performance against predefined reference movements.

Users receive:

- Exercise form evaluation
- Incorrect posture detection
- Real-time feedback
- Exercise guidance
- Performance insights
- Progress tracking

The goal of this project is to provide an AI-based personal fitness assistant capable of helping users improve workout technique and reduce the risk of incorrect exercise execution.

---

# Key Features

## AI-Based Exercise Form Analysis

The system uses computer vision techniques to understand human movement and evaluate exercise performance.

Capabilities include:

- Human pose detection
- Body landmark extraction
- Joint angle calculation
- Movement pattern analysis
- Exercise repetition analysis
- Form correctness evaluation

---

# Reference Video-Based Comparison

Each exercise can have a reference movement pattern that represents the correct exercise form.

The system analyzes user movement and compares it with reference exercise data to evaluate:

- Body position
- Movement sequence
- Joint angle changes
- Exercise execution quality

This allows the system to provide personalized feedback based on how closely the user's movement matches the expected form.

---

# Live Exercise Feedback

The system supports live exercise analysis to provide users with guidance while performing workouts.

During exercise execution, the system can analyze:

- Current body posture
- Joint positions
- Movement accuracy
- Form mistakes

and provide feedback to help users correct their technique immediately.

---

# Supported Exercises

The system is designed with a configurable exercise architecture where each exercise can have its own analysis rules.

Currently supported exercises include:

- Push-ups
- Squats
- Bicep Curls
-lunges
-plank
-dumbbell-bench
Each exercise contains:

- Required body joints
- Exercise-specific angle calculations
- Movement validation rules
- Form evaluation logic
- Feedback criteria

Additional exercises can be added by defining new exercise configurations.

---

# Exercise Analysis Workflow

The complete workflow:


User Input
|
|
Exercise Video / Live Movement
|
|
Pose Detection (MediaPipe)
|
|
Body Landmark Extraction
|
|
Joint Angle Calculation
|
|
Exercise Rule Evaluation
|
|
Reference Comparison
|
|
AI Feedback Generation
|
|
User Guidance & Progress Tracking


---

# AI Pipeline

The AI processing pipeline consists of:

## 1. Pose Detection

MediaPipe Pose is used to detect human body landmarks from video frames.

Extracted points include:

- Shoulder
- Elbow
- Wrist
- Hip
- Knee
- Ankle
- Other body joints

---

## 2. Biomechanical Analysis

The system calculates important movement metrics:

- Joint angles
- Body alignment
- Range of motion
- Movement consistency

These measurements are used to determine whether the exercise is performed correctly.

---

## 3. Exercise Evaluation

Each exercise has custom evaluation logic.

Examples:

Push-up:
- Elbow angle
- Body alignment
- Depth evaluation

Squat:
- Knee angle
- Hip movement
- Squat depth

Bicep Curl:
- Elbow movement
- Curl range
- Arm position

---

# User Guidance and Progress Tracking

The system helps users improve by providing:

- Exercise feedback
- Form correction suggestions
- Performance analysis
- Workout improvement insights

The platform is designed to support continuous user improvement by analyzing previous exercise sessions and tracking progress.

---

# System Architecture

                User

                  |
                  |

          React Frontend

                  |

                  |

          FastAPI Backend

                  |

    ----------------------------

    |                          |

AI Exercise Engine PostgreSQL Database

    |

    |

MediaPipe + OpenCV

    |

    |

Pose & Movement Analysis


---

# Technology Stack

## Frontend

- React.js
- Vite
- JavaScript
- HTML
- CSS


## Backend

- Python
- FastAPI
- Uvicorn
- SQLAlchemy
- PostgreSQL


## Artificial Intelligence

- MediaPipe Pose
- OpenCV
- NumPy
- Computer Vision Algorithms
- Pose Landmark Analysis
- Joint Angle Calculations


## DevOps

- Docker
- Docker Compose
- PostgreSQL Containerization

---

# Project Structure


AI-Exercise-Form-Analysis-System-V2/

│
├── backend/
│
│ ├── app/
│ │
│ │ ├── api/
│ │ ├── services/
│ │ ├── ai/
│ │ ├── models/
│ │ └── main.py
│ │
│ ├── requirements.txt
│ ├── Dockerfile
│ └── .env
│
│
├── frontend/
│
│ ├── src/
│ ├── package.json
│ ├── Dockerfile
│ └── .env
│
│
├── docker-compose.yml
│
└── README.md


---

# Installation and Running

## Method 1: Using Docker (Recommended)

### Requirements

Install:

- Docker Desktop
- Docker Compose


Verify installation:

```bash
docker --version

docker compose version
Run Complete Application

Go to project root:

cd AI-Exercise-Form-Analysis-System-V2

Start all services:

docker compose up

Docker will automatically start:

Frontend container
Backend container
PostgreSQL database container

Application URLs:

Frontend:

http://localhost:5173

Backend:

http://localhost:8000

API Documentation:

http://localhost:8000/docs
Run Docker in Background
docker compose up -d

Check running containers:

docker compose ps
Stop Application
docker compose down
Rebuild After Changes
docker compose up --build
Method 2: Running Without Docker
Backend Setup

Go to backend:

cd backend

Create virtual environment:

python -m venv venv

Activate:

Windows:

venv\Scripts\activate

Install dependencies:

pip install -r requirements.txt
Configure Backend Environment

Create:

backend/.env

Example:

DATABASE_URL=your_database_url

SECRET_KEY=your_secret_key
Start Backend

Run:

uvicorn app.main:app --reload

Backend:

http://localhost:8000

Swagger:

http://localhost:8000/docs
Frontend Setup Without Docker

Go to frontend:

cd frontend

Install packages:

npm install

Create:

frontend/.env

Add:

VITE_API_URL=http://localhost:8000

Run:

npm run dev

Frontend:

http://localhost:5173
>>>>>>> feature/backend-imran

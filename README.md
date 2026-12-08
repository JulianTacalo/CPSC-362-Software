Tuffy Trash

PROJECT OVERVIEW
Tuffy trash is a web based waste disposal classification application designed to promote proper waste disposal through the use of an AI model and gamifying the process of having trash.

The application uses the device camera and a trained machine model which is used to classify trash as either organic or reusable. In this demo users can capture photos and submit them to earn points based off of the confidence of the model and compete against one another.

FEATURES
-Live Camera Feed: Automatically accesses the user's camera.
-Live Waste Detection: Classifies waste in real time using a machine learning model.
-Photo Capture: Allows users to capture and classify individual images.
-Photo Submission: Allows users to "submit" captured photos and earn points.
-Confidence-Based Scoring: Awards points based on the model's classification confidence.
-User Login and Logout: Allows users to create and access temporary accounts.
-Leaderboard: Ranks users based on their accumulated points.
-Temportary User Data: Saves usernames, scores, and submission history using browser localStorage.

Code structure
Tuffy-Trash/
├── index.html
├── image_capture.py
├── trash_detection.js
├── user_system.py
├── README.md
└── model/
    ├── model.json
    ├── metadata.json
    └── weights.bin

FILE DESCRIPTIONS

index.html — Contains the main user interface, styling, camera display, login screen, and leaderboard.

image_capture.py — Handles camera access and initialization using PyScript.

trash_detection.js — Loads the machine learning model, performs waste classification, captures photos, and calculates potential points.

user_system.py — Manages user accounts, photo submissions, scoring, leaderboard rankings, and persistent user data.

model.json — Contains the machine learning model architecture.

metadata.json — Contains the model's classification labels and metadata.

weights.bin — Contains the trained model weights.

REQUIREMENTS

Python 3

A modern web browser

A device with a working camera

An internet connection to load PyScript and TensorFlow.js


HOW TO RUN THE APPLICATION

Clone or download this GitHub repository.

Open a terminal inside the Tuffy-Trash project directory.

Start a local HTTP server using the following command:

python3 -m http.server 8000

Open the following address in your web browser:

http://localhost:8000

Allow the website to access your camera when prompted.

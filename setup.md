# Setup, Deployment, and Interview Preparation

## 🚀 Setup & Deployment
This project is primarily a local desktop application utilizing OpenCV.

### Git Setup
To push this project to GitHub to impress recruiters, follow these exact commands:
```bash
git init
git add .
git commit -m "Initial commit: Complete Human Pose Estimation & Fitness Tracker"
git branch -M main
git remote add origin https://github.com/yourusername/Human-Pose-Estimation.git
git push -u origin main
```

### Common Errors & Fixes
- **Error: `cv2.error: OpenCV(4.x.x) ... error: (-215:Assertion failed)`**
  *Fix:* This usually means your webcam isn't accessible or is being used by another application. Ensure the index `cv2.VideoCapture(0)` is correct (try `1` or `2` if using an external camera).
- **Error: `ModuleNotFoundError: No module named 'mediapipe'`**
  *Fix:* Ensure you ran `pip install -r requirements.txt` in the correct active environment.

## 🎤 Interview Preparation Guide

### 1. Project Explanation (2-Minute Elevator Pitch)
"For my final year project, I developed an AI-powered Human Pose Estimation system and Virtual Fitness Tracker. I chose Python, OpenCV, and Google's MediaPipe because I wanted real-time performance on standard CPU hardware without needing expensive GPUs. 
The system detects 33 human body landmarks in real-time. I used Object-Oriented Programming to build a modular architecture: isolating the MediaPipe tracking engine, building a robust math utility layer for calculating joint angles, and developing an interactive OpenCV dashboard. 
The flagship feature is the Exercise Tracker, which automatically counts bicep curls, squats, and push-ups by calculating real-time angles between joints like the shoulder, elbow, and wrist. Finally, it logs all workout statistics to a CSV file for analytics."

### 2. Technical Architecture
- **Input Layer:** OpenCV `VideoCapture` streams webcam frames.
- **Processing Layer:** `PoseDetector` class (MediaPipe) processes the RGB image, extracts normalized coordinates, and projects them to pixel space.
- **Logic Layer:** The `ExerciseTracker` calculates specific joint angles using the `math.atan2` trigonometric function to determine "up" and "down" stages of exercises.
- **Output Layer:** OpenCV overlays the Dashboard UI, and the logging/CSV module writes persistent data.

### 3. Challenges Faced
- **Challenge:** Tracking rapid movements caused MediaPipe to lose landmarks briefly, crashing the angle calculator.
  *Solution:* I implemented `try/except` blocks and array boundary checks (`len(lm_list) > X`) to gracefully skip frames where landmarks are occluded, preventing application crashes.
- **Challenge:** Calculating the exact angle for exercises.
  *Solution:* I had to review trigonometry to implement the `math.atan2(y3-y2, x3-x2) - math.atan2(y1-y2, x1-x2)` formula to ensure angles were always returned in a clean 0-360 degree format regardless of the orientation.

### 4. Why MediaPipe instead of a Custom Model (e.g., YOLO or custom CNN)?
MediaPipe is highly optimized for edge devices and CPUs. Training a custom CNN for pose estimation requires massive datasets (like COCO) and heavy GPU resources for real-time inference. MediaPipe provides production-ready, sub-millisecond tracking out of the box, allowing me to focus on building the *application logic* (the fitness tracker) rather than reinventing the wheel.

### 5. HR Interview Questions
- **Q:** How did you manage your time while building this?
- **Q:** What would you do differently if you had to start this project again?
- **Q:** How does this project demonstrate your readiness for a software engineering role?
  *Answer focus:* Emphasize OOP, modular code, logging, error handling, and avoiding hard-coded "spaghetti" code.

### 6. Technical Interview Questions
- **Q:** What is the difference between `cv2.COLOR_BGR2RGB` and why did you use it?
  *A:* OpenCV reads images in BGR format by default, but MediaPipe expects RGB format. Failing to convert results in terrible tracking accuracy.
- **Q:** Explain how the angle is calculated.
  *A:* We take three points (e.g., shoulder, elbow, wrist). We use the `atan2` function to find the angle of the two lines relative to the x-axis and subtract them.
- **Q:** How does your program manage memory or file I/O?
  *A:* File writing (CSV) is handled gracefully at the application exit to prevent blocking the real-time webcam thread. I ensure `cap.release()` and `out.release()` are always called to free up system resources.

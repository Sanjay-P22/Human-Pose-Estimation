"""
Main application module for the Human Pose Estimation project.
Handles webcam streaming, the interactive dashboard, exercise tracking logic,
and saving outputs.
"""

import cv2
import time
import os
from src.pose_detector import PoseDetector
from src.utils import logger, calculate_angle, save_workout_stats

class ExerciseTracker:
    """Handles logic for counting repetitions for various exercises."""
    def __init__(self):
        self.exercises = ["Bicep Curls", "Squats", "Push-ups"]
        self.current_exercise_idx = 0
        self.counter = 0
        self.stage = None # "up" or "down"
        
    def get_current_exercise(self):
        return self.exercises[self.current_exercise_idx]
        
    def next_exercise(self):
        self.current_exercise_idx = (self.current_exercise_idx + 1) % len(self.exercises)
        self.counter = 0
        self.stage = None
        logger.info(f"Switched exercise to: {self.get_current_exercise()}")
        
    def update(self, lm_list):
        if not lm_list:
            return
            
        exercise = self.get_current_exercise()
        
        try:
            if exercise == "Bicep Curls":
                # Landmarks: 12 (Right Shoulder), 14 (Right Elbow), 16 (Right Wrist)
                if len(lm_list) > 16:
                    shoulder = lm_list[12][1:3]
                    elbow = lm_list[14][1:3]
                    wrist = lm_list[16][1:3]
                    angle = calculate_angle(shoulder, elbow, wrist)
                    
                    if angle > 160:
                        self.stage = "down"
                    if angle < 50 and self.stage == "down":
                        self.stage = "up"
                        self.counter += 1
                        
            elif exercise == "Squats":
                # Landmarks: 24 (Right Hip), 26 (Right Knee), 28 (Right Ankle)
                if len(lm_list) > 28:
                    hip = lm_list[24][1:3]
                    knee = lm_list[26][1:3]
                    ankle = lm_list[28][1:3]
                    angle = calculate_angle(hip, knee, ankle)
                    
                    if angle > 160:
                        self.stage = "up"
                    if angle < 90 and self.stage == "up":
                        self.stage = "down"
                        self.counter += 1
                        
            elif exercise == "Push-ups":
                # Landmarks: 12 (Right Shoulder), 14 (Right Elbow), 16 (Right Wrist)
                if len(lm_list) > 16:
                    shoulder = lm_list[12][1:3]
                    elbow = lm_list[14][1:3]
                    wrist = lm_list[16][1:3]
                    angle = calculate_angle(shoulder, elbow, wrist)
                    
                    if angle > 160:
                        self.stage = "up"
                    if angle < 70 and self.stage == "up":
                        self.stage = "down"
                        self.counter += 1
        except IndexError:
            # Landmarks not fully visible, pass silently
            pass

def draw_dashboard(img, fps, tracker, is_recording, show_landmarks, show_ids):
    """Draws the professional on-screen dashboard."""
    # Semi-transparent background
    overlay = img.copy()
    cv2.rectangle(overlay, (10, 10), (450, 240), (0, 0, 0), -1)
    alpha = 0.6
    cv2.addWeighted(overlay, alpha, img, 1 - alpha, 0, img)
    
    font = cv2.FONT_HERSHEY_SIMPLEX
    color = (255, 255, 255)
    
    # Left column details
    cv2.putText(img, f"FPS: {int(fps)}", (20, 40), font, 0.6, color, 2)
    cv2.putText(img, f"Exercise: {tracker.get_current_exercise()}", (20, 70), font, 0.6, (0, 255, 255), 2)
    cv2.putText(img, f"Reps: {tracker.counter}", (20, 100), font, 0.6, (0, 255, 0), 2)
    
    rec_status = "ON" if is_recording else "OFF"
    rec_color = (0, 0, 255) if is_recording else (150, 150, 150)
    cv2.putText(img, f"Recording: {rec_status}", (20, 130), font, 0.6, rec_color, 2)
    
    lm_status = "ON" if show_landmarks else "OFF"
    id_status = "ON" if show_ids else "OFF"
    cv2.putText(img, f"Landmarks: {lm_status} | IDs: {id_status}", (20, 160), font, 0.5, color, 1)
    
    # Instructions
    cv2.putText(img, "Shortcuts:", (20, 190), font, 0.5, color, 1)
    cv2.putText(img, "[E]xercise [S]creenshot [R]ecord [V]isibility [I]Ds [Q]uit", (20, 215), font, 0.4, color, 1)

def main():
    logger.info("Initializing Human Pose Estimation Application...")
    
    # Setup directories
    os.makedirs("assets/screenshots", exist_ok=True)
    os.makedirs("assets/demo_video", exist_ok=True)
    
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        logger.error("Could not open webcam. Please check your camera connection.")
        return

    # Video writing setup
    frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = None
    
    detector = PoseDetector(min_detection_confidence=0.7, min_tracking_confidence=0.7)
    tracker = ExerciseTracker()
    
    p_time = 0
    start_time = time.time()
    
    # State variables
    show_landmarks = True
    show_ids = False
    is_recording = False
    
    logger.info("Application started. Press 'Q' to quit.")
    
    while True:
        success, img = cap.read()
        if not success:
            logger.warning("Failed to grab frame from webcam. Retrying...")
            time.sleep(1)
            continue
            
        # Flip image horizontally for a selfie-view display
        img = cv2.flip(img, 1)

        # Detect pose
        img = detector.find_pose(img, draw=show_landmarks)
        lm_list = detector.find_position(img, draw_ids=show_ids)
        
        # Update exercise tracker
        tracker.update(lm_list)
        
        # Calculate FPS
        c_time = time.time()
        fps = 1 / (c_time - p_time) if (c_time - p_time) > 0 else 0
        p_time = c_time
        
        # Draw Dashboard
        draw_dashboard(img, fps, tracker, is_recording, show_landmarks, show_ids)

        # Handle recording
        if is_recording and out is not None:
            out.write(img)
            
        cv2.imshow("Human Pose Estimation Dashboard", img)
        
        # Keyboard interactions
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            filepath = f"assets/screenshots/screenshot_{int(time.time())}.png"
            cv2.imwrite(filepath, img)
            logger.info(f"Screenshot saved to {filepath}")
        elif key == ord('r'):
            is_recording = not is_recording
            if is_recording:
                filepath = f"assets/demo_video/record_{int(time.time())}.mp4"
                out = cv2.VideoWriter(filepath, fourcc, 20.0, (frame_width, frame_height))
                logger.info(f"Started recording to {filepath}")
            else:
                if out:
                    out.release()
                    out = None
                logger.info("Stopped recording")
        elif key == ord('v'):
            show_landmarks = not show_landmarks
            logger.info(f"Landmark visibility toggled: {show_landmarks}")
        elif key == ord('i'):
            show_ids = not show_ids
            logger.info(f"Landmark IDs toggled: {show_ids}")
        elif key == ord('e'):
            tracker.next_exercise()

    # Cleanup
    duration = time.time() - start_time
    if tracker.counter > 0:
        save_workout_stats(tracker.get_current_exercise(), tracker.counter, duration, fps)
        
    cap.release()
    if out:
        out.release()
    cv2.destroyAllWindows()
    logger.info("Application exited successfully.")

if __name__ == "__main__":
    main()

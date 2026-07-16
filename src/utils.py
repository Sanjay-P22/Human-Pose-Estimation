"""
Utility functions for Human Pose Estimation.
Provides mathematical operations, logging setup, and CSV writing helpers.
"""

import math
import logging
import csv
import os
from datetime import datetime

def setup_logger():
    """Configures and returns a logger for the application."""
    if not os.path.exists("logs"):
        os.makedirs("logs")
        
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(f"logs/pose_estimation_{datetime.now().strftime('%Y%m%d')}.log"),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger("PoseEstimator")

logger = setup_logger()

def calculate_angle(p1, p2, p3):
    """
    Calculates the angle formed by three points.
    
    Args:
        p1 (list/tuple): [x, y] coordinates of the first point.
        p2 (list/tuple): [x, y] coordinates of the middle point (vertex).
        p3 (list/tuple): [x, y] coordinates of the third point.
        
    Returns:
        float: The angle in degrees between 0 and 360.
    """
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    
    angle = math.degrees(math.atan2(y3 - y2, x3 - x2) - math.atan2(y1 - y2, x1 - x2))
    
    if angle < 0:
        angle += 360
        
    return angle

def save_workout_stats(exercise, reps, duration, avg_fps):
    """
    Saves workout statistics to a CSV file.
    
    Args:
        exercise (str): Name of the exercise.
        reps (int): Number of repetitions completed.
        duration (float): Duration of the workout in seconds.
        avg_fps (float): Average frames per second during the workout.
    """
    filename = "workout_stats.csv"
    file_exists = os.path.isfile(filename)
    
    try:
        with open(filename, mode='a', newline='') as file:
            writer = csv.writer(file)
            if not file_exists:
                writer.writerow(["Date", "Exercise", "Repetitions", "Duration (s)", "Average FPS"])
            
            date_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            writer.writerow([date_str, exercise, reps, round(duration, 2), round(avg_fps, 2)])
        logger.info(f"Workout stats saved: {reps} reps of {exercise}.")
    except Exception as e:
        logger.error(f"Failed to save workout stats: {e}")

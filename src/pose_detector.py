"""
PoseDetector Module
Encapsulates MediaPipe Pose estimation logic for detecting body landmarks
and rendering the skeleton.
"""

import cv2
import mediapipe as mp
from src.utils import logger

class PoseDetector:
    """
    A class used to perform human pose estimation using MediaPipe.
    """
    def __init__(self, static_image_mode=False, model_complexity=1,
                 smooth_landmarks=True, enable_segmentation=False,
                 smooth_segmentation=True, min_detection_confidence=0.5,
                 min_tracking_confidence=0.5):
        """
        Initializes the PoseDetector with MediaPipe parameters.
        """
        self.mp_draw = mp.solutions.drawing_utils
        self.mp_pose = mp.solutions.pose
        
        # Configure MediaPipe Pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=static_image_mode,
            model_complexity=model_complexity,
            smooth_landmarks=smooth_landmarks,
            enable_segmentation=enable_segmentation,
            smooth_segmentation=smooth_segmentation,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence
        )
        self.results = None

    def find_pose(self, img, draw=True):
        """
        Processes an image and finds the pose landmarks.
        
        Args:
            img (numpy.ndarray): The BGR image from OpenCV.
            draw (bool): Whether to draw the pose landmarks on the image.
            
        Returns:
            numpy.ndarray: The processed image with or without drawn landmarks.
        """
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        try:
            self.results = self.pose.process(img_rgb)
        except Exception as e:
            logger.error(f"Error processing image with MediaPipe: {e}")
            return img

        if self.results.pose_landmarks and draw:
            # Customize drawing specifications
            landmark_spec = self.mp_draw.DrawingSpec(color=(0, 0, 255), thickness=2, circle_radius=2)
            connection_spec = self.mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2)
            
            self.mp_draw.draw_landmarks(
                img, 
                self.results.pose_landmarks, 
                self.mp_pose.POSE_CONNECTIONS,
                landmark_spec,
                connection_spec
            )
        return img

    def find_position(self, img, draw_ids=False):
        """
        Extracts landmark coordinates from the processed image.
        
        Args:
            img (numpy.ndarray): The image to extract dimensions from.
            draw_ids (bool): Whether to draw landmark IDs on the image.
            
        Returns:
            list: A list of lists containing [id, x, y, visibility] for each landmark.
        """
        lm_list = []
        if self.results and self.results.pose_landmarks:
            for id, lm in enumerate(self.results.pose_landmarks.landmark):
                h, w, c = img.shape
                # Calculate pixel coordinates
                cx, cy = int(lm.x * w), int(lm.y * h)
                lm_list.append([id, cx, cy, lm.visibility])
                
                if draw_ids:
                    cv2.putText(img, str(id), (cx, cy), cv2.FONT_HERSHEY_PLAIN, 1, (255, 0, 0), 1)
        return lm_list

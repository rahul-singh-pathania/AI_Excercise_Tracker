import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import math
import numpy as np

class PoseDetector:
    def __init__(self, model_path='pose_landmarker_lite.task'):
        # Use the modern Tasks API to support Python 3.12+ 
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.PoseLandmarkerOptions(
            base_options=base_options,
            output_segmentation_masks=False,
            min_pose_detection_confidence=0.5,
            min_pose_presence_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.detector = vision.PoseLandmarker.create_from_options(options)
        
        # We can still use the new drawing_utils
        self.mp_draw = mp.tasks.vision.drawing_utils
        self.mp_pose_connections = mp.tasks.vision.PoseLandmarksConnections
        
        # Custom drawing styles for a futuristic look
        self.landmark_style = self.mp_draw.DrawingSpec(color=(0, 255, 255), thickness=2, circle_radius=3)
        self.connection_style = self.mp_draw.DrawingSpec(color=(255, 0, 255), thickness=2, circle_radius=2)
        self.results = None

    def find_pose(self, img, draw=True):
        """Processes the image and draws the pose landmarks."""
        # Convert OpenCV BGR image to MediaPipe Image
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
        
        self.results = self.detector.detect(mp_image)

        if self.results.pose_landmarks and draw:
            # Draw landmarks for the first detected person
            self.mp_draw.draw_landmarks(
                img, 
                self.results.pose_landmarks[0], 
                mp.tasks.vision.PoseLandmarksConnections.POSE_LANDMARKS,
                landmark_drawing_spec=self.landmark_style,
                connection_drawing_spec=self.connection_style
            )
        return img

    def get_position(self, img):
        """Returns a list of all landmark positions including visibility."""
        self.lm_list = []
        if self.results and self.results.pose_landmarks:
            for id, lm in enumerate(self.results.pose_landmarks[0]):
                h, w, c = img.shape
                # Calculate pixel coordinates from normalized landmarks
                cx, cy = int(lm.x * w), int(lm.y * h)
                # MediaPipe Tasks NormalizedLandmark has visibility attribute
                visibility = getattr(lm, 'visibility', 1.0)
                self.lm_list.append([id, cx, cy, visibility])
        return self.lm_list

    def find_angle(self, img, p1, p2, p3, draw=True):
        """
        Calculates the angle between three landmarks and optionally draws it.
        """
        if not self.lm_list or len(self.lm_list) <= max(p1, p2, p3):
            return 0

        # Get coordinates
        x1, y1 = self.lm_list[p1][1:3]
        x2, y2 = self.lm_list[p2][1:3]
        x3, y3 = self.lm_list[p3][1:3]

        # Check visibility
        v1 = self.lm_list[p1][3] if len(self.lm_list[p1]) > 3 else 1.0
        v2 = self.lm_list[p2][3] if len(self.lm_list[p2]) > 3 else 1.0
        v3 = self.lm_list[p3][3] if len(self.lm_list[p3]) > 3 else 1.0

        if v1 is not None and v2 is not None and v3 is not None:
            if min(v1, v2, v3) < 0.1:
                return -1  # Return invalid angle if extremely not visible

        # Calculate angle
        angle = math.degrees(math.atan2(y3 - y2, x3 - x2) - math.atan2(y1 - y2, x1 - x2))
        
        # Ensure angle is positive and <= 180
        if angle < 0:
            angle += 360
        if angle > 180:
            angle = 360 - angle

        # Draw the angle on the image with a sleek aesthetic
        if draw:
            cv2.line(img, (x1, y1), (x2, y2), (255, 255, 255), 3)
            cv2.line(img, (x3, y3), (x2, y2), (255, 255, 255), 3)
            
            # Glowing nodes
            for pt in [(x1, y1), (x2, y2), (x3, y3)]:
                cv2.circle(img, pt, 5, (0, 255, 255), cv2.FILLED)
                cv2.circle(img, pt, 15, (0, 255, 255), 2)
            
            # Put text slightly offset from the vertex
            cv2.putText(img, f'{int(angle)}', (x2 - 40, y2 + 40),
                        cv2.FONT_HERSHEY_DUPLEX, 1, (255, 0, 255), 2)
                        
        return angle

def draw_hud(img, feedback, percentage, counter):
    """Draws a premium Heads Up Display (HUD) on the OpenCV image."""
    h, w, _ = img.shape
    
    # 1. Semi-transparent background for text (Glassmorphism effect in CV2)
    overlay = img.copy()
    cv2.rectangle(overlay, (0, 0), (w, 100), (0, 0, 0), cv2.FILLED)
    alpha = 0.6
    img = cv2.addWeighted(overlay, alpha, img, 1 - alpha, 0)
    
    # 2. Determine colors based on performance
    if percentage == 100:
        bar_color = (0, 255, 0) # Green for perfect depth
        text_color = (0, 255, 0)
    else:
        bar_color = (0, 255, 255) # Yellow/Cyan for going down
        text_color = (255, 255, 255)
        
    # 3. Text Overlay
    cv2.putText(img, f"FEEDBACK: {feedback}", (20, 45), cv2.FONT_HERSHEY_DUPLEX, 1, text_color, 2)
    cv2.putText(img, f"REPS: {int(counter)}", (w - 200, 45), cv2.FONT_HERSHEY_DUPLEX, 1, (255, 0, 255), 2)
    
    # 4. Progress Bar (Vertical on the right side)
    bar_x = w - 50
    bar_y_start = 150
    bar_y_end = h - 50
    bar_height = bar_y_end - bar_y_start
    
    # Calculate pixel position for current percentage
    fill_y = int(bar_y_end - (bar_height * (percentage / 100)))
    
    # Draw empty bar container
    cv2.rectangle(img, (bar_x, bar_y_start), (bar_x + 20, bar_y_end), (255, 255, 255), 3)
    # Draw filled bar
    cv2.rectangle(img, (bar_x, fill_y), (bar_x + 20, bar_y_end), bar_color, cv2.FILLED)
    # Draw percentage text
    cv2.putText(img, f'{int(percentage)}%', (bar_x - 15, bar_y_start - 15), cv2.FONT_HERSHEY_DUPLEX, 0.8, bar_color, 2)
    
    return img

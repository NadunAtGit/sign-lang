import cv2
import mediapipe as mp
from typing import Optional, List


class MediaPipeHandler:
    """
    Handles hand detection and landmark extraction using MediaPipe.
    Designed to integrate with the sign detection pipeline.
    """

    def __init__(self, max_num_hands: int = 2, detection_confidence: float = 0.7, tracking_confidence: float = 0.7):
        # Initialize MediaPipe components
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_num_hands,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence
        )
        self.mp_drawing = mp.solutions.drawing_utils

    def detect_hands(self, frame) -> Optional[object]:
        """
        Detect hands in a given video frame and return hand landmarks.
        Returns None if no hands are detected.
        """
        # Convert frame to RGB as MediaPipe expects RGB input
        image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(image_rgb)

        if results.multi_hand_landmarks:
            # Return the first detected hand's landmarks for simplicity
            # You can modify this to return multiple hands if needed
            return results.multi_hand_landmarks[0]
        else:
            return None

    def detect_multiple_hands(self, frame) -> Optional[List[object]]:
        """
        Detect multiple hands (if needed).
        Returns a list of hand landmarks or None.
        """
        image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(image_rgb)

        if results.multi_hand_landmarks:
            return results.multi_hand_landmarks
        else:
            return None

    def draw_landmarks(self, frame, hand_landmarks) -> None:
        """
        Draw detected hand landmarks on the frame for visualization.
        """
        if hand_landmarks:
            self.mp_drawing.draw_landmarks(
                frame,
                hand_landmarks,
                self.mp_hands.HAND_CONNECTIONS,
                self.mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                self.mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=2)
            )

    def close(self):
        """Release MediaPipe resources."""
        self.hands.close()

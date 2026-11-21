"""Hand tracking with MediaPipe (21 landmarks per hand)."""
import mediapipe as mp


class HandTracker:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.6,
        )
        self.drawer = mp.solutions.drawing_utils

    def process(self, rgb):
        result = self.hands.process(rgb)
        if not result.multi_hand_landmarks:
            return None
        return result.multi_hand_landmarks[0]

    def draw(self, frame, landmarks):
        self.drawer.draw_landmarks(frame, landmarks,
                                   self.mp_hands.HAND_CONNECTIONS)

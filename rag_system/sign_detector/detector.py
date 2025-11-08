import cv2
import mediapipe as mp
import numpy as np
import pickle
import json
import time
import os
from collections import Counter, deque


class SignLanguageDetector:
    def __init__(self, model_path="mediapipe_asl_model.pkl", label_path="label_map.json"):
        # Get directory of this file (model/)
        base_dir = os.path.dirname(os.path.abspath(__file__))
        model_path = os.path.join(base_dir, model_path)
        label_path = os.path.join(base_dir, label_path)

        # Load model and label map
        with open(model_path, 'rb') as f:
            self.model = pickle.load(f)['model']
        with open(label_path, 'r') as f:
            self.label_encoder = json.load(f)
        self.inverse_label = {int(v): k for k, v in self.label_encoder.items()}

        # Initialize mediapipe
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.6
        )
        self.mp_draw = mp.solutions.drawing_utils

        # Prediction smoothing
        self.pred_buffer = deque(maxlen=20)

    def extract_landmarks(self, frame):
        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(img_rgb)
        if not results.multi_hand_landmarks:
            return None

        hand_landmarks = results.multi_hand_landmarks[0]
        landmarks = np.array([[lm.x, lm.y, lm.z] for lm in hand_landmarks.landmark], dtype=np.float32)
        wrist = landmarks[0].copy()
        landmarks[:, :2] -= wrist[:2]
        dists = np.linalg.norm(landmarks[:, :2], axis=1)
        maxd = np.max(dists)
        if maxd > 0:
            landmarks[:, :2] /= maxd
        return landmarks.flatten(), hand_landmarks

    def predict(self, landmarks):
        landmarks = landmarks.reshape(1, -1)
        pred = int(self.model.predict(landmarks)[0])
        probs = self.model.predict_proba(landmarks)[0]
        conf = float(probs[pred])
        label = self.inverse_label[pred]
        return label, conf

    def run(self):
        cap = cv2.VideoCapture(0)
        cap.set(3, 1280)
        cap.set(4, 720)

        current_word = ""
        last_letter = ""
        last_update = time.time()

        while True:
            ret, frame = cap.read()
            if not ret:
                break
            frame = cv2.flip(frame, 1)
            h, w = frame.shape[:2]

            result = self.extract_landmarks(frame)
            if result is not None:
                landmarks, hand_lms = result
                label, conf = self.predict(landmarks)

                # Draw hand
                self.mp_draw.draw_landmarks(
                    frame, hand_lms, self.mp_hands.HAND_CONNECTIONS,
                    self.mp_draw.DrawingSpec(color=(0,255,0), thickness=2, circle_radius=2)
                )

                # Add to buffer if confident enough
                if conf > 0.35:
                    self.pred_buffer.append(label)
                    most_common, count = Counter(self.pred_buffer).most_common(1)[0]
                    if most_common != last_letter and time.time() - last_update > 1.0:
                        current_word += most_common
                        last_letter = most_common
                        last_update = time.time()

                # Show prediction
                cv2.putText(frame, f"Letter: {label} ({conf*100:.1f}%)",
                            (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 0), 3)
            else:
                cv2.putText(frame, "Show your hand", (30, 60),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 100, 255), 3)
                self.pred_buffer.clear()

            # Show current word
            cv2.rectangle(frame, (0, h - 100), (w, h), (0, 0, 0), -1)
            cv2.putText(frame, f"Word: {current_word}",
                        (30, h - 40), cv2.FONT_HERSHEY_SIMPLEX, 1.8, (0, 255, 255), 3)

            cv2.imshow("ASL Detection", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('c'):
                current_word = ""
                print("Cleared word")

        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    detector = ASLRealTime()
    detector.run()

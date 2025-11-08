import cv2
import numpy as np
from datetime import datetime
from typing import Dict, List, Tuple
import json

# Import your existing detector
from rag_system.sign_detector.detector import SignLanguageDetector
from rag_system.mediapipe_handler import MediaPipeHandler

# Import RAG system components
from rag_system.database.db_manager import SignLanguageDBManager
from rag_system.recommendation.therapist_agent import TherapistRAGAgent


class GameSessionManager:
    """
    Integrates sign language detector with RAG system
    Manages practice sessions and provides real-time feedback
    """

    def __init__(self, db_path: str, knowledge_base_path: str):
        # Initialize components
        self.db = SignLanguageDBManager(db_path)
        self.rag_agent = TherapistRAGAgent(self.db, knowledge_base_path)

        # Initialize your existing detector
        self.sign_detector = SignLanguageDetector()
        self.mediapipe_handler = MediaPipeHandler()

        # Session state
        self.current_player_id = None
        self.current_sign_id = None
        self.session_start_time = None
        self.session_data = {
            'attempts': [],
            'accuracies': [],
            'timestamps': [],
            'errors_detected': []
        }

    def start_player_session(self, player_id: int) -> Dict:
        """Start a new practice session for a player"""
        self.current_player_id = player_id
        self.session_start_time = datetime.now()

        # Get player context and recommendations
        context = self.db.get_context_for_recommendation(player_id)
        recommendations = self.rag_agent.recommend_next_signs(player_id, num_recommendations=3)

        return {
            'player_profile': context['profile'],
            'statistics': context['statistics'],
            'recommended_signs': recommendations,
            'recent_progress': context['recent_progress'][:5]
        }

    def select_sign_to_practice(self, sign_id: int) -> Dict:
        """Select a sign for practice and get guidance"""
        self.current_sign_id = sign_id
        self.session_data = {
            'attempts': [],
            'accuracies': [],
            'timestamps': [],
            'errors_detected': []
        }

        # Get sign details
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM signs WHERE sign_id = ?", (sign_id,)
            )
            sign_info = dict(cursor.fetchone())

        # Get therapy strategies for this sign
        context = self.db.get_context_for_recommendation(self.current_player_id)
        strategies = self.db.get_therapy_strategies(
            disability_type=context['profile']['disability_type']
        )

        return {
            'sign_info': sign_info,
            'practice_tips': self._generate_practice_tips(sign_info, strategies),
            'demonstration_video': sign_info.get('video_path'),
            'target_accuracy': 0.80,  # 80% to consider successful
            'recommended_attempts': 3
        }

    def _generate_practice_tips(self, sign_info: Dict, strategies: List[Dict]) -> List[str]:
        """Generate contextual practice tips"""
        tips = []

        # Movement-specific tips
        movement = sign_info.get('movement_type')
        if movement == 'static':
            tips.append("Hold your hand shape steady and clear")
        elif movement == 'dynamic':
            tips.append("Make smooth, controlled movements")
        elif movement == 'circular':
            tips.append("Trace a complete circle shape")

        # Hand-specific tips
        body_part = sign_info.get('body_part_involved')
        if body_part == 'two_hands':
            tips.append("Use both hands together at the same time")
        elif body_part == 'face':
            tips.append("Remember the facial expression is part of the sign")

        # Difficulty-appropriate tips
        difficulty = sign_info.get('difficulty_level', 3)
        if difficulty >= 4:
            tips.append("This is a challenging sign - take your time!")
        else:
            tips.append("You can do this! Focus on accuracy over speed")

        return tips

    def process_attempt(self, video_frame: np.ndarray) -> Dict:
        """
        Process a single attempt at signing
        Integrates with your OpenCV/MediaPipe/CNN detector
        """
        # 1. Detect hand landmarks using MediaPipe
        hand_landmarks = self.mediapipe_handler.detect_hands(video_frame)

        if hand_landmarks is None:
            return {
                'success': False,
                'feedback': "I couldn't detect your hands. Please make sure they're visible to the camera.",
                'hand_detected': False
            }

        # 2. Run through CNN model for sign classification
        prediction = self.sign_detector.predict_sign(video_frame, hand_landmarks)

        # 3. Calculate accuracy and confidence
        accuracy = prediction['confidence']
        predicted_sign_id = prediction['sign_id']
        hand_confidence = prediction['hand_detection_confidence']

        is_correct = (predicted_sign_id == self.current_sign_id)

        # 4. Analyze errors using hand landmarks
        errors_detected = self._analyze_errors(
            hand_landmarks,
            expected_sign_id=self.current_sign_id,
            predicted_sign_id=predicted_sign_id,
            accuracy=accuracy
        )

        # 5. Log attempt data
        self.session_data['attempts'].append({
            'timestamp': datetime.now(),
            'is_correct': is_correct,
            'accuracy': accuracy,
            'hand_confidence': hand_confidence,
            'errors': errors_detected
        })

        # 6. Generate real-time feedback
        feedback = self._generate_realtime_feedback(
            is_correct, accuracy, errors_detected
        )

        # 7. Return results
        return {
            'success': True,
            'hand_detected': True,
            'is_correct': is_correct,
            'accuracy': accuracy,
            'hand_confidence': hand_confidence,
            'errors_detected': errors_detected,
            'feedback': feedback,
            'attempt_number': len(self.session_data['attempts'])
        }

    def _analyze_errors(self, hand_landmarks, expected_sign_id: int,
                        predicted_sign_id: int, accuracy: float) -> List[str]:
        """
        Analyze what errors occurred using MediaPipe landmarks
        Maps to error patterns in knowledge base
        """
        errors = []

        # Get expected sign characteristics
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM signs WHERE sign_id = ?", (expected_sign_id,)
            )
            expected_sign = dict(cursor.fetchone())

        # Check for common error patterns

        # 1. Hand shape errors
        if accuracy < 0.6:
            # Analyze finger positions
            finger_positions = self._extract_finger_positions(hand_landmarks)
            if not self._check_finger_extension(finger_positions, expected_sign):
                errors.append("incorrect_finger_extension")

        # 2. Movement errors
        if expected_sign['movement_type'] in ['dynamic', 'circular']:
            movement_quality = self._analyze_movement(hand_landmarks)
            if movement_quality['range'] < 0.3:  # Movement too small
                errors.append("insufficient_movement_range")
            if movement_quality['speed'] > 2.0:  # Movement too fast
                errors.append("movement_too_fast")

        # 3. Location errors
        hand_y = hand_landmarks.landmark[0].y  # Wrist landmark
        if expected_sign['body_part_involved'] == 'face' and hand_y > 0.5:
            errors.append("wrong_body_location")

        # 4. Bilateral coordination (for two-handed signs)
        if expected_sign['body_part_involved'] == 'two_hands':
            if not self._check_both_hands_present(hand_landmarks):
                errors.append("dominant_hand_only")

        return errors

    def _extract_finger_positions(self, landmarks) -> Dict:
        """Extract finger extension status from landmarks"""
        # MediaPipe landmark indices
        finger_tips = [4, 8, 12, 16, 20]  # Thumb, Index, Middle, Ring, Pinky tips
        finger_mcp = [2, 5, 9, 13, 17]  # Base knuckles

        positions = {}
        for i, tip in enumerate(finger_tips):
            tip_y = landmarks.landmark[tip].y
            mcp_y = landmarks.landmark[finger_mcp[i]].y
            positions[f'finger_{i}'] = 'extended' if tip_y < mcp_y else 'bent'

        return positions

    def _check_finger_extension(self, positions: Dict, expected_sign: Dict) -> bool:
        """Check if finger positions match expected sign"""
        # This is simplified - you'd map each sign to expected finger positions
        # For now, just basic validation
        return True  # Placeholder

    def _analyze_movement(self, landmarks) -> Dict:
        """Analyze movement quality from hand tracking"""
        # This would track hand position over multiple frames
        # For now, placeholder
        return {
            'range': 0.5,  # Normalized movement range
            'speed': 1.0,  # Normalized speed
            'smoothness': 0.8  # Path smoothness
        }

    def _check_both_hands_present(self, landmarks) -> bool:
        """Check if both hands are detected"""
        # MediaPipe provides multi_hand_landmarks for multiple hands
        return True  # Placeholder - check if list has 2 hands

    def _generate_realtime_feedback(self, is_correct: bool,
                                    accuracy: float, errors: List[str]) -> str:
        """Generate encouraging, specific feedback"""
        if is_correct and accuracy >= 0.9:
            feedback = "Excellent! Your sign was perfect! 🌟"
        elif is_correct and accuracy >= 0.7:
            feedback = "Great job! That was very good! 👍"
        elif accuracy >= 0.5:
            feedback = "You're getting close! Let's try again!"
        else:
            feedback = "Let's practice this together. "

        # Add error-specific guidance
        if errors:
            error_data = json.load(open('rag_system/knowledge_base/error_patterns.json'))
            for error_type in errors[:2]:  # Max 2 corrections at once
                # Find the error in knowledge base
                for category in error_data['common_errors'].values():
                    for error in category:
                        if error['error_id'].split('_')[1] in error_type:
                            feedback += f" {error['correction_strategy']}"
                            break

        return feedback

    def end_practice_session(self) -> Dict:
        """
        End practice session and save results
        Generate therapeutic feedback using RAG
        """
        if not self.session_data['attempts']:
            return {'error': 'No attempts recorded'}

        # Calculate session statistics
        total_attempts = len(self.session_data['attempts'])
        correct_attempts = sum(1 for a in self.session_data['attempts'] if a['is_correct'])
        avg_accuracy = np.mean([a['accuracy'] for a in self.session_data['attempts']])
        avg_hand_confidence = np.mean([a['hand_confidence'] for a in self.session_data['attempts']])

        # Collect all errors
        all_errors = []
        for attempt in self.session_data['attempts']:
            all_errors.extend(attempt['errors'])

        # Calculate completion time
        if self.session_data['attempts']:
            session_duration = (
                    self.session_data['attempts'][-1]['timestamp'] -
                    self.session_data['attempts'][0]['timestamp']
            ).total_seconds()
        else:
            session_duration = 0

        # Log to database
        session_id = self.db.log_practice_session(
            player_id=self.current_player_id,
            sign_id=self.current_sign_id,
            accuracy=avg_accuracy,
            completion_time=session_duration,
            hand_confidence=avg_hand_confidence,
            errors=list(set(all_errors)),
            emotion='neutral'  # You could detect this from facial expressions
        )

        # Get therapeutic feedback from RAG agent
        context = self.db.get_context_for_recommendation(self.current_player_id)
        session_data_for_rag = {
            'accuracy': avg_accuracy,
            'errors_made': json.dumps(list(set(all_errors))),
            'attempts': total_attempts,
            'session_id': session_id
        }

        therapeutic_feedback = self.rag_agent.generate_practice_feedback(
            session_data_for_rag, context
        )

        # Prepare comprehensive session summary
        session_summary = {
            'session_id': session_id,
            'sign_practiced': self.current_sign_id,
            'total_attempts': total_attempts,
            'successful_attempts': correct_attempts,
            'average_accuracy': avg_accuracy,
            'session_duration_seconds': session_duration,
            'errors_encountered': list(set(all_errors)),
            'therapeutic_feedback': therapeutic_feedback,
            'performance_trend': self._analyze_trend(),
            'ready_for_next': avg_accuracy >= 0.80 and correct_attempts >= 3
        }

        return session_summary

    def _analyze_trend(self) -> str:
        """Analyze if performance is improving, declining, or stable"""
        if len(self.session_data['attempts']) < 3:
            return 'insufficient_data'

        accuracies = [a['accuracy'] for a in self.session_data['attempts']]
        first_half = np.mean(accuracies[:len(accuracies) // 2])
        second_half = np.mean(accuracies[len(accuracies) // 2:])

        if second_half > first_half + 0.1:
            return 'improving'
        elif second_half < first_half - 0.1:
            return 'declining'
        else:
            return 'stable'

    def get_progress_dashboard(self, player_id: int) -> Dict:
        """Generate comprehensive progress dashboard"""
        context = self.db.get_context_for_recommendation(player_id)

        dashboard = {
            'player_profile': context['profile'],
            'overall_statistics': context['statistics'],
            'signs_mastered': len(context['mastered_signs']),
            'signs_in_progress': len(context['recent_progress']),
            'recent_sessions': context['recent_sessions'][:5],
            'struggling_areas': context['struggling_signs'],
            'recommended_focus': self.rag_agent.recommend_next_signs(player_id, 1)[0],
            'achievements': self._calculate_achievements(context)
        }

        return dashboard

    def _calculate_achievements(self, context: Dict) -> List[Dict]:
        """Calculate achievements/badges earned"""
        achievements = []

        mastered_count = context['statistics']['mastered_count']
        if mastered_count >= 5:
            achievements.append({'badge': 'First Steps', 'description': 'Mastered 5 signs!'})
        if mastered_count >= 10:
            achievements.append({'badge': 'Rising Star', 'description': 'Mastered 10 signs!'})
        if mastered_count >= 25:
            achievements.append({'badge': 'Sign Master', 'description': 'Mastered 25 signs!'})

        avg_accuracy = context['statistics'].get('avg_accuracy', 0)
        if avg_accuracy >= 0.9:
            achievements.append({'badge': 'Perfectionist', 'description': '90%+ accuracy!'})

        return achievements
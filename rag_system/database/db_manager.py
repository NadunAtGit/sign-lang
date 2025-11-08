import os
import sqlite3
from datetime import datetime
from typing import List, Dict, Optional, Tuple
import json
import pandas as pd
from contextlib import contextmanager


class SignLanguageDBManager:
    def __init__(self, db_path: str = "data/database/sign_learning.db"):
        """Initialize the database manager"""
        self.db_path = db_path
        self.connection_verified = False

        # ✅ Only initialize schema if DB doesn't exist
        if not os.path.exists(self.db_path):
            print("🆕 Creating new database and initializing schema...")
            self.init_database()
        else:
            print("✅ Database already exists — skipping schema creation.")

        # Verify DB connection
        self.verify_connection()

    # ==================== Connection Management ====================
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def verify_connection(self):
        """Check if database connection works"""
        try:
            with self.get_connection() as conn:
                conn.execute("SELECT 1")
            self.connection_verified = True
            print("✓ Database connection verified")
        except Exception as e:
            self.connection_verified = False
            print(f"✗ Database connection failed: {e}")

    def init_database(self):
        """Initialize database with schema"""
        schema_path = 'rag_system/database/schema.sql'
        if not os.path.exists(schema_path):
            raise FileNotFoundError(f"❌ Schema file not found at {schema_path}")

        with open(schema_path, 'r', encoding='utf-8') as f:
            schema = f.read()

        with self.get_connection() as conn:
            conn.executescript(schema)
        print("✅ Database schema initialized successfully")

    # ==================== Player Management ====================
    def create_player(self, username: str, age: int, disability_type: str,
                      learning_style: str = "visual") -> int:
        with self.get_connection() as conn:
            cursor = conn.execute(
                """INSERT INTO players (username, age, disability_type, learning_style, last_active)
                   VALUES (?, ?, ?, ?, ?)""",
                (username, age, disability_type, learning_style, datetime.now())
            )
            return cursor.lastrowid

    def get_player_profile(self, player_id: int) -> Optional[Dict]:
        with self.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM players WHERE player_id = ?", (player_id,)
            ).fetchone()
            return dict(row) if row else None

    # ==================== Progress Tracking ====================
    def log_practice_session(self, player_id: int, sign_id: int,
                             accuracy: float, completion_time: float,
                             hand_confidence: float, errors: List[str],
                             emotion: str = "neutral") -> int:
        with self.get_connection() as conn:
            cursor = conn.execute(
                """INSERT INTO practice_sessions 
                   (player_id, sign_id, session_start, session_end, accuracy, 
                    hand_detection_confidence, gesture_completion_time, 
                    errors_made, emotion_detected)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (player_id, sign_id, datetime.now(), datetime.now(),
                 accuracy, hand_confidence, completion_time,
                 json.dumps(errors), emotion)
            )
            session_id = cursor.lastrowid
            self._update_player_progress(conn, player_id, sign_id, accuracy, completion_time)
            return session_id

    def _update_player_progress(self, conn, player_id: int, sign_id: int,
                                accuracy: float, completion_time: float):
        cursor = conn.execute(
            """SELECT * FROM player_progress WHERE player_id = ? AND sign_id = ?""",
            (player_id, sign_id)
        )
        existing = cursor.fetchone()
        if existing:
            attempts = existing['attempts'] + 1
            successful = existing['successful_attempts'] + (1 if accuracy >= 0.7 else 0)
            avg_accuracy = (existing['accuracy_rate'] * existing['attempts'] + accuracy) / attempts
            avg_time = (existing['avg_completion_time'] * existing['attempts'] + completion_time) / attempts
            mastery = self._calculate_mastery(attempts, avg_accuracy, avg_time)
            confidence = self._calculate_confidence(attempts, avg_accuracy)
            conn.execute(
                """UPDATE player_progress 
                   SET attempts = ?, successful_attempts = ?, accuracy_rate = ?, avg_completion_time = ?,
                       last_practiced = ?, mastery_level = ?, confidence_score = ?
                   WHERE player_id = ? AND sign_id = ?""",
                (attempts, successful, avg_accuracy, avg_time, datetime.now(), mastery, confidence,
                 player_id, sign_id)
            )
        else:
            mastery = 1 if accuracy >= 0.7 else 0
            conn.execute(
                """INSERT INTO player_progress 
                   (player_id, sign_id, attempts, successful_attempts, accuracy_rate, avg_completion_time, 
                    last_practiced, mastery_level, confidence_score)
                   VALUES (?, ?, 1, ?, ?, ?, ?, ?, ?)""",
                (player_id, sign_id, 1 if accuracy >= 0.7 else 0, accuracy, completion_time,
                 datetime.now(), mastery, accuracy)
            )

    def _calculate_mastery(self, attempts: int, accuracy: float, completion_time: float) -> int:
        if attempts < 3:
            return 0
        if accuracy >= 0.95 and attempts >= 10 and completion_time < 5:
            return 5
        elif accuracy >= 0.85 and attempts >= 7:
            return 4
        elif accuracy >= 0.75 and attempts >= 5:
            return 3
        elif accuracy >= 0.65 and attempts >= 3:
            return 2
        else:
            return 1

    def _calculate_confidence(self, attempts: int, accuracy: float) -> float:
        consistency_factor = min(attempts / 10, 1.0)
        return accuracy * consistency_factor

    def get_player_progress(self, player_id: int, limit: int = None) -> pd.DataFrame:
        query = """
            SELECT pp.*, s.sign_name, s.category, s.difficulty_level
            FROM player_progress pp
            JOIN signs s ON pp.sign_id = s.sign_id
            WHERE pp.player_id = ?
            ORDER BY pp.last_practiced DESC
        """
        if limit:
            query += f" LIMIT {limit}"
        with self.get_connection() as conn:
            return pd.read_sql_query(query, conn, params=(player_id,))

    # ==================== Context for RAG ====================
    def get_context_for_recommendation(self, player_id: int) -> Dict:
        with self.get_connection() as conn:
            profile = self.get_player_profile(player_id)
            recent_progress = pd.read_sql_query(
                """SELECT pp.*, s.sign_name, s.category, s.difficulty_level
                   FROM player_progress pp
                   JOIN signs s ON pp.sign_id = s.sign_id
                   WHERE pp.player_id = ?
                   ORDER BY pp.last_practiced DESC
                   LIMIT 10""",
                conn, params=(player_id,)
            )
            mastered_signs = pd.read_sql_query(
                """SELECT s.* FROM signs s
                   JOIN player_progress pp ON s.sign_id = pp.sign_id
                   WHERE pp.player_id = ? AND pp.mastery_level >= 4""",
                conn, params=(player_id,)
            )
            struggling_signs = pd.read_sql_query(
                """SELECT pp.*, s.sign_name, s.difficulty_level
                   FROM player_progress pp
                   JOIN signs s ON pp.sign_id = s.sign_id
                   WHERE pp.player_id = ? AND pp.attempts >= 5 AND pp.accuracy_rate < 0.7
                   ORDER BY pp.accuracy_rate ASC
                   LIMIT 5""",
                conn, params=(player_id,)
            )
            recent_sessions = pd.read_sql_query(
                """SELECT ps.*, s.sign_name
                   FROM practice_sessions ps
                   JOIN signs s ON ps.sign_id = s.sign_id
                   WHERE ps.player_id = ?
                   ORDER BY ps.session_start DESC
                   LIMIT 20""",
                conn, params=(player_id,)
            )
            return {
                "profile": profile,
                "recent_progress": recent_progress.to_dict('records'),
                "mastered_signs": mastered_signs.to_dict('records'),
                "struggling_signs": struggling_signs.to_dict('records'),
                "recent_sessions": recent_sessions.to_dict('records'),
                "statistics": self._calculate_player_statistics(player_id)
            }

    def _calculate_player_statistics(self, player_id: int) -> Dict:
        with self.get_connection() as conn:
            stats = {}
            row = conn.execute(
                """SELECT AVG(accuracy_rate) as avg_accuracy, SUM(attempts) as total_attempts,
                          COUNT(DISTINCT sign_id) as unique_signs
                   FROM player_progress WHERE player_id = ?""",
                (player_id,)
            ).fetchone()
            stats.update(dict(row))
            stats['mastered_count'] = conn.execute(
                """SELECT COUNT(*) FROM player_progress WHERE player_id = ? AND mastery_level >= 4""",
                (player_id,)
            ).fetchone()[0]
            avg_session = conn.execute(
                """SELECT AVG((julianday(session_end) - julianday(session_start)) * 24 * 60)
                   FROM practice_sessions WHERE player_id = ?""",
                (player_id,)
            ).fetchone()[0]
            stats['avg_session_minutes'] = avg_session or 0
            return stats

    # ==================== Sign Management ====================
    def get_available_signs(self, player_id: int, difficulty_range: Tuple[int, int] = None) -> pd.DataFrame:
        query = """
            SELECT s.* FROM signs s
            WHERE s.sign_id NOT IN (
                SELECT sign_id FROM player_progress WHERE player_id = ? AND mastery_level >= 4
            )
        """
        params = [player_id]
        if difficulty_range:
            query += " AND s.difficulty_level BETWEEN ? AND ?"
            params.extend(difficulty_range)
        query += " ORDER BY s.difficulty_level, s.category"
        with self.get_connection() as conn:
            return pd.read_sql_query(query, conn, params=params)

    def add_sign_to_knowledge_base(self, sign_data: Dict) -> int:
        with self.get_connection() as conn:
            cursor = conn.execute(
                """INSERT INTO signs 
                   (sign_name, category, difficulty_level, hand_shape, movement_type, body_part_involved, 
                    cognitive_load, motor_complexity, prerequisites, description, video_path, image_path)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (sign_data['sign_name'], sign_data['category'], sign_data['difficulty_level'],
                 sign_data.get('hand_shape'), sign_data.get('movement_type'), sign_data.get('body_part_involved'),
                 sign_data.get('cognitive_load', 3), sign_data.get('motor_complexity', 3),
                 json.dumps(sign_data.get('prerequisites', [])), sign_data.get('description'),
                 sign_data.get('video_path'), sign_data.get('image_path'))
            )
            return cursor.lastrowid

    # ==================== Therapy Strategies ====================
    def get_therapy_strategies(self, scenario: str = None, disability_type: str = None) -> List[Dict]:
        query = "SELECT * FROM therapy_strategies WHERE 1=1"
        params = []
        if scenario:
            query += " AND applicable_scenarios LIKE ?"
            params.append(f"%{scenario}%")
        if disability_type:
            query += " AND disability_types LIKE ?"
            params.append(f"%{disability_type}%")
        with self.get_connection() as conn:
            return [dict(row) for row in conn.execute(query, params)]

    def save_recommendation(self, player_id: int, sign_id: int, rec_type: str, reasoning: str, priority: float):
        with self.get_connection() as conn:
            conn.execute(
                """INSERT INTO therapy_recommendations
                   (player_id, recommended_sign_id, recommendation_type, reasoning, priority_score)
                   VALUES (?, ?, ?, ?, ?)""",
                (player_id, sign_id, rec_type, reasoning, priority)
            )

    # ==================== Utility ====================
    def print_database_info(self):
        """Print info about all tables in the database"""
        with self.get_connection() as conn:
            cursor = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table';"
            )
            tables = [row['name'] for row in cursor.fetchall()]
            print(f"✓ Found {len(tables)} tables:")
            for table in tables:
                count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                print(f"   • {table}: {count} records")

    def get_existing_recommendations(self, player_id):
        with self.get_connection() as conn:
            query = """
            SELECT r.*, s.sign_name
            FROM therapy_recommendations r
            JOIN signs s ON r.recommended_sign_id = s.sign_id
            WHERE r.player_id = ? AND r.completed = 0
            ORDER BY r.priority_score DESC;
            """
            return pd.read_sql_query(query, conn, params=[player_id])

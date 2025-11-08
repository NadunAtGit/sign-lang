"""
Complete Backend Architecture for Sign Language Learning Game
Using FastAPI for optimal performance and Python integration
"""

# File: backend/main.py
from fastapi import FastAPI, WebSocket, HTTPException, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from typing import List, Optional
import uvicorn
import cv2
import numpy as np
from datetime import datetime, timedelta
import jwt
from jwt import ExpiredSignatureError, DecodeError
import bcrypt
import sys
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import your existing systems
from rag_system.database.db_manager import SignLanguageDBManager
from rag_system.recommendation.therapist_agent import TherapistRAGAgent
from rag_system.sign_detector.detector import SignLanguageDetector
from integration.session_manager import GameSessionManager

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Initialize FastAPI app
app = FastAPI(
    title="Sign Language Learning API",
    description="Backend for AI-powered sign language education game",
    version="1.0.0"
)

# Enable CORS for frontend (adjust domain in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== SECURITY CONFIG ====================
security = HTTPBearer()
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours

# ==================== SYSTEM INITIALIZATION ====================
db_manager = SignLanguageDBManager()
rag_agent = TherapistRAGAgent(
    db_manager=db_manager,
    knowledge_base_path="rag_system/knowledge_base"
)
session_manager = GameSessionManager(
    db_path="data/database/sign_learning.db",
    knowledge_base_path="rag_system/knowledge_base"
)

# ==================== DATA MODELS ====================
class UserRegister(BaseModel):
    username: str
    email: EmailStr
    password: str
    age: int
    disability_type: str
    learning_style: str = "visual"


class UserLogin(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str
    player_id: int
    username: str


class SignPracticeAttempt(BaseModel):
    sign_id: int
    accuracy: float
    completion_time: float
    errors: List[str]


class RecommendationRequest(BaseModel):
    player_id: int
    num_recommendations: int = 3

# ==================== NEW DATA MODELS ====================
class PracticeLog(BaseModel):
    player_id: int
    sign_id: int
    sign_name: str
    accuracy: float
    completion_time: float
    errors: List[str] = []
    hand_confidence: float = 0.0
    emotion_detected: Optional[str] = None

class SignMasteryUpdate(BaseModel):
    player_id: int
    sign_id: int
    mastery_achieved: bool


# ==================== AUTHENTICATION HELPERS ====================
def create_access_token(data: dict):
    """Create JWT token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Verify JWT token validity"""
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except DecodeError:
        raise HTTPException(status_code=401, detail="Invalid token format")
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Token verification failed: {str(e)}")


def hash_password(password: str) -> str:
    """Hash password with bcrypt"""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password"""
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))


# ==================== BASIC ROUTES ====================
@app.get("/")
async def root():
    return {"message": "Sign Language Learning API", "version": "1.0.0", "status": "running"}


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "database": "connected" if db_manager.connection_verified else "disconnected",
        "timestamp": datetime.now().isoformat()
    }


# ==================== AUTH ROUTES ====================
@app.post("/api/auth/register", response_model=Token)
async def register(user: UserRegister):
    """Register a new user"""
    try:
        hashed_pwd = hash_password(user.password)
        player_id = db_manager.create_player(
            username=user.username,
            age=user.age,
            disability_type=user.disability_type,
            learning_style=user.learning_style
        )

        token = create_access_token({"player_id": player_id, "username": user.username})
        return {
            "access_token": token,
            "token_type": "bearer",
            "player_id": player_id,
            "username": user.username
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/auth/login", response_model=Token)
async def login(credentials: UserLogin):
    """Login user"""
    try:
        with db_manager.get_connection() as conn:
            cursor = conn.execute(
                "SELECT player_id, username FROM players WHERE username = ?",
                (credentials.username,)
            )
            player = cursor.fetchone()

        if not player:
            raise HTTPException(status_code=401, detail="Invalid credentials")

        token = create_access_token({
            "player_id": player["player_id"],
            "username": player["username"]
        })
        return {
            "access_token": token,
            "token_type": "bearer",
            "player_id": player["player_id"],
            "username": player["username"]
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/auth/me")
async def get_current_user(payload: dict = Depends(verify_token)):
    """Get current logged-in user info"""
    player_id = payload.get("player_id")
    player = db_manager.get_player_profile(player_id)
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    return player


# ==================== PLAYER DASHBOARD ====================
@app.get("/api/player/{player_id}/dashboard")
async def get_dashboard(player_id: int, payload: dict = Depends(verify_token)):
    if payload.get("player_id") != player_id:
        raise HTTPException(status_code=403, detail="Unauthorized")
    try:
        return session_manager.get_progress_dashboard(player_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/player/{player_id}/progress")
async def get_progress(player_id: int, limit: int = 10, payload: dict = Depends(verify_token)):
    if payload.get("player_id") != player_id:
        raise HTTPException(status_code=403, detail="Unauthorized")
    try:
        progress = db_manager.get_player_progress(player_id, limit=limit)
        return progress.to_dict("records")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== GAME SESSION ====================
@app.post("/api/session/start/{player_id}")
async def start_session(player_id: int, payload: dict = Depends(verify_token)):
    if payload.get("player_id") != player_id:
        raise HTTPException(status_code=403, detail="Unauthorized")
    try:
        return session_manager.start_player_session(player_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/session/end/{player_id}")
async def end_session(player_id: int, payload: dict = Depends(verify_token)):
    if payload.get("player_id") != player_id:
        raise HTTPException(status_code=403, detail="Unauthorized")
    try:
        return session_manager.end_practice_session()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== SIGN DETECTION ====================
@app.websocket("/ws/detect/{player_id}")
async def websocket_detect(websocket: WebSocket, player_id: int):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_bytes()
            nparr = np.frombuffer(data, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            result = session_manager.process_attempt(frame)
            await websocket.send_json(result)
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        await websocket.close()


@app.post("/api/detect/frame/{player_id}")
async def detect_from_frame(
    player_id: int,
    file: UploadFile = File(...),
    payload: dict = Depends(verify_token)
):
    if payload.get("player_id") != player_id:
        raise HTTPException(status_code=403, detail="Unauthorized")
    try:
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        return session_manager.process_attempt(frame)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== RAG RECOMMENDATIONS ====================
@app.get("/api/recommendations/{player_id}")
async def get_recommendations(player_id: int, num_recommendations: int = 3, payload: dict = Depends(verify_token)):
    if payload.get("player_id") != player_id:
        raise HTTPException(status_code=403, detail="Unauthorized")
    try:
        recs = rag_agent.recommend_next_signs(player_id, num_recommendations=num_recommendations)
        return {"recommendations": recs}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/practice/log")
async def log_practice_session(
        log_data: PracticeLog,
        payload: dict = Depends(verify_token)
):
    """
    Log a practice session and update player progress.
    This is called after each sign attempt.
    """
    if payload.get("player_id") != log_data.player_id:
        raise HTTPException(status_code=403, detail="Unauthorized")

    try:
        with db_manager.get_connection() as conn:
            # 1. Insert into practice_sessions table
            session_id = conn.execute("""
                INSERT INTO practice_sessions (
                    player_id, sign_id, session_start, session_end,
                    accuracy, hand_detection_confidence, 
                    gesture_completion_time, errors_made,
                    emotion_detected
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                log_data.player_id,
                log_data.sign_id,
                datetime.now(),
                datetime.now(),
                log_data.accuracy,
                log_data.hand_confidence,
                log_data.completion_time,
                json.dumps(log_data.errors),
                log_data.emotion_detected
            )).lastrowid

            # 2. Update or create player_progress entry
            # Check if progress record exists
            existing = conn.execute("""
                SELECT progress_id, attempts, successful_attempts, 
                       accuracy_rate, mastery_level
                FROM player_progress
                WHERE player_id = ? AND sign_id = ?
            """, (log_data.player_id, log_data.sign_id)).fetchone()

            if existing:
                # Update existing record
                new_attempts = existing['attempts'] + 1
                new_successful = existing['successful_attempts']
                if log_data.accuracy >= 0.7:  # Success threshold
                    new_successful += 1

                # Calculate new accuracy rate (weighted average)
                old_accuracy = existing['accuracy_rate'] or 0
                new_accuracy = (old_accuracy * existing['attempts'] + log_data.accuracy) / new_attempts

                # Calculate mastery level (0-5 scale)
                # Based on: consistency, accuracy, and number of successful attempts
                consistency = new_successful / new_attempts
                mastery_level = 0
                if consistency >= 0.9 and new_accuracy >= 0.9 and new_successful >= 5:
                    mastery_level = 5
                elif consistency >= 0.8 and new_accuracy >= 0.8 and new_successful >= 4:
                    mastery_level = 4
                elif consistency >= 0.7 and new_accuracy >= 0.7 and new_successful >= 3:
                    mastery_level = 3
                elif consistency >= 0.6 and new_successful >= 2:
                    mastery_level = 2
                elif new_successful >= 1:
                    mastery_level = 1

                conn.execute("""
                    UPDATE player_progress
                    SET attempts = ?,
                        successful_attempts = ?,
                        accuracy_rate = ?,
                        avg_completion_time = ?,
                        last_practiced = ?,
                        mastery_level = ?,
                        confidence_score = ?
                    WHERE progress_id = ?
                """, (
                    new_attempts,
                    new_successful,
                    new_accuracy,
                    log_data.completion_time,
                    datetime.now(),
                    mastery_level,
                    consistency,
                    existing['progress_id']
                ))
            else:
                # Create new progress record
                success = 1 if log_data.accuracy >= 0.7 else 0
                mastery_level = 1 if success else 0

                conn.execute("""
                    INSERT INTO player_progress (
                        player_id, sign_id, attempts, successful_attempts,
                        accuracy_rate, avg_completion_time, last_practiced,
                        mastery_level, confidence_score
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    log_data.player_id,
                    log_data.sign_id,
                    1,
                    success,
                    log_data.accuracy,
                    log_data.completion_time,
                    datetime.now(),
                    mastery_level,
                    success
                ))

            conn.commit()

            # 3. Get updated progress and check for mastery
            updated_progress = conn.execute("""
                SELECT mastery_level, accuracy_rate, successful_attempts
                FROM player_progress
                WHERE player_id = ? AND sign_id = ?
            """, (log_data.player_id, log_data.sign_id)).fetchone()

            mastered = updated_progress['mastery_level'] >= 4

            # 4. Generate feedback using RAG agent
            session_data = {
                'accuracy': log_data.accuracy,
                'errors_made': json.dumps(log_data.errors),
                'completion_time': log_data.completion_time
            }

            context = db_manager.get_context_for_recommendation(log_data.player_id)
            feedback = rag_agent.generate_practice_feedback(session_data, context)

            return {
                "success": True,
                "session_id": session_id,
                "mastered": mastered,
                "mastery_level": updated_progress['mastery_level'],
                "accuracy_rate": updated_progress['accuracy_rate'],
                "total_attempts": updated_progress['successful_attempts'],
                "feedback": feedback
            }

    except Exception as e:
        print(f"Error logging practice: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/practice/complete-sign")
async def complete_sign_mastery(
        data: SignMasteryUpdate,
        payload: dict = Depends(verify_token)
):
    """
    Mark a sign as mastered and trigger RAG recommendation for next sign
    """
    if payload.get("player_id") != data.player_id:
        raise HTTPException(status_code=403, detail="Unauthorized")

    try:
        with db_manager.get_connection() as conn:
            # Update mastery level to 5 (fully mastered)
            conn.execute("""
                UPDATE player_progress
                SET mastery_level = 5,
                    last_practiced = ?
                WHERE player_id = ? AND sign_id = ?
            """, (datetime.now(), data.player_id, data.sign_id))
            conn.commit()

        # Get next recommendation from RAG
        recommendations = rag_agent.recommend_next_signs(
            data.player_id,
            num_recommendations=1
        )

        return {
            "success": True,
            "mastery_confirmed": True,
            "next_recommendation": recommendations[0] if recommendations else None
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/practice/sign-details/{sign_id}")
async def get_sign_details(
        sign_id: int,
        player_id: int,
        payload: dict = Depends(verify_token)
):
    """
    Get detailed information about a specific sign including player's progress
    """
    if payload.get("player_id") != player_id:
        raise HTTPException(status_code=403, detail="Unauthorized")

    try:
        with db_manager.get_connection() as conn:
            # Get sign information
            sign = conn.execute("""
                SELECT * FROM signs WHERE sign_id = ?
            """, (sign_id,)).fetchone()

            if not sign:
                raise HTTPException(status_code=404, detail="Sign not found")

            # Get player's progress on this sign
            progress = conn.execute("""
                SELECT * FROM player_progress
                WHERE player_id = ? AND sign_id = ?
            """, (player_id, sign_id)).fetchone()

            # Get recent practice sessions
            recent_sessions = conn.execute("""
                SELECT * FROM practice_sessions
                WHERE player_id = ? AND sign_id = ?
                ORDER BY session_start DESC
                LIMIT 5
            """, (player_id, sign_id)).fetchall()

            return {
                "sign": dict(sign) if sign else None,
                "progress": dict(progress) if progress else None,
                "recent_sessions": [dict(s) for s in recent_sessions]
            }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/practice/learning-path/{player_id}")
async def get_learning_path(
        player_id: int,
        payload: dict = Depends(verify_token)
):
    """
    Get the complete learning path with current progress
    Uses RAG to generate personalized path
    """
    if payload.get("player_id") != player_id:
        raise HTTPException(status_code=403, detail="Unauthorized")

    try:
        # Get recommendations from RAG (next 5 signs)
        recommendations = rag_agent.recommend_next_signs(
            player_id,
            num_recommendations=5
        )

        # Get mastered signs
        with db_manager.get_connection() as conn:
            mastered = conn.execute("""
                SELECT s.sign_id, s.sign_name, s.category, 
                       p.mastery_level, p.accuracy_rate
                FROM signs s
                JOIN player_progress p ON s.sign_id = p.sign_id
                WHERE p.player_id = ? AND p.mastery_level >= 4
                ORDER BY p.last_practiced DESC
            """, (player_id,)).fetchall()

            # Get in-progress signs
            in_progress = conn.execute("""
                SELECT s.sign_id, s.sign_name, s.category,
                       p.mastery_level, p.accuracy_rate, p.attempts
                FROM signs s
                JOIN player_progress p ON s.sign_id = p.sign_id
                WHERE p.player_id = ? AND p.mastery_level < 4
                ORDER BY p.last_practiced DESC
            """, (player_id,)).fetchall()

        return {
            "mastered_signs": [dict(s) for s in mastered],
            "in_progress_signs": [dict(s) for s in in_progress],
            "recommended_next": recommendations,
            "total_mastered": len(mastered),
            "total_in_progress": len(in_progress)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== HELPER FUNCTIONS FOR DB_MANAGER ====================
# Add these methods to your SignLanguageDBManager class

def get_context_for_recommendation(self, player_id: int) -> dict:
    """
    Get comprehensive context for RAG recommendations
    """
    with self.get_connection() as conn:
        # Player profile
        profile = conn.execute("""
            SELECT * FROM players WHERE player_id = ?
        """, (player_id,)).fetchone()

        # Statistics
        stats = conn.execute("""
            SELECT 
                COUNT(CASE WHEN mastery_level >= 4 THEN 1 END) as mastered_count,
                COUNT(*) as total_attempts,
                AVG(accuracy_rate) as avg_accuracy,
                AVG(confidence_score) as avg_confidence
            FROM player_progress
            WHERE player_id = ?
        """, (player_id,)).fetchone()

        # Recent progress (last 10 signs practiced)
        recent_progress = conn.execute("""
            SELECT s.sign_id, s.sign_name, s.category, s.difficulty_level,
                   p.mastery_level, p.accuracy_rate, p.last_practiced
            FROM player_progress p
            JOIN signs s ON p.sign_id = s.sign_id
            WHERE p.player_id = ?
            ORDER BY p.last_practiced DESC
            LIMIT 10
        """, (player_id,)).fetchall()

        # Mastered signs
        mastered_signs = conn.execute("""
            SELECT s.sign_id, s.sign_name, s.category
            FROM player_progress p
            JOIN signs s ON p.sign_id = s.sign_id
            WHERE p.player_id = ? AND p.mastery_level >= 4
        """, (player_id,)).fetchall()

        # Struggling signs (low mastery after multiple attempts)
        struggling = conn.execute("""
            SELECT s.sign_id, s.sign_name, s.category,
                   p.mastery_level, p.accuracy_rate, p.attempts
            FROM player_progress p
            JOIN signs s ON p.sign_id = s.sign_id
            WHERE p.player_id = ? 
              AND p.attempts >= 3 
              AND p.mastery_level < 2
            ORDER BY p.accuracy_rate ASC
        """, (player_id,)).fetchall()

        return {
            'profile': dict(profile) if profile else {},
            'statistics': dict(stats) if stats else {},
            'recent_progress': [dict(r) for r in recent_progress],
            'mastered_signs': [dict(m) for m in mastered_signs],
            'struggling_signs': [dict(s) for s in struggling]
        }


def get_available_signs(self, player_id: int, difficulty_range: tuple = (1, 5)):
    """
    Get signs that haven't been mastered yet
    """
    import pandas as pd

    with self.get_connection() as conn:
        query = """
            SELECT s.*
            FROM signs s
            LEFT JOIN player_progress p ON s.sign_id = p.sign_id 
                AND p.player_id = ?
            WHERE (p.mastery_level IS NULL OR p.mastery_level < 4)
              AND s.difficulty_level BETWEEN ? AND ?
            ORDER BY s.difficulty_level, s.sign_id
        """
        result = conn.execute(query, (player_id, difficulty_range[0], difficulty_range[1]))
        return pd.DataFrame([dict(row) for row in result.fetchall()])


def save_recommendation(self, player_id: int, sign_id: int,
                        rec_type: str, reasoning: str, priority_score: float):
    """
    Save recommendation to database
    """
    with self.get_connection() as conn:
        conn.execute("""
            INSERT INTO therapy_recommendations (
                player_id, recommended_sign_id, recommendation_type,
                reasoning, priority_score, created_at, completed
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            player_id, sign_id, rec_type, reasoning,
            priority_score, datetime.now(), False
        ))
        conn.commit()

# ==================== RUN SERVER ====================
if __name__ == "__main__":
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

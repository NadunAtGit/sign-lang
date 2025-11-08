"""
Setup script for FastAPI backend
Creates folder structure and configuration files
"""

import os


def create_backend_structure():
    """Create backend folder structure"""

    folders = [
        'backend',
        'backend/api',
        'backend/api/routes',
        'backend/api/models',
        'backend/api/dependencies',
        'backend/core',
        'backend/services',
        'backend/middleware',
        'backend/tests',
    ]

    print("Creating backend structure...")
    for folder in folders:
        os.makedirs(folder, exist_ok=True)
        print(f"  ✓ {folder}/")

    # Create __init__.py files
    init_files = [
        'backend/__init__.py',
        'backend/api/__init__.py',
        'backend/api/routes/__init__.py',
        'backend/api/models/__init__.py',
        'backend/api/dependencies/__init__.py',
        'backend/core/__init__.py',
        'backend/services/__init__.py',
        'backend/middleware/__init__.py',
    ]

    for init_file in init_files:
        with open(init_file, 'w') as f:
            f.write('"""Backend package"""\n')
        print(f"  ✓ {init_file}")


def create_requirements():
    """Create requirements.txt for backend"""

    requirements = """# FastAPI Backend Requirements
fastapi==0.109.0
uvicorn[standard]==0.27.0
pydantic==2.5.3
pydantic-settings==2.1.0

# Authentication
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6

# Database
sqlalchemy==2.0.25
alembic==1.13.1

# CORS
python-cors==1.0.0

# Environment
python-dotenv==1.0.0

# Testing
pytest==7.4.4
pytest-asyncio==0.23.3
httpx==0.26.0

# Your existing requirements
opencv-python==4.8.1.78
mediapipe==0.10.9
tensorflow==2.15.0
numpy==1.24.3
pandas==2.1.4

# RAG System
langchain==0.1.0
langchain-groq==0.1.0
langchain-community==0.0.13
langchain-chroma==0.1.0
sentence-transformers==2.2.2
chromadb==0.4.22
"""

    with open('backend/requirements.txt', 'w') as f:
        f.write(requirements)

    print("  ✓ backend/requirements.txt")


def create_env_template():
    """Create .env template"""

    env_template = """# Backend Configuration

# API Settings
API_V1_STR=/api
PROJECT_NAME=Sign Language Learning API
VERSION=1.0.0

# Security
SECRET_KEY=change-this-to-a-random-secret-key-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# Database
DATABASE_URL=sqlite:///./data/database/sign_learning.db

# Groq API
GROQ_API_KEY=your_groq_api_key_here

# CORS Origins (comma-separated)
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Server
HOST=0.0.0.0
PORT=8000
RELOAD=True

# Logging
LOG_LEVEL=INFO
"""

    with open('backend/.env.template', 'w') as f:
        f.write(env_template)

    print("  ✓ backend/.env.template")


def create_config():
    """Create configuration file"""

    config = '''"""
Backend Configuration
"""

from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    """Application settings"""

    # API
    API_V1_STR: str = "/api"
    PROJECT_NAME: str = "Sign Language Learning API"
    VERSION: str = "1.0.0"

    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours

    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./data/database/sign_learning.db")

    # Groq
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = "llama-3.3-70b-versatile"

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",  # React
        "http://localhost:5173",  # Vite
        "http://localhost:8080",  # Vue
    ]

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    RELOAD: bool = True

    # Paths
    KNOWLEDGE_BASE_PATH: str = "rag_system/knowledge_base"
    UPLOADS_DIR: str = "data/uploads"

    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
'''

    with open('backend/core/config.py', 'w') as f:
        f.write(config)

    print("  ✓ backend/core/config.py")


def create_readme():
    """Create backend README"""

    readme = """# Sign Language Learning Backend

FastAPI backend for the AI-powered sign language learning game.

## Features

- 🔐 JWT Authentication
- 🎮 Real-time sign detection via WebSocket
- 🤖 RAG-powered personalized recommendations
- 📊 Progress tracking and analytics
- 🏆 Leaderboard system
- 📚 Sign library management

## Quick Start

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.template .env
# Edit .env with your settings
```

### 3. Run Server

```bash
# Development (with auto-reload)
python main.py

# Or using uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Access API

- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/docs (Swagger UI)
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user

### Game Session
- `POST /api/session/start/{player_id}` - Start session
- `POST /api/session/select-sign/{player_id}/{sign_id}` - Select sign
- `POST /api/session/end/{player_id}` - End session

### Real-time Detection
- `WS /ws/detect/{player_id}` - WebSocket for real-time detection
- `POST /api/detect/frame/{player_id}` - Upload frame for detection

### Recommendations
- `GET /api/recommendations/{player_id}` - Get RAG recommendations

### Progress & Analytics
- `GET /api/player/{player_id}/dashboard` - Player dashboard
- `GET /api/player/{player_id}/progress` - Progress history
- `GET /api/analytics/{player_id}` - Detailed analytics

### Signs Library
- `GET /api/signs` - Get all signs
- `GET /api/signs/{sign_id}` - Get specific sign
- `GET /api/signs/available/{player_id}` - Available signs for player

### Leaderboard
- `GET /api/leaderboard` - Top players

## Testing

```bash
# Run tests
pytest backend/tests/

# With coverage
pytest --cov=backend backend/tests/
```

## Project Structure

```
backend/
├── main.py              # FastAPI application
├── core/
│   └── config.py        # Configuration
├── api/
│   ├── routes/          # API route handlers
│   ├── models/          # Pydantic models
│   └── dependencies/    # Dependencies & auth
├── services/            # Business logic
├── middleware/          # Custom middleware
└── tests/              # Tests
```

## WebSocket Usage

```javascript
// JavaScript client example
const ws = new WebSocket('ws://localhost:8000/ws/detect/1');

ws.onopen = () => {
    // Send video frame
    const blob = canvas.toBlob((blob) => {
        blob.arrayBuffer().then(buffer => {
            ws.send(buffer);
        });
    }, 'image/jpeg');
};

ws.onmessage = (event) => {
    const result = JSON.parse(event.data);
    console.log('Detection result:', result);
};
```

## Authentication

All endpoints (except /auth/register and /auth/login) require JWT token:

```bash
# Get token
curl -X POST http://localhost:8000/api/auth/login \\
  -H "Content-Type: application/json" \\
  -d '{"username":"user","password":"pass"}'

# Use token
curl http://localhost:8000/api/player/1/dashboard \\
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## Deployment

### Docker

```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Production Server

```bash
# Using gunicorn with uvicorn workers
gunicorn main:app \\
  --workers 4 \\
  --worker-class uvicorn.workers.UvicornWorker \\
  --bind 0.0.0.0:8000
```

## Environment Variables

See `.env.template` for all configuration options.

## License

MIT
"""

    with open('backend/README.md', 'w', encoding='utf-8') as f:
        f.write(readme)

    print("  ✓ backend/README.md")


def create_test_client():
    """Create test client example"""

    test_client = '''"""
Example API client for testing
"""

import requests
import json

class APIClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.token = None

    def register(self, username, email, password, age, disability_type):
        """Register new user"""
        response = requests.post(
            f"{self.base_url}/api/auth/register",
            json={
                "username": username,
                "email": email,
                "password": password,
                "age": age,
                "disability_type": disability_type
            }
        )
        if response.status_code == 200:
            data = response.json()
            self.token = data['access_token']
            return data
        else:
            raise Exception(f"Registration failed: {response.text}")

    def login(self, username, password):
        """Login user"""
        response = requests.post(
            f"{self.base_url}/api/auth/login",
            json={"username": username, "password": password}
        )
        if response.status_code == 200:
            data = response.json()
            self.token = data['access_token']
            return data
        else:
            raise Exception(f"Login failed: {response.text}")

    def get_headers(self):
        """Get auth headers"""
        if not self.token:
            raise Exception("Not authenticated. Please login first.")
        return {"Authorization": f"Bearer {self.token}"}

    def get_dashboard(self, player_id):
        """Get player dashboard"""
        response = requests.get(
            f"{self.base_url}/api/player/{player_id}/dashboard",
            headers=self.get_headers()
        )
        return response.json()

    def start_session(self, player_id):
        """Start game session"""
        response = requests.post(
            f"{self.base_url}/api/session/start/{player_id}",
            headers=self.get_headers()
        )
        return response.json()

    def get_recommendations(self, player_id, num=3):
        """Get RAG recommendations"""
        response = requests.get(
            f"{self.base_url}/api/recommendations/{player_id}",
            params={"num_recommendations": num},
            headers=self.get_headers()
        )
        return response.json()

# Example usage
if __name__ == "__main__":
    client = APIClient()

    # Register
    print("Registering user...")
    user = client.register(
        username="test_user",
        email="test@example.com",
        password="password123",
        age=8,
        disability_type="hearing_impairment"
    )
    print(f"Registered! Player ID: {user['player_id']}")

    # Get dashboard
    print("\\nGetting dashboard...")
    dashboard = client.get_dashboard(user['player_id'])
    print(f"Signs mastered: {dashboard['signs_mastered']}")

    # Start session
    print("\\nStarting session...")
    session = client.start_session(user['player_id'])
    print(f"Recommended signs: {len(session['recommended_signs'])}")

    # Get recommendations
    print("\\nGetting RAG recommendations...")
    recs = client.get_recommendations(user['player_id'])
    for i, rec in enumerate(recs['recommendations'], 1):
        print(f"\\n{i}. {rec['sign_name']}")
        print(f"   Reasoning: {rec['therapeutic_reasoning']}")
'''

    with open('backend/test_client.py', 'w') as f:
        f.write(test_client)

    print("  ✓ backend/test_client.py")


def main():
    """Main setup"""
    print("\n" + "🚀 FASTAPI BACKEND SETUP 🚀".center(60))
    print("=" * 60 + "\n")

    create_backend_structure()
    print()
    create_requirements()
    create_env_template()
    create_config()
    create_readme()
    create_test_client()

    print("\n" + "=" * 60)
    print("✅ BACKEND STRUCTURE CREATED!")
    print("=" * 60)

    print("\n📝 Next steps:")
    print("  1. cd backend")
    print("  2. pip install -r requirements.txt")
    print("  3. cp .env.template .env")
    print("  4. Edit .env with your settings")
    print("  5. python main.py")
    print("  6. Open http://localhost:8000/docs")

    print("\n💡 Tips:")
    print("  • Use /docs for interactive API testing")
    print("  • WebSocket endpoint: ws://localhost:8000/ws/detect/{player_id}")
    print("  • All endpoints require JWT token (except auth)")


if __name__ == "__main__":
    main()
# Sign Language Learning Backend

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
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"user","password":"pass"}'

# Use token
curl http://localhost:8000/api/player/1/dashboard \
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
gunicorn main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

## Environment Variables

See `.env.template` for all configuration options.

## License

MIT

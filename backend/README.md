# Schess Backend - Chess Training Application

A comprehensive Django-based chess training application with Stockfish integration and AI coaching powered by Llama 3.2.

## Features

- **Puzzle Training**: Rating-based puzzle system with themes and difficulty levels
- **Game Analysis**: Full game analysis with Stockfish engine
- **Opening Trainer**: Personal repertoire management and training
- **AI Coaching**: Context-aware coaching using Llama 3.2 via Ollama
- **Real-time Analysis**: WebSocket support for live position analysis
- **Progress Tracking**: Comprehensive statistics and achievement system

## Tech Stack

- **Backend**: Django 4.2, Django REST Framework
- **Database**: PostgreSQL
- **Cache/Queue**: Redis
- **Task Queue**: Celery
- **WebSockets**: Django Channels
- **Chess Engine**: Stockfish
- **AI**: Ollama (Llama 3.2 3B)
- **Containerization**: Docker & Docker Compose

## Setup

### Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)
- Stockfish chess engine
- Ollama with Llama 3.2 model

### Quick Start with Docker

1. Clone the repository:
```bash
cd backend
```

2. Create environment file:
```bash
cp .env.example .env
# Edit .env with your configurations
```

3. Start services with Docker Compose:
```bash
docker-compose up -d
```

4. Pull Ollama model (first time only):
```bash
docker exec -it schess_ollama ollama pull llama3.2:3b
```

5. Create superuser:
```bash
docker-compose exec backend python manage.py createsuperuser
```

6. Access the application:
- API: http://localhost:8000/api/v1/
- Admin: http://localhost:8000/admin/

### Local Development Setup

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Setup environment:
```bash
cp .env.example .env
# Edit .env with your local configurations
```

4. Run migrations:
```bash
python manage.py migrate
```

5. Create superuser:
```bash
python manage.py createsuperuser
```

6. Start development server:
```bash
python manage.py runserver
```

7. Start Celery worker (in another terminal):
```bash
celery -A config worker -l info
```

8. Start Celery beat (in another terminal):
```bash
celery -A config beat -l info
```

## API Documentation

### Authentication

- **Register**: `POST /api/v1/users/users/`
- **Login**: `POST /api/v1/users/auth/login/`
- **Refresh Token**: `POST /api/v1/users/auth/refresh/`

### Puzzles

- **Get Recommended Puzzles**: `GET /api/v1/puzzles/recommended/?count=10&theme=tactics`
- **Get Puzzle by Theme**: `GET /api/v1/puzzles/by_theme/?theme=tactics&count=10`
- **Submit Attempt**: `POST /api/v1/puzzles/attempts/`
- **Get Statistics**: `GET /api/v1/puzzles/attempts/statistics/`

### Games

- **Upload Game**: `POST /api/v1/games/upload/`
- **List Games**: `GET /api/v1/games/`
- **Get Game Details**: `GET /api/v1/games/{id}/`
- **Request Analysis**: `POST /api/v1/games/{id}/request_analysis/`
- **Get Analysis**: `GET /api/v1/games/{id}/analysis/`

### Analysis

- **Analyze Position**: `POST /api/v1/analysis/analyze/`
- **Evaluate Move**: `POST /api/v1/analysis/evaluate-move/`
- **Start AI Coaching**: `POST /api/v1/analysis/coaching/`

### Openings

- **List Openings**: `GET /api/v1/openings/`
- **Get Opening Details**: `GET /api/v1/openings/{id}/`
- **Get Popular Openings**: `GET /api/v1/openings/popular/`
- **User Repertoire**: `GET /api/v1/openings/repertoire/`
- **Add to Repertoire**: `POST /api/v1/openings/repertoire/`

### User Profile

- **Get Profile**: `GET /api/v1/users/users/me/`
- **Update Profile**: `PATCH /api/v1/users/users/update_profile/`
- **Get Statistics**: `GET /api/v1/users/statistics/my_stats/`
- **Get Preferences**: `GET /api/v1/users/preferences/my_preferences/`
- **Update Preferences**: `PATCH /api/v1/users/preferences/my_preferences/`

## WebSocket Endpoints

### Real-time Analysis
```javascript
ws://localhost:8000/ws/analysis/

// Send message
{
    "action": "analyze_position",
    "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
    "depth": 20
}

// Receive response
{
    "type": "analysis_complete",
    "fen": "...",
    "result": {
        "evaluation": 0.2,
        "best_move": "e2e4",
        "top_moves": [...]
    }
}
```

### Game Analysis Progress
```javascript
ws://localhost:8000/ws/game/{game_id}/analysis/
```

## Database Models

### Users App
- `User`: Custom user model with chess ratings
- `UserStatistics`: Daily stats, streaks, rating history
- `UserPreferences`: Training preferences
- `Achievement`: Achievement definitions
- `UserAchievement`: User-earned achievements

### Puzzles App
- `Puzzle`: Chess puzzles with FEN, rating, themes
- `PuzzleAttempt`: User puzzle attempts with ratings
- `PuzzleSession`: Training sessions
- `PuzzleCollection`: User-created collections
- `PuzzleReport`: Report problematic puzzles

### Games App
- `Game`: Chess games with PGN
- `GameMove`: Individual moves with analysis
- `GameAnalysis`: Overall game analysis
- `GameReview`: User game reviews

### Openings App
- `Opening`: Opening definitions with ECO codes
- `OpeningVariation`: Specific variations
- `UserRepertoire`: Personal opening repertoire
- `OpeningTrainingSession`: Training sessions
- `OpeningPosition`: Critical positions for training

### Analysis App
- `PositionAnalysis`: Cached position analyses
- `AnalysisRequest`: Async analysis requests
- `AICoachingSession`: AI coaching conversations
- `AICoachingPrompt`: Reusable AI prompts

## Configuration

### Environment Variables

See `.env.example` for all available configuration options:

- **Django Settings**: DEBUG, SECRET_KEY, ALLOWED_HOSTS
- **Database**: PostgreSQL connection settings
- **Redis**: Celery broker and channels backend
- **Stockfish**: Engine path and analysis parameters
- **Ollama**: Base URL, model name, timeout

### Stockfish Configuration

Default settings in `settings.py`:
- `STOCKFISH_PATH`: Path to Stockfish binary
- `STOCKFISH_DEPTH`: Analysis depth (default: 20)
- `STOCKFISH_TIME`: Time limit for analysis (default: 1.0s)

### Ollama Configuration

- `OLLAMA_BASE_URL`: Ollama API URL
- `OLLAMA_MODEL`: Model name (default: llama3.2:3b)
- `OLLAMA_TIMEOUT`: Request timeout

## Testing

Run tests:
```bash
python manage.py test
```

With coverage:
```bash
pytest --cov=apps
```

## Deployment

### Production Checklist

1. Set `DEBUG=False` in environment
2. Change `SECRET_KEY` to a secure random value
3. Configure `ALLOWED_HOSTS` with your domain
4. Setup proper PostgreSQL credentials
5. Configure CORS for your frontend domain
6. Use a production WSGI server (gunicorn)
7. Setup Nginx as reverse proxy
8. Configure SSL/TLS certificates
9. Setup monitoring and logging
10. Configure backups for database

### Docker Production

```bash
docker-compose -f docker-compose.prod.yml up -d
```

## Project Structure

```
backend/
├── apps/
│   ├── analysis/       # Position analysis and AI coaching
│   ├── games/          # Game management and analysis
│   ├── openings/       # Opening trainer
│   ├── puzzles/        # Puzzle system
│   └── users/          # User management
├── config/             # Django settings and configuration
├── logs/              # Application logs
├── media/             # User uploads
├── staticfiles/       # Collected static files
├── Dockerfile
├── docker-compose.yml
├── manage.py
└── requirements.txt
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a pull request

## License

[Your License Here]

## Support

For issues and questions:
- GitHub Issues: [Your Repo Issues]
- Email: [Your Email]

## Acknowledgments

- Stockfish chess engine
- Ollama and Llama models
- Django and DRF communities

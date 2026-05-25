# Schess Backend - Getting Started Guide

## Quick Start

### Option 1: Docker (Recommended)

1. **Navigate to backend directory**:
```bash
cd backend
```

2. **Run the setup script**:
```bash
./setup.sh
```

This will:
- Create `.env` file from template
- Start all Docker services (PostgreSQL, Redis, Ollama, Django, Celery)
- Pull Llama 3.2 model
- Run database migrations
- Create superuser account
- Collect static files

3. **Access the application**:
- API: http://localhost:8000/api/v1/
- Admin: http://localhost:8000/admin/

### Option 2: Manual Setup

1. **Create and activate virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Setup PostgreSQL database** (requires PostgreSQL installed):
```bash
sudo -u postgres psql
CREATE DATABASE schess;
CREATE USER schess_user WITH PASSWORD 'schess_password';
GRANT ALL PRIVILEGES ON DATABASE schess TO schess_user;
\q
```

4. **Install and start Redis** (requires Redis installed):
```bash
redis-server
```

5. **Install and run Ollama** (requires Ollama installed):
```bash
ollama pull llama3.2:3b
ollama serve
```

6. **Configure environment**:
```bash
cp .env.example .env
# Edit .env with your local settings
```

7. **Run migrations**:
```bash
python manage.py migrate
```

8. **Create superuser**:
```bash
python manage.py createsuperuser
```

9. **Create sample data** (optional):
```bash
python manage.py create_sample_data
```

10. **Start development server**:
```bash
python manage.py runserver
```

11. **In separate terminals, start Celery**:
```bash
# Terminal 2: Celery worker
celery -A config worker -l info

# Terminal 3: Celery beat
celery -A config beat -l info
```

## Testing the Setup

### 1. Test API Health

```bash
curl http://localhost:8000/api/v1/users/users/
# Should return 401 (not authenticated)
```

### 2. Create a User

```bash
curl -X POST http://localhost:8000/api/v1/users/users/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "player1",
    "email": "player1@example.com",
    "password": "SecurePass123",
    "password_confirm": "SecurePass123"
  }'
```

### 3. Login and Get Token

```bash
curl -X POST http://localhost:8000/api/v1/users/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "player1",
    "password": "SecurePass123"
  }'
```

Save the `access` token from the response.

### 4. Test Authenticated Endpoint

```bash
curl http://localhost:8000/api/v1/users/users/me/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN_HERE"
```

### 5. Test Position Analysis

```bash
curl -X POST http://localhost:8000/api/v1/analysis/analyze/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
    "depth": 15,
    "include_ai_coaching": true
  }'
```

### 6. Test WebSocket Connection (using wscat)

```bash
# Install wscat if needed: npm install -g wscat

# Connect to WebSocket
wscat -c "ws://localhost:8000/ws/analysis/" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN_HERE"

# Send message
{"action": "analyze_position", "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1", "depth": 15}
```

## Using Make Commands

The project includes a Makefile for common tasks:

```bash
# View all available commands
make help

# Install dependencies
make install

# Run migrations
make migrate

# Start development server
make run

# Run tests
make test

# Run tests with coverage
make test-cov

# Format code
make format

# Start Docker services
make docker-up

# Stop Docker services
make docker-down

# View logs
make docker-logs

# Create sample data
make sample-data
```

## Common Issues and Solutions

### Issue: Stockfish not found

**Solution**: Install Stockfish
```bash
# Ubuntu/Debian
sudo apt-get install stockfish

# macOS
brew install stockfish

# Or update STOCKFISH_PATH in .env to point to your stockfish binary
```

### Issue: Ollama connection failed

**Solution**: Ensure Ollama is running
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Start Ollama (if not using Docker)
ollama serve

# Verify model is installed
ollama list
```

### Issue: Database connection error

**Solution**: Check PostgreSQL is running
```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Start PostgreSQL
sudo systemctl start postgresql

# Or use Docker
docker-compose up db
```

### Issue: Redis connection error

**Solution**: Check Redis is running
```bash
# Check Redis
redis-cli ping

# Start Redis
redis-server

# Or use Docker
docker-compose up redis
```

## Next Steps

1. **Access Admin Panel**: http://localhost:8000/admin/
   - Login with your superuser credentials
   - Add some test puzzles, openings, achievements

2. **Import Puzzles**: Create a management command to import puzzles from Lichess database

3. **Test API Endpoints**: Use Postman or curl to test all endpoints

4. **Setup Frontend**: Connect your frontend application to the backend

5. **Configure Production Settings**: Update settings for production deployment

## Development Workflow

1. Create feature branch
2. Make changes
3. Run tests: `make test`
4. Format code: `make format`
5. Commit and push
6. Create pull request

## API Documentation

Interactive API documentation is available at:
- Swagger UI: http://localhost:8000/api/schema/swagger-ui/
- ReDoc: http://localhost:8000/api/schema/redoc/

## Monitoring

- View Celery tasks in admin: http://localhost:8000/admin/django_celery_results/
- View scheduled tasks: http://localhost:8000/admin/django_celery_beat/
- Check logs: `docker-compose logs -f` or `tail -f logs/debug.log`

## Support

For issues or questions:
- Check the README.md
- Review the code documentation
- Create an issue in the repository

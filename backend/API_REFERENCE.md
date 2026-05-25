# Schess API - Complete Endpoint Reference

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication

All authenticated endpoints require a JWT token in the Authorization header:
```
Authorization: Bearer <your_access_token>
```

### Auth Endpoints

#### Register User
```http
POST /users/users/
```
**Request Body:**
```json
{
  "username": "player1",
  "email": "player1@example.com",
  "password": "SecurePass123",
  "password_confirm": "SecurePass123",
  "country": "US"
}
```

#### Login
```http
POST /users/auth/login/
```
**Request Body:**
```json
{
  "username": "player1",
  "password": "SecurePass123"
}
```
**Response:**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

#### Refresh Token
```http
POST /users/auth/refresh/
```
**Request Body:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

---

## User Profile

#### Get Current User Profile
```http
GET /users/users/me/
```
**Response:**
```json
{
  "id": 1,
  "username": "player1",
  "email": "player1@example.com",
  "puzzle_rating": 1200,
  "tactics_rating": 1200,
  "puzzles_solved": 0,
  "puzzles_attempted": 0,
  "accuracy": 0,
  "total_study_time": 0,
  "statistics": {...},
  "preferences": {...},
  "achievements": []
}
```

#### Update Profile
```http
PATCH /users/users/update_profile/
```
**Request Body:**
```json
{
  "bio": "Chess enthusiast",
  "preferred_time_control": "blitz"
}
```

#### Get Statistics
```http
GET /users/statistics/my_stats/
```

#### Get/Update Preferences
```http
GET /users/preferences/my_preferences/
PATCH /users/preferences/my_preferences/
```
**Request Body (PATCH):**
```json
{
  "daily_goal_puzzles": 20,
  "enable_ai_coaching": true,
  "preferred_themes": ["tactics", "endgame"]
}
```

---

## Puzzles

#### Get Recommended Puzzles
```http
GET /puzzles/recommended/?count=10&theme=tactics
```
**Query Parameters:**
- `count` (optional): Number of puzzles (default: 10)
- `theme` (optional): Filter by theme

**Response:**
```json
[
  {
    "id": 1,
    "puzzle_id": "abc123",
    "fen": "r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4",
    "moves": "f3e5 c6e5",
    "rating": 1200,
    "themes": ["tactics", "fork"],
    "difficulty_label": "Beginner"
  }
]
```

#### Get Puzzles by Theme
```http
GET /puzzles/by_theme/?theme=tactics&count=10&difficulty=beginner
```

#### Submit Puzzle Attempt
```http
POST /puzzles/attempts/
```
**Request Body:**
```json
{
  "puzzle": 1,
  "solved": true,
  "time_spent": 45,
  "moves_made": ["f3e5", "c6e5"],
  "hints_used": 0,
  "gave_up": false
}
```

**Response:**
```json
{
  "id": 1,
  "puzzle": 1,
  "solved": true,
  "time_spent": 45,
  "rating_before": 1200,
  "rating_after": 1210,
  "rating_change": 10,
  "ai_feedback": "Great job! You found the fork...",
  "attempted_at": "2024-01-07T10:30:00Z"
}
```

#### Get Puzzle Statistics
```http
GET /puzzles/attempts/statistics/?theme=tactics
```

#### Create Puzzle Session
```http
POST /puzzles/sessions/
```
**Request Body:**
```json
{
  "session_type": "themed",
  "target_theme": "tactics",
  "target_rating_range": {"min": 1000, "max": 1400}
}
```

#### Manage Puzzle Collections
```http
GET /puzzles/collections/          # List collections
POST /puzzles/collections/         # Create collection
GET /puzzles/collections/{id}/     # Get collection details
POST /puzzles/collections/{id}/add_puzzle/
POST /puzzles/collections/{id}/remove_puzzle/
```

---

## Games

#### Upload Game
```http
POST /games/upload/
```
**Request Body:**
```json
{
  "pgn": "[Event \"Casual Game\"]\n[White \"Player1\"]\n[Black \"Player2\"]...",
  "source": "upload"
}
```

#### List Games
```http
GET /games/
```

#### Get Game Details
```http
GET /games/{id}/
```
**Response includes moves and analysis if available**

#### Request Game Analysis
```http
POST /games/{id}/request_analysis/
```
**Response:**
```json
{
  "message": "Analysis queued",
  "task_id": "abc-123-def"
}
```

#### Get Game Analysis
```http
GET /games/{id}/analysis/
```
**Response:**
```json
{
  "white_accuracy": 25.5,
  "black_accuracy": 42.3,
  "white_best_moves": 10,
  "white_mistakes": 3,
  "white_blunders": 1,
  "critical_moments": [12, 18, 24],
  "ai_summary": "This was a well-played game..."
}
```

#### Create Game Review
```http
POST /games/reviews/
```
**Request Body:**
```json
{
  "game": 1,
  "rating": 4,
  "notes": "Interesting middlegame",
  "bookmarked_positions": [15, 20, 25],
  "tags": ["instructive", "tactical"],
  "marked_for_practice": true
}
```

---

## Openings

#### List Openings
```http
GET /openings/?eco_code=C50&difficulty=beginner
```
**Query Parameters:**
- `eco_code`: Filter by ECO code
- `color`: white/black/both
- `style`: aggressive/solid/positional/tactical/gambit
- `difficulty`: beginner/intermediate/advanced/expert

#### Get Opening Details
```http
GET /openings/{id}/
```
**Response includes variations and positions**

#### Get Popular Openings
```http
GET /openings/popular/
```

#### User Repertoire

```http
GET /openings/repertoire/                    # List repertoire
GET /openings/repertoire/by_color/?color=white
POST /openings/repertoire/                   # Add to repertoire
```

**Create Repertoire Entry:**
```json
{
  "opening": 1,
  "color": "white",
  "priority": "primary",
  "notes": "My main weapon against 1.e4"
}
```

#### Opening Training Sessions
```http
POST /openings/training/
```
**Request Body:**
```json
{
  "repertoire": 1,
  "session_type": "memorization"
}
```

---

## Analysis

#### Analyze Position (Immediate)
```http
POST /analysis/analyze/
```
**Request Body:**
```json
{
  "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
  "depth": 20,
  "include_ai_coaching": true
}
```

**Response:**
```json
{
  "id": 1,
  "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
  "evaluation": 0.2,
  "mate_in": null,
  "best_move": "e2e4",
  "best_move_san": "e4",
  "depth": 20,
  "top_moves": [
    {
      "move": "e2e4",
      "move_san": "e4",
      "evaluation": 0.2,
      "pv": ["e2e4", "e7e5", "g1f3"]
    }
  ],
  "phase": "opening",
  "ai_explanation": "This is the starting position..."
}
```

#### Evaluate Move
```http
POST /analysis/evaluate-move/
```
**Request Body:**
```json
{
  "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
  "move": "e2e4",
  "include_ai_coaching": true
}
```

**Response:**
```json
{
  "move": "e2e4",
  "move_san": "e4",
  "evaluation_before": 0.2,
  "evaluation_after": 0.2,
  "best_move": "e2e4",
  "best_move_san": "e4",
  "cp_loss": 0,
  "classification": "best",
  "ai_feedback": "Excellent move! e4 controls the center..."
}
```

#### Create Analysis Request (Async)
```http
POST /analysis/requests/
```
**Request Body:**
```json
{
  "request_type": "position",
  "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
  "depth": 25,
  "include_ai_coaching": true
}
```

#### AI Coaching Sessions
```http
GET /analysis/coaching/          # List sessions
POST /analysis/coaching/         # Create session
POST /analysis/coaching/{id}/send_message/
```

**Send Message:**
```json
{
  "message": "Can you explain why Nf3 is better than Nc3 here?"
}
```

**Response:**
```json
{
  "response": "Nf3 is preferred because..."
}
```

---

## WebSocket Endpoints

### Real-time Position Analysis
```
ws://localhost:8000/ws/analysis/
```

**Send:**
```json
{
  "action": "analyze_position",
  "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
  "depth": 20
}
```

**Receive:**
```json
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
```
ws://localhost:8000/ws/game/{game_id}/analysis/
```

---

## Error Responses

All error responses follow this format:

```json
{
  "error": true,
  "message": "Error description",
  "status_code": 400,
  "detail": "Detailed error information"
}
```

### Common Status Codes

- `200 OK`: Successful request
- `201 Created`: Resource created
- `400 Bad Request`: Invalid request data
- `401 Unauthorized`: Authentication required
- `403 Forbidden`: Permission denied
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

---

## Rate Limiting

- Standard endpoints: 100 requests per minute
- Analysis endpoints: 20 requests per minute
- WebSocket: 50 messages per minute

---

## Pagination

List endpoints support pagination:

```
GET /puzzles/?page=2&page_size=20
```

Response includes pagination metadata:
```json
{
  "pagination": {
    "count": 100,
    "page": 2,
    "page_size": 20,
    "total_pages": 5,
    "next": "http://localhost:8000/api/v1/puzzles/?page=3",
    "previous": "http://localhost:8000/api/v1/puzzles/?page=1"
  },
  "results": [...]
}
```

---

## Testing with cURL

Complete example workflow:

```bash
# 1. Register
curl -X POST http://localhost:8000/api/v1/users/users/ \
  -H "Content-Type: application/json" \
  -d '{"username": "player1", "email": "player1@example.com", "password": "SecurePass123", "password_confirm": "SecurePass123"}'

# 2. Login
TOKEN=$(curl -X POST http://localhost:8000/api/v1/users/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "player1", "password": "SecurePass123"}' | jq -r '.access')

# 3. Get profile
curl http://localhost:8000/api/v1/users/users/me/ \
  -H "Authorization: Bearer $TOKEN"

# 4. Get puzzles
curl http://localhost:8000/api/v1/puzzles/recommended/?count=5 \
  -H "Authorization: Bearer $TOKEN"

# 5. Analyze position
curl -X POST http://localhost:8000/api/v1/analysis/analyze/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1", "depth": 15}'
```

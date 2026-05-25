# Puzzle System API Documentation

## Overview

The Schess puzzle system provides intelligent puzzle recommendations based on user performance, themes, and spaced repetition algorithms.

## API Endpoints

### 1. Get Recommended Puzzles

**Endpoint:** `GET /api/v1/puzzles/puzzles/recommended/`

**Description:** Get personalized puzzle recommendations based on user rating, theme performance, and spaced repetition.

**Authentication:** Required (JWT)

**Query Parameters:**
- `count` (integer, optional): Number of puzzles to return (default: 10)
- `theme` (string, optional): Filter by specific theme (e.g., "fork", "pin", "mate")

**Response:**
```json
[
  {
    "id": 1,
    "puzzle_id": "00001",
    "fen": "r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4",
    "moves": "f3e5 c6e5 d1f3 e5c6 f3f7",
    "rating": 1850,
    "rating_deviation": 75,
    "popularity": 95,
    "nb_plays": 10234,
    "themes": ["fork", "queen", "mate"],
    "game_url": "https://lichess.org/abcd1234",
    "opening_family": "Italian Game",
    "opening_variation": "Two Knights Defense",
    "difficulty_label": "Advanced"
  }
]
```

**Algorithm Details:**
- Selects puzzles within ±200 rating points of user's puzzle rating
- Excludes puzzles solved in the last 30 days
- Includes failed puzzles based on spaced repetition (1d, 3d, 7d, 14d, 30d intervals)
- Prioritizes themes where user has lower accuracy
- Orders by theme match, popularity, and randomization for variety

---

### 2. Get Puzzles by Theme

**Endpoint:** `GET /api/v1/puzzles/puzzles/by_theme/`

**Description:** Get puzzles filtered by a specific chess theme.

**Authentication:** Required (JWT)

**Query Parameters:**
- `theme` (string, **required**): Theme to filter by
- `count` (integer, optional): Number of puzzles (default: 10)
- `difficulty` (string, optional): Difficulty level - `beginner`, `intermediate`, `advanced`, `expert`

**Response:** Same as recommended endpoint

**Example:**
```
GET /api/v1/puzzles/puzzles/by_theme/?theme=fork&count=5&difficulty=intermediate
```

---

### 3. Submit Puzzle Attempt

**Endpoint:** `POST /api/v1/puzzles/attempts/`

**Description:** Submit a puzzle attempt and update user rating.

**Authentication:** Required (JWT)

**Request Body:**
```json
{
  "puzzle": 1,
  "solved": true,
  "time_spent": 45,
  "moves_made": ["f3e5", "c6e5", "d1f3"],
  "hints_used": 0,
  "gave_up": false
}
```

**Response:**
```json
{
  "id": 123,
  "puzzle": 1,
  "puzzle_data": {
    "id": 1,
    "puzzle_id": "00001",
    "fen": "...",
    "rating": 1850,
    ...
  },
  "solved": true,
  "time_spent": 45,
  "moves_made": ["f3e5", "c6e5", "d1f3"],
  "rating_before": 1720,
  "rating_after": 1733,
  "rating_change": 13,
  "hints_used": 0,
  "gave_up": false,
  "ai_feedback": null,
  "key_mistakes": [],
  "attempted_at": "2024-01-15T10:30:00Z"
}
```

**Rating Calculation:**
- Uses ELO-like system with K-factor of 32
- Expected score = 1 / (1 + 10^((puzzle_rating - user_rating) / 400))
- Rating change = K * (actual - expected)
- Actual = 1.0 if solved, 0.0 if failed

---

### 4. Get User Puzzle Attempts

**Endpoint:** `GET /api/v1/puzzles/attempts/`

**Description:** Get user's puzzle attempt history.

**Authentication:** Required (JWT)

**Response:** Array of puzzle attempts (same format as submit response)

---

### 5. Get Puzzle Statistics

**Endpoint:** `GET /api/v1/users/statistics/`

**Description:** Get comprehensive user statistics including puzzle performance.

**Authentication:** Required (JWT)

**Response:**
```json
{
  "total_attempts": 150,
  "solved": 120,
  "accuracy": 80.0,
  "average_rating": 1750,
  "average_time": 38.5,
  "rating_gained": 120,
  "theme_stats": {
    "fork": {
      "total": 20,
      "solved": 18,
      "accuracy": 90.0
    },
    "pin": {
      "total": 15,
      "solved": 10,
      "accuracy": 66.67
    }
  },
  "rating_history": [
    {
      "rating": 1720,
      "timestamp": "2024-01-15T10:00:00Z"
    }
  ]
}
```

---

## Puzzle Themes

Common chess puzzle themes include:

**Tactical Patterns:**
- `fork` - Attack two or more pieces simultaneously
- `pin` - Restrict piece movement
- `skewer` - Force valuable piece to move, exposing lesser piece
- `discoveredAttack` - Move reveals attack from another piece
- `doubleCheck` - Two pieces give check simultaneously
- `removal` - Remove defending piece
- `deflection` - Lure piece away from defense
- `decoy` - Attract piece to disadvantageous square

**Checkmate Patterns:**
- `mate` - Deliver checkmate
- `mateIn1` - Checkmate in one move
- `mateIn2` - Checkmate in two moves
- `backRankMate` - Checkmate on back rank
- `smotheredMate` - Knight delivers mate with king blocked by own pieces

**Endgame Patterns:**
- `endgame` - Endgame position
- `promotion` - Pawn promotion is key
- `underPromotion` - Promote to piece other than queen

**Strategic Themes:**
- `advantage` - Gain material or positional advantage
- `crushing` - Overwhelming advantage
- `sacrifice` - Give up material for advantage
- `clearance` - Clear square or line
- `interference` - Block opponent's piece

---

## Recommendation Algorithm

### Phase 1: Base Filtering
1. Exclude puzzles solved in last 30 days
2. Filter by rating range (user_rating ± 200)
3. Apply optional theme filter

### Phase 2: Spaced Repetition
- Include failed puzzles based on interval:
  - 1st attempt failure: Review after 1 day
  - 2nd attempt failure: Review after 3 days
  - 3rd attempt failure: Review after 7 days
  - 4th attempt failure: Review after 14 days
  - 5th+ attempt failure: Review after 30 days

### Phase 3: Theme Weighting
- Calculate user accuracy per theme
- Assign weights: `weight = 2.0 - accuracy`
- Prioritize themes with lower accuracy (weak areas)
- Default weight 1.5 for new/untried themes

### Phase 4: Priority Scoring
- Rating proximity: Higher score for ±100 range
- Theme match: Boost score for weak themes
- Popularity: Secondary ordering factor

### Phase 5: Selection
- Combine spaced repetition puzzles (33%)
- Add fresh puzzles (67%)
- Shuffle and return requested count

---

## Error Responses

### 400 Bad Request
```json
{
  "error": "Theme parameter is required"
}
```

### 401 Unauthorized
```json
{
  "detail": "Authentication credentials were not provided."
}
```

### 404 Not Found
```json
{
  "detail": "Puzzle not found"
}
```

---

## Rate Limiting

- **Recommended puzzles:** 60 requests per minute
- **Submit attempt:** 120 requests per minute
- **Statistics:** 30 requests per minute

---

## Best Practices

### Frontend Integration
1. Fetch puzzles in batches of 5-10
2. Cache puzzles locally to reduce API calls
3. Submit attempts immediately after completion
4. Refresh user statistics after every 5 attempts

### Performance Optimization
1. Use pagination for large result sets
2. Filter by theme when possible (reduces database load)
3. Cache popular puzzles on CDN
4. Implement client-side puzzle validation

### User Experience
1. Show difficulty label alongside rating
2. Display theme tags for learning
3. Provide hints sparingly (affects rating less)
4. Show progress after each attempt (rating change)
5. Celebrate milestones (100 solved, 50-day streak)

---

## Example Flutter Integration

```dart
// Fetch recommended puzzles
Future<List<Puzzle>> fetchRecommendedPuzzles() async {
  final response = await apiService.getRecommendedPuzzles(count: 10);
  return response.map((json) => Puzzle.fromJson(json)).toList();
}

// Submit puzzle attempt
Future<void> submitAttempt(int puzzleId, bool solved, int timeSpent, List<String> moves) async {
  await apiService.submitPuzzleAttempt(
    puzzleId: puzzleId,
    solved: solved,
    timeSpent: timeSpent,
    movesMade: moves,
    hintsUsed: 0,
    gaveUp: false,
  );
  
  // Refresh user rating
  await ref.read(authProvider.notifier).refreshUser();
}
```

---

## Database Schema

### Puzzle Model
```python
class Puzzle(models.Model):
    puzzle_id = CharField(max_length=20, unique=True)
    fen = CharField(max_length=100)
    moves = CharField(max_length=200)  # Space-separated UCI
    rating = IntegerField(800-3000)
    rating_deviation = IntegerField(default=75)
    popularity = IntegerField(default=0)
    nb_plays = IntegerField(default=0)
    themes = JSONField(default=list)  # Array of theme strings
    game_url = URLField(blank=True)
    opening_family = CharField(max_length=100)
    opening_variation = CharField(max_length=100)
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
```

### PuzzleAttempt Model
```python
class PuzzleAttempt(models.Model):
    user = ForeignKey(User)
    puzzle = ForeignKey(Puzzle)
    solved = BooleanField()
    time_spent = IntegerField()  # Seconds
    moves_made = JSONField(default=list)  # Array of UCI moves
    rating_before = IntegerField()
    rating_after = IntegerField()
    rating_change = IntegerField()
    hints_used = IntegerField(default=0)
    gave_up = BooleanField(default=False)
    ai_feedback = TextField(blank=True)
    key_mistakes = JSONField(default=list)
    attempted_at = DateTimeField(auto_now_add=True)
```

---

## Future Enhancements

1. **AI Coach Feedback**: Analyze mistakes and provide personalized tips
2. **Daily Puzzle Challenge**: Single puzzle per day for all users
3. **Puzzle Rush Mode**: Solve as many as possible in 5 minutes
4. **Themed Tournaments**: Compete on specific theme mastery
5. **Collaborative Puzzles**: Solve with friends
6. **Custom Puzzle Creation**: Users submit their own puzzles
7. **Video Explanations**: Link puzzles to instructional content
8. **Adaptive Difficulty**: Dynamic K-factor based on consistency

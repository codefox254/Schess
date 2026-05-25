# AI Chess Coach - Usage Examples & Documentation

## Overview

The AI Chess Coach uses **Llama 3.2 (3B)** via Ollama to provide personalized, adaptive chess instruction. The coach has a patient, encouraging personality and adapts explanations based on player rating.

## System Prompt

The coach is initialized with a comprehensive system prompt that defines:

- **Personality**: Patient, supportive mentor who cares about improvement
- **Communication Style**: Clear, concise (2-4 sentences for quick feedback)
- **Teaching Principles**: Focus on understanding patterns, not memorization
- **Adaptive Difficulty**: Scales complexity from beginner to expert level

## Temperature & Parameter Recommendations

### Recommended Settings by Function

| Function | Temperature | Max Tokens | Top-P | Top-K | Purpose |
|----------|------------|------------|-------|-------|---------|
| `explain_move()` | 0.6 | 200 | 0.9 | 40 | Focused, clear explanations |
| `suggest_improvement()` | 0.65 | 300 | 0.9 | 40 | Encouraging but accurate |
| `create_study_plan()` | 0.7 | 1000 | 0.9 | 40 | Creative planning |
| `explain_opening_principles()` | 0.65 | 500 | 0.9 | 40 | Educational depth |
| `analyze_pattern()` | 0.65 | 400 | 0.9 | 40 | Pattern recognition |

### Why These Settings?

- **Temperature 0.6-0.7**: Balances creativity with accuracy (chess requires precision)
- **Top-P 0.9**: Nucleus sampling for coherent, natural responses
- **Top-K 40**: Limits vocabulary to focused, relevant chess terms
- **Max Tokens**: Keeps responses concise and digestible

## Core Functions

### 1. explain_move()

**Purpose**: Explain strategic/tactical ideas behind a move with rating-adaptive complexity.

**Example Usage**:

```python
from apps.analysis.services.ollama_service import OllamaService

coach = OllamaService()

# For a 1200-rated player
response = coach.explain_move(
    fen="rnbqkb1r/pppp1ppp/5n2/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3",
    move="Nc3",
    player_rating=1200,
    context="opening development"
)
```

**Example Response (1200 rating)**:
```
The move Nc3 develops your knight to a strong central square while supporting 
your e4 pawn. This is a fundamental opening principle - develop pieces toward 
the center early. The knight on c3 also prepares to support d4 later, helping 
you control more space in the center.
```

**Example Response (2000 rating)**:
```
Nc3 develops while maintaining central tension and preparing d4. The knight 
supports e4 and controls key central squares d5/b5. This flexible development 
allows transpositions to various pawn structures depending on Black's response. 
Notice how it keeps options open for both e4-e5 pushes and piece-oriented play.
```

---

### 2. suggest_improvement()

**Purpose**: Explain mistakes constructively, focusing on pattern recognition.

**Example Usage**:

```python
response = coach.suggest_improvement(
    fen="r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4",
    played_move="Ng5",
    best_move="d3",
    eval_loss=120,  # centipawns
    player_rating=1500
)
```

**Example Response**:
```
This move gives up some advantage. Ng5 looks aggressive but it moves your 
developed knight again before finishing development, and it can be kicked with 
h6. The better move d3 strengthens your center and prepares castling while 
keeping all pieces active. In the opening, try to develop each piece once 
before moving the same piece twice - this principle helps you mobilize your 
army faster and avoid wasting time.
```

---

### 3. create_study_plan()

**Purpose**: Generate personalized 2-week training plan as structured JSON.

**Example Usage**:

```python
user_profile = {
    'rating': 1400,
    'time_available': 7,  # hours per week
    'weak_areas': ['endgames', 'positional play'],
    'strong_areas': ['tactics'],
    'goals': 'reach 1600 in 3 months'
}

plan = coach.create_study_plan(user_profile)
```

**Example Response**:
```json
{
  "overview": "This 2-week plan focuses heavily on endgame technique and positional understanding while maintaining tactical sharpness. You'll spend ~7 hours/week with emphasis on your weak areas.",
  
  "weekly_breakdown": {
    "week_1": {
      "focus": "Basic endgames and pawn structure awareness",
      "daily_tasks": [
        {
          "day": "Monday",
          "activities": [
            "45min: King & pawn endgames (opposition, square of the pawn)",
            "15min: Tactics puzzles (maintain sharpness)"
          ],
          "focus_area": "Endgames"
        },
        {
          "day": "Tuesday",
          "activities": [
            "30min: Analyze your recent games for pawn structure mistakes",
            "30min: Study isolated queen pawn positions"
          ],
          "focus_area": "Positional play"
        },
        {
          "day": "Wednesday",
          "activities": [
            "60min: Rook endgames (Lucena, Philidor positions)"
          ],
          "focus_area": "Endgames"
        },
        {
          "day": "Thursday",
          "activities": [
            "45min: Tactics puzzles",
            "15min: Review opening principles"
          ],
          "focus_area": "Tactics/Opening"
        },
        {
          "day": "Friday",
          "activities": [
            "60min: Study games by Capablanca (positional masterpieces)"
          ],
          "focus_area": "Positional play"
        },
        {
          "day": "Saturday",
          "activities": [
            "30min: Queen vs pawn endgames",
            "30min: Mixed puzzles"
          ],
          "focus_area": "Mixed"
        },
        {
          "day": "Sunday",
          "activities": [
            "60min: Play 2 slow games (15+10 or slower), analyze afterward"
          ],
          "focus_area": "Practice"
        }
      ]
    },
    "week_2": {
      "focus": "Minor piece endgames and piece coordination",
      "daily_tasks": [
        {
          "day": "Monday",
          "activities": [
            "45min: Bishop endgames (good vs bad bishop)",
            "15min: Tactics warmup"
          ],
          "focus_area": "Endgames"
        },
        {
          "day": "Tuesday",
          "activities": [
            "60min: Study piece coordination (knights working together, rook + minor piece)"
          ],
          "focus_area": "Positional play"
        },
        {
          "day": "Wednesday",
          "activities": [
            "60min: Knight endgames, knight vs pawns"
          ],
          "focus_area": "Endgames"
        },
        {
          "day": "Thursday",
          "activities": [
            "45min: Mixed tactics puzzles",
            "15min: Opening repertoire review"
          ],
          "focus_area": "Tactics"
        },
        {
          "day": "Friday",
          "activities": [
            "60min: Study weak squares and outposts"
          ],
          "focus_area": "Positional play"
        },
        {
          "day": "Saturday",
          "activities": [
            "30min: Opposite-colored bishop endgames",
            "30min: Review week's lessons"
          ],
          "focus_area": "Review"
        },
        {
          "day": "Sunday",
          "activities": [
            "60min: Play 2 slow games, focus on applying what you learned"
          ],
          "focus_area": "Practice"
        }
      ]
    }
  },
  
  "resources": [
    "Puzzle themes: Basic endgames, pawn structure",
    "Opening study: Focus on 1-2 openings max, learn typical pawn structures",
    "Endgame types: K+P, Rook, Minor pieces",
    "Books/Videos: Silman's Endgame Course (up to Class C), Aagaard's Positional Play"
  ],
  
  "progress_milestones": [
    "Week 1: Confidently handle king & pawn endgames, recognize isolated pawns",
    "Week 2: Understand basic rook/minor piece endgames, identify weak squares",
    "Overall: Gain 25-50 rating points by applying endgame knowledge in games"
  ]
}
```

---

### 4. explain_opening_principles()

**Purpose**: Teach strategic ideas for specific openings.

**Example Usage**:

```python
response = coach.explain_opening_principles(
    opening_name="Sicilian Defense, Najdorf Variation",
    moves="1.e4 c5 2.Nf3 d6 3.d4 cxd4 4.Nxd4 Nf6 5.Nc3 a6",
    side="black",
    player_rating=1700
)
```

**Example Response**:
```
MAIN IDEAS: Black aims for dynamic counterplay with asymmetric pawn structure. 
The early ...a6 prevents Nb5 and prepares ...e5 or ...b5 queenside expansion. 
Black accepts a slight space disadvantage for active piece play and attacking chances.

PIECE DEVELOPMENT: Develop the knight to f6 (attacking e4), bishop to e7 or g7 
depending on plan, queenside knight to d7 or c6. The queen often goes to c7 
supporting both flanks.

COMMON PLANS: ...e5 (central break), ...b5-b4 (queenside attack), ...e6 + ...d5 
(central tension). Black often castles kingside but keeps options for counterattack.

OPPONENT RESPONSES: White typically plays Be3, f3, Qd2, O-O-O (Yugoslav Attack), 
or Bg5 (pressuring f6). Be prepared for opposite-side castling leading to sharp 
tactical battles.

KEY PRINCIPLES: Flexibility is crucial - delay committing pawn structure until 
you see White's setup. Control d5 square, watch for tactical opportunities, and 
understand that slight material sacrifices for activity are common in Najdorf positions.
```

---

### 5. analyze_pattern()

**Purpose**: Teach tactical patterns with recognition features.

**Example Usage**:

```python
response = coach.analyze_pattern(
    puzzle_theme="fork",
    fen="r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4",
    player_rating=1300
)
```

**Example Response**:
```
PATTERN DEFINITION: A fork is when one piece attacks two or more enemy pieces 
simultaneously, forcing the opponent to save only one while losing the other.

RECOGNITION FEATURES: Look for pieces that are on the same diagonal, rank, or 
file with potential attacking pieces between them. Knights are master forkers - 
watch for squares where a knight can attack two pieces at once (especially the 
king + another piece for a "royal fork"). Queens are also powerful forking pieces 
due to their mobility.

IN THIS POSITION: If White plays Nxe5, the knight attacks both the c6 knight and 
potentially creates threats. More generally, watch for undefended pieces or pieces 
that are poorly coordinated.

SIMILAR EXAMPLES: Classic knight fork on e6 attacking king on g8 and rook on a8. 
Queen fork on c7 attacking both rooks. Pawn fork attacking two pieces.

PREVENTION: Keep your pieces protected and coordinated. Avoid placing valuable 
pieces where they can be forked together. Calculate all knight checks - they're 
the most common forking pieces and their L-shaped moves are easy to overlook.
```

---

## Integration Examples

### Django View Integration

```python
from rest_framework.decorators import api_view
from rest_framework.response import Response
from apps.analysis.services.ollama_service import OllamaService

@api_view(['POST'])
def get_move_explanation(request):
    """API endpoint for move explanations."""
    coach = OllamaService()
    
    fen = request.data.get('fen')
    move = request.data.get('move')
    player_rating = request.user.puzzle_rating  # or profile.rating
    
    explanation = coach.explain_move(
        fen=fen,
        move=move,
        player_rating=player_rating,
        context=request.data.get('context')
    )
    
    return Response({
        'explanation': explanation,
        'rating_adapted': True
    })

@api_view(['POST'])
def create_study_plan(request):
    """Generate personalized study plan."""
    coach = OllamaService()
    
    user_profile = {
        'rating': request.user.puzzle_rating,
        'time_available': request.data.get('hours_per_week', 5),
        'weak_areas': request.data.get('weak_areas', []),
        'strong_areas': request.data.get('strong_areas', []),
        'goals': request.data.get('goals', 'improve overall play')
    }
    
    plan = coach.create_study_plan(user_profile)
    
    return Response(plan)
```

### Celery Task Integration

```python
from celery import shared_task
from apps.analysis.services.ollama_service import OllamaService

@shared_task
def generate_game_analysis_report(game_id, user_id):
    """Generate comprehensive game analysis with AI coaching."""
    coach = OllamaService()
    game = Game.objects.get(id=game_id)
    user = User.objects.get(id=user_id)
    
    # Analyze critical mistakes
    mistakes = game.moves.filter(classification__in=['mistake', 'blunder'])
    
    improvement_tips = []
    for mistake in mistakes[:3]:  # Top 3 mistakes
        tip = coach.suggest_improvement(
            fen=mistake.position_before,
            played_move=mistake.move_san,
            best_move=mistake.best_move_san,
            eval_loss=mistake.cp_loss,
            player_rating=user.puzzle_rating
        )
        improvement_tips.append({
            'move_number': mistake.move_number,
            'tip': tip
        })
    
    # Generate overall summary
    summary = coach.generate_game_summary(
        white_player=game.white_player,
        black_player=game.black_player,
        result=game.result,
        white_accuracy=game.white_avg_cp_loss,
        black_accuracy=game.black_avg_cp_loss,
        critical_moments=list(mistakes.values_list('move_number', flat=True)),
        opening_name=game.opening_name,
        player_rating=user.puzzle_rating
    )
    
    return {
        'summary': summary,
        'improvement_tips': improvement_tips
    }
```

---

## Performance Optimization

### Caching Responses

For common positions or patterns, consider caching AI responses:

```python
from django.core.cache import cache
import hashlib

def get_cached_explanation(fen, move, rating_level):
    """Cache AI responses for common positions."""
    cache_key = hashlib.md5(
        f"{fen}:{move}:{rating_level // 200 * 200}".encode()
    ).hexdigest()
    
    cached = cache.get(cache_key)
    if cached:
        return cached
    
    coach = OllamaService()
    explanation = coach.explain_move(fen, move, rating_level)
    
    cache.set(cache_key, explanation, timeout=86400)  # 24 hours
    return explanation
```

### Async Processing

For expensive operations (study plans, full game analysis):

```python
@shared_task
def generate_study_plan_async(user_id, preferences):
    """Generate study plan asynchronously."""
    coach = OllamaService()
    plan = coach.create_study_plan(preferences)
    
    # Save to database
    StudyPlan.objects.create(
        user_id=user_id,
        plan_data=plan,
        created_at=timezone.now()
    )
    
    # Notify user
    send_notification(user_id, "Your study plan is ready!")
```

---

## Best Practices

### 1. **Always Include Player Rating**
The coach adapts complexity based on rating. Always pass `player_rating` for best results.

### 2. **Provide Context When Available**
Include game phase, position type, or specific context for richer explanations.

### 3. **Handle Timeouts Gracefully**
Ollama calls can be slow. Use async tasks for non-critical feedback.

### 4. **Validate Inputs**
Always validate FEN strings, moves, and ratings before passing to the coach.

### 5. **Monitor Response Quality**
Log responses and user feedback to tune prompts over time.

---

## Troubleshooting

### Ollama Not Responding

```python
# Check Ollama health
import requests
try:
    response = requests.get('http://ollama:11434/api/tags', timeout=5)
    if response.ok:
        print("Ollama is running")
    else:
        print("Ollama error:", response.status_code)
except requests.exceptions.RequestException as e:
    print("Cannot connect to Ollama:", e)
```

### Model Not Found

Ensure `llama3.2:3b` is pulled:
```bash
docker exec -it schess_ollama ollama pull llama3.2:3b
```

### Slow Responses

- Reduce `max_tokens` for faster responses
- Use caching for common patterns
- Consider batch processing with Celery

---

## Summary

The AI Chess Coach provides:

✅ **5 core functions** for comprehensive coaching  
✅ **Rating-adaptive** explanations (1000-2200+)  
✅ **Patient, encouraging** personality  
✅ **Structured JSON** output for study plans  
✅ **Production-ready** with error handling  
✅ **Optimized parameters** for chess domain  

Ready to integrate into your Django chess training application!

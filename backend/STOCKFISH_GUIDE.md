# Comprehensive Stockfish Analysis System Guide

This guide covers the complete Stockfish-powered chess analysis system for Schess, including position evaluation, move classification, game analysis, and more.

## Overview

The `StockfishService` in `apps/analysis/services/stockfish_service.py` provides:

- **Position Evaluation**: Centipawn scores, mate detection, piece activity, king safety, pawn structure
- **Move Classification**: Excellent, Good, Inaccuracy, Mistake, Blunder
- **Alternative Suggestions**: Top N moves with principal variations (5-ply depth)
- **Full Game Analysis**: Move-by-move breakdown with accuracy metrics and critical moments

## Analysis Types

### 1. Position Evaluation

Analyze a chess position and get comprehensive metrics.

```python
from apps.analysis.services.stockfish_service import StockfishService

fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"  # Starting position

with StockfishService(default_depth=20) as service:
    result = service.analyze_position(fen, depth=20, multipv=3)
```

**Returns:**
```python
{
    "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
    "depth": 20,
    "evaluation_cp": 30,  # Centipawns (1 = 1/100 pawn)
    "mate_in": None,      # Null if no forced mate
    "best_move": "e2e4", 
    "best_move_san": "e4",
    "top_moves": [
        {
            "move": "e2e4",
            "san": "e4",
            "pv": ["e2e4", "c7c5", "g1f3", ...],  # Principal variation (5-ply)
            "evaluation_cp": 30,
            "mate_in": None
        },
        ...
    ],
    "piece_activity": {
        "legal_moves": 20,
        "mobility_score": 0.333  # 0-1 scale
    },
    "king_safety": {
        "attacked_by": 0,
        "pawn_shield": 3,        # Pawns protecting king
        "safety_score": 1.0      # 0-1 scale
    },
    "pawn_structure": {
        "doubled": 0,            # Doubled pawns
        "isolated": 0,           # Isolated pawns
        "total": 8
    },
    "phase": "opening"           # "opening" / "middlegame" / "endgame"
}
```

### 2. Move Evaluation & Classification

Evaluate a played move against engine best move.

```python
fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
move_uci = "e2e4"

with StockfishService(default_depth=20) as service:
    result = service.evaluate_move(fen, move_uci, depth=20)
```

**Returns:**
```python
{
    "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
    "move": "e2e4",
    "move_san": "e4",
    "best_move": "e2e4",
    "best_move_san": "e4",
    "centipawn_loss": 0,
    "classification": "excellent",  # excellent | good | inaccuracy | mistake | blunder
    "evaluation_before": 30,
    "evaluation_after": 28,
    "alternatives": [
        {
            "move": "d2d4",
            "san": "d4",
            "pv": [...],
            "evaluation_cp": 28,
            "mate_in": None
        },
        ...
    ]
}
```

**Classification Thresholds:**
- **Excellent**: ≤ 30 cp loss
- **Good**: 30–80 cp loss
- **Inaccuracy**: 80–150 cp loss
- **Mistake**: 150–300 cp loss
- **Blunder**: > 300 cp loss

### 3. Alternative Move Suggestions

Get top N moves with detailed principal variations.

```python
fen = "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1"

with StockfishService(default_depth=20) as service:
    result = service.suggest_alternatives(fen, depth=20, multipv=5)
```

**Returns:**
```python
{
    "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1",
    "depth": 20,
    "alternatives": [
        {
            "move": "c7c5",
            "san": "c5",
            "pv": ["c7c5", "g1f3", "d7d6", ...],  # 5-ply principal variation
            "evaluation_cp": -30,
            "mate_in": None
        },
        {
            "move": "c7c6",
            "san": "c6",
            "pv": [...],
            "evaluation_cp": -35,
            "mate_in": None
        },
        ...
    ]
}
```

### 4. Full Game Analysis

Analyze an entire game with move-by-move breakdown and accuracy metrics.

```python
pgn_text = """
[Event "World Championship"]
[Site "?"]
[Date "2023.01.01"]
[Round "1"]
[White "Player A"]
[Black "Player B"]
[Result "1-0"]

1. e4 e5 2. Nf3 Nf6 3. Nxe5 d6 4. Nf3 Nxe4 5. d4 d5 6. Bd3 Nc6 ...
"""

with StockfishService(default_depth=20) as service:
    result = service.analyze_game(pgn_text, depth=20, multipv=3)
```

**Returns:**
```python
{
    "summary": {
        "moves": 40,
        "blunders": 2,
        "mistakes": 5,
        "inaccuracies": 12,
        "average_centipawn_loss": 25.4,
        "accuracy": 86.5,  # Rough percentage (100 - avg_cp_loss/30)
        "result": "1-0"
    },
    "critical_moments": [
        {
            "ply": 15,
            "move": "Nxe4",
            "centipawn_swing": 250,  # Big evaluation shift
            "best_move": "Nf6"
        },
        ...
    ],
    "moves": [
        {
            "ply": 1,
            "move_number": 1,
            "player": "white",
            "uci": "e2e4",
            "san": "e4",
            "best_move": "e2e4",
            "best_move_san": "e4",
            "evaluation_before": 30,
            "evaluation_after": 28,
            "centipawn_loss": 2,
            "classification": "excellent",
            "alternatives": [
                {
                    "move": "d2d4",
                    "san": "d4",
                    "pv": [...],
                    "evaluation_cp": 28,
                    "mate_in": None
                }
            ]
        },
        ...
    ]
}
```

## Configuration

### Environment Setup

```bash
# .env
STOCKFISH_PATH=/usr/games/stockfish
STOCKFISH_DEPTH=20
```

### Service Instantiation

```python
from apps.analysis.services.stockfish_service import StockfishService

# Use default depth from settings
with StockfishService() as service:
    result = service.analyze_position(fen)

# Override depth
with StockfishService(default_depth=25) as service:
    result = service.analyze_position(fen, depth=25)

# Custom engine path
with StockfishService(engine_path="/custom/path/stockfish", default_depth=20) as service:
    result = service.analyze_position(fen)
```

## API Endpoints

### Position Analysis Endpoint

**POST** `/api/analysis/analyze`

```json
{
    "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1",
    "depth": 20,
    "multipv": 3
}
```

**Response:**
```json
{
    "fen": "...",
    "depth": 20,
    "evaluation_cp": 30,
    "mate_in": null,
    "best_move": "e2e4",
    "best_move_san": "e4",
    "top_moves": [...],
    "piece_activity": {...},
    "king_safety": {...},
    "pawn_structure": {...},
    "phase": "opening"
}
```

### Move Evaluation Endpoint

**POST** `/api/analysis/evaluate-move`

```json
{
    "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
    "move": "e2e4",
    "depth": 20
}
```

**Response:**
```json
{
    "fen": "...",
    "move": "e2e4",
    "move_san": "e4",
    "best_move": "e2e4",
    "best_move_san": "e4",
    "centipawn_loss": 0,
    "classification": "excellent",
    "evaluation_before": 30,
    "evaluation_after": 28,
    "alternatives": [...]
}
```

### Game Analysis Endpoint

**POST** `/api/analysis/game`

```json
{
    "pgn": "[Event \"?\"]\n...\n1. e4 e5 2. Nf3 Nf6 ...",
    "depth": 20,
    "multipv": 3
}
```

**Response:**
```json
{
    "summary": {
        "moves": 40,
        "blunders": 2,
        "mistakes": 5,
        "inaccuracies": 12,
        "average_centipawn_loss": 25.4,
        "accuracy": 86.5,
        "result": "1-0"
    },
    "critical_moments": [...],
    "moves": [...]
}
```

## Performance Optimization Tips

### 1. Depth Selection

- **Quick Analysis** (5-10 depth): Real-time UI feedback, ~100ms
- **Standard** (15-20 depth): Balanced accuracy, ~500ms-2s
- **Deep** (25+ depth): High accuracy, 5-30s

### 2. Multi-PV Tradeoff

```python
# Faster
analyze_position(fen, depth=20, multipv=1)  # ~800ms

# Balanced
analyze_position(fen, depth=20, multipv=3)  # ~1.2s

# Comprehensive
analyze_position(fen, depth=20, multipv=5)  # ~2s
```

### 3. Resource Management

Always use context manager to ensure engine cleanup:

```python
# Correct - Engine is properly closed
with StockfishService() as service:
    result = service.analyze_position(fen)

# Avoid - Engine may stay open
service = StockfishService()
result = service.analyze_position(fen)  # Will fail, engine not initialized
```

### 4. Batch Analysis

For analyzing multiple positions, reuse the engine instance:

```python
with StockfishService(default_depth=20) as service:
    for fen in fen_list:
        result = service.analyze_position(fen)  # Reuses engine
        # Process result...
```

### 5. Threading Considerations

- StockfishService uses 1 thread by default (`Threads: 1`)
- Safe for concurrent requests with separate instances
- Consider connection pooling for high-load scenarios

## Example: Full Puzzle Analysis Flow

```python
from apps.analysis.services.stockfish_service import StockfishService
from apps.puzzles.models import Puzzle

def analyze_puzzle_attempt(puzzle: Puzzle, user_moves: list[str]) -> dict:
    """Analyze user's solution to a puzzle."""
    
    with StockfishService(default_depth=20) as service:
        board = chess.Board(puzzle.fen)
        accuracy_data = {
            "total_moves": len(user_moves),
            "blunders": 0,
            "mistakes": 0,
            "inaccuracies": 0,
            "avg_cp_loss": 0,
            "move_details": []
        }
        
        cp_losses = []
        
        for move_uci in user_moves:
            eval_result = service.evaluate_move(
                board.fen(),
                move_uci,
                depth=20
            )
            
            cp_loss = eval_result["centipawn_loss"] or 0
            classification = eval_result["classification"]
            
            cp_losses.append(abs(cp_loss))
            
            if classification == "blunder":
                accuracy_data["blunders"] += 1
            elif classification == "mistake":
                accuracy_data["mistakes"] += 1
            elif classification == "inaccuracy":
                accuracy_data["inaccuracies"] += 1
            
            accuracy_data["move_details"].append({
                "move": move_uci,
                "cp_loss": cp_loss,
                "classification": classification,
                "best_move": eval_result["best_move_san"]
            })
            
            board.push_uci(move_uci)
        
        accuracy_data["avg_cp_loss"] = sum(cp_losses) / max(1, len(cp_losses))
        accuracy_data["accuracy_percent"] = max(
            0,
            100 - (accuracy_data["avg_cp_loss"] / 30)
        )
        
        return accuracy_data
```

## Error Handling

```python
from apps.analysis.services.stockfish_service import StockfishService
import logging

logger = logging.getLogger(__name__)

try:
    with StockfishService() as service:
        result = service.analyze_position(fen, depth=20)
except FileNotFoundError as e:
    logger.error(f"Stockfish binary not found: {e}")
    # Handle gracefully: return cached result or simplified analysis
except ValueError as e:
    logger.error(f"Invalid FEN: {e}")
    # Handle invalid position
except Exception as e:
    logger.error(f"Unexpected analysis error: {e}")
    # Generic fallback
```

## Testing

```python
import pytest
from apps.analysis.services.stockfish_service import StockfishService

class TestStockfishService:
    
    def test_analyze_position(self):
        fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
        
        with StockfishService(default_depth=10) as service:
            result = service.analyze_position(fen, depth=10)
        
        assert "evaluation_cp" in result
        assert "best_move" in result
        assert result["phase"] in ["opening", "middlegame", "endgame"]
    
    def test_evaluate_move(self):
        fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
        move = "e2e4"
        
        with StockfishService(default_depth=10) as service:
            result = service.evaluate_move(fen, move, depth=10)
        
        assert result["move"] == move
        assert "classification" in result
        assert result["classification"] in [
            "excellent", "good", "inaccuracy", "mistake", "blunder"
        ]
    
    def test_analyze_game_pgn(self):
        pgn = """
        [Event "Test"]
        [Site "?"]
        [Result "1-0"]
        
        1. e4 e5 2. Nf3 Nf6
        """
        
        with StockfishService(default_depth=10) as service:
            result = service.analyze_game(pgn, depth=10)
        
        assert "summary" in result
        assert "moves" in result
        assert "critical_moments" in result
        assert result["summary"]["moves"] > 0
```

## Troubleshooting

### "Stockfish binary not found"
- Ensure `STOCKFISH_PATH` in `.env` is correct
- Check file exists: `ls -la /path/to/stockfish`
- Verify executable permission: `chmod +x /path/to/stockfish`

### Slow Analysis
- Reduce `depth` parameter
- Use `multipv=1` instead of `multipv=3+`
- Check system CPU availability

### Memory Issues
- Reduce `depth` to 15-18
- Process positions serially instead of in parallel
- Reduce `multipv` parameter

### Invalid Move Errors
- Verify FEN is valid (use `chess.Board(fen)` to validate)
- Ensure move is legal in the given position
- Use UCI format (e.g., "e2e4", not "e4")

## References

- [python-chess Library](https://python-chess.readthedocs.io/)
- [Stockfish UCI Protocol](https://www.wbec-ridderkerk.nl/html/UCIProtocol.html)
- [Chess Fundamentals](https://www.chess.com/terms/chess-notation)

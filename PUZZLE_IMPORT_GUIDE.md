# Chess Puzzle Database Import Guide

This guide explains how to import chess puzzles from Lichess into your Schess training app.

## Prerequisites

1. Download the Lichess puzzle database CSV file
2. Place it in your project directory (recommended: `/home/darkhacker/Desktop/Projects/Schess/Schess_db_puzzle.csv`)
3. Ensure your backend Docker container is running

## CSV File Format

The import command expects a CSV file with the following columns:
- `PuzzleId` or `puzzle_id`: Unique puzzle identifier
- `FEN` or `fen`: Position in Forsyth-Edwards Notation
- `Moves` or `moves`: Space-separated UCI moves (solution)
- `Rating` or `rating`: Puzzle difficulty rating (800-3000)
- `RatingDeviation` or `rating_deviation`: Rating uncertainty (optional, default: 75)
- `Popularity` or `popularity`: Puzzle popularity score (optional)
- `NbPlays` or `nb_plays`: Number of times played (optional)
- `Themes` or `themes`: Space-separated theme tags
- `GameUrl` or `game_url`: URL to original game (optional)
- `OpeningFamily` or `opening_family`: Opening family name (optional)
- `OpeningVariation` or `opening_variation`: Specific opening variation (optional)

## Import Command

### Basic Usage

```bash
# Enter the Docker container
docker exec -it schess_backend bash

# Run the import command
python manage.py import_lichess_puzzles /path/to/Schess_db_puzzle.csv
```

### Advanced Options

```bash
# Import with custom rating range
python manage.py import_lichess_puzzles Schess_db_puzzle.csv --min-rating 1500 --max-rating 2500

# Import with larger batch size (faster, more memory)
python manage.py import_lichess_puzzles Schess_db_puzzle.csv --batch-size 2000

# Skip validation for faster import (not recommended)
python manage.py import_lichess_puzzles Schess_db_puzzle.csv --skip-validation

# Clear existing puzzles before import
python manage.py import_lichess_puzzles Schess_db_puzzle.csv --clear-existing
```

### Full Example

```bash
# From your host machine
cd /home/darkhacker/Desktop/Projects/Schess

# Enter backend container
docker exec -it schess_backend bash

# Inside container, run import
python manage.py import_lichess_puzzles /app/Schess_db_puzzle.csv \
    --min-rating 1900 \
    --max-rating 3000 \
    --batch-size 1000

# Exit container
exit
```

## Command Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `csv_file` | Required | - | Path to CSV file |
| `--batch-size` | Integer | 1000 | Puzzles per batch insert |
| `--min-rating` | Integer | 1900 | Minimum puzzle rating |
| `--max-rating` | Integer | 3000 | Maximum puzzle rating |
| `--skip-validation` | Flag | False | Skip FEN/move validation |
| `--clear-existing` | Flag | False | Delete existing puzzles |

## Validation

By default, the import validates:
1. **FEN Validity**: Ensures position is legal
2. **Move Legality**: Verifies all moves are legal in sequence
3. **Forced Solutions**: Checks that moves lead to winning positions

Validation uses `python-chess` library and will skip invalid puzzles.

## Performance Tips

1. **Batch Size**: Increase to 2000-5000 for faster imports (requires more memory)
2. **Rating Filter**: Narrow range to import fewer puzzles (faster)
3. **Skip Validation**: Only for trusted data sources
4. **Database Indexes**: Already optimized in models (rating, themes, puzzle_id)

## Expected Import Times

- 10,000 puzzles: ~2-3 minutes (with validation)
- 50,000 puzzles: ~10-15 minutes (with validation)
- 100,000 puzzles: ~20-30 minutes (with validation)

*Times vary based on hardware and batch size*

## Troubleshooting

### Error: CSV file not found

```bash
# Make sure to copy CSV into Docker container first
docker cp Schess_db_puzzle.csv schess_backend:/app/
```

### Error: Bulk insert failed

- Try reducing `--batch-size` to 500
- Check database disk space
- Verify PostgreSQL is running

### Slow Import Speed

- Increase `--batch-size` to 2000-5000
- Use `--skip-validation` (if data is trusted)
- Ensure database isn't under heavy load

### Duplicate Puzzles

- Import automatically skips duplicates based on `puzzle_id`
- Use `--clear-existing` to remove all puzzles before import

## Post-Import Verification

```bash
# Enter Django shell
python manage.py shell

# Check puzzle count
from apps.puzzles.models import Puzzle
print(f"Total puzzles: {Puzzle.objects.count()}")

# Check rating distribution
print(Puzzle.objects.values('rating').distinct().count())

# Get sample puzzle
puzzle = Puzzle.objects.first()
print(f"ID: {puzzle.puzzle_id}")
print(f"FEN: {puzzle.fen}")
print(f"Rating: {puzzle.rating}")
print(f"Themes: {puzzle.themes}")
```

## Database Optimization

After importing, optimize the database:

```sql
-- Run in PostgreSQL (inside Docker)
VACUUM ANALYZE puzzles;
REINDEX TABLE puzzles;
```

## Recommendation Algorithm

Once puzzles are imported, the app uses:
1. **Rating Match**: ±200 of user rating
2. **Theme Weighting**: Focus on weak areas
3. **Spaced Repetition**: Failed puzzles reviewed at intervals (1d, 3d, 7d, 14d, 30d)
4. **Exclusion**: Recently solved puzzles (30 days) are excluded

## API Endpoints

After import, puzzles are available via:
- `GET /api/v1/puzzles/puzzles/recommended/` - Get personalized recommendations
- `GET /api/v1/puzzles/puzzles/by_theme/?theme=fork` - Get themed puzzles
- `POST /api/v1/puzzles/attempts/` - Submit puzzle attempt

## Next Steps

1. Import puzzles using the command above
2. Test puzzle recommendations in the Flutter app
3. Monitor user performance and rating changes
4. Adjust recommendation algorithm parameters as needed

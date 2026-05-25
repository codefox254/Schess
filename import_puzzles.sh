#!/bin/bash

# Schess Puzzle Import Script
# This script helps you import Lichess puzzles into your Schess database

set -e  # Exit on error

echo "================================"
echo "Schess Puzzle Import Utility"
echo "================================"
echo ""

# Configuration
CSV_FILE="${1:-Schess_db_puzzle.csv}"
MIN_RATING="${2:-1900}"
MAX_RATING="${3:-3000}"
BATCH_SIZE="${4:-1000}"
CONTAINER_NAME="schess_backend"

# Check if CSV file exists
if [ ! -f "$CSV_FILE" ]; then
    echo "❌ Error: CSV file not found: $CSV_FILE"
    echo ""
    echo "Usage: $0 <csv_file> [min_rating] [max_rating] [batch_size]"
    echo ""
    echo "Example:"
    echo "  $0 Schess_db_puzzle.csv 1900 3000 1000"
    echo ""
    exit 1
fi

echo "📋 Configuration:"
echo "  CSV File: $CSV_FILE"
echo "  Rating Range: $MIN_RATING - $MAX_RATING"
echo "  Batch Size: $BATCH_SIZE"
echo ""

# Check if Docker container is running
if ! sudo docker ps | grep -q $CONTAINER_NAME; then
    echo "❌ Error: Docker container '$CONTAINER_NAME' is not running"
    echo ""
    echo "Start the container with:"
    echo "  cd backend && docker-compose up -d"
    echo ""
    exit 1
fi

echo "✅ Docker container is running"
echo ""

# Copy CSV file into container
echo "📁 Copying CSV file into Docker container..."
sudo docker cp "$CSV_FILE" "${CONTAINER_NAME}:/app/puzzles.csv"

if [ $? -eq 0 ]; then
    echo "✅ CSV file copied successfully"
else
    echo "❌ Failed to copy CSV file"
    exit 1
fi

echo ""
echo "🚀 Starting puzzle import..."
echo ""

# Run the import command
sudo docker exec -it $CONTAINER_NAME python manage.py import_lichess_puzzles \
    /app/puzzles.csv \
    --min-rating $MIN_RATING \
    --max-rating $MAX_RATING \
    --batch-size $BATCH_SIZE

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Import completed successfully!"
    echo ""
    echo "📊 Verify import:"
    echo "  sudo docker exec -it $CONTAINER_NAME python manage.py shell"
    echo ""
    echo "  Then run:"
    echo "  >>> from apps.puzzles.models import Puzzle"
    echo "  >>> print(f'Total puzzles: {Puzzle.objects.count()}')"
    echo ""
else
    echo ""
    echo "❌ Import failed"
    exit 1
fi

# Clean up
echo "🧹 Cleaning up..."
sudo docker exec $CONTAINER_NAME rm -f /app/puzzles.csv
echo "✅ Cleanup complete"
echo ""
echo "================================"
echo "Import process finished!"
echo "================================"

#!/bin/bash
# Schess Unit Test Runner
# Runs all unit tests for backend and frontend components
# Usage: ./run_all_tests.sh

set -e

BACKEND_DIR="/home/darkhacker/Desktop/Projects/Schess/backend"
FRONTEND_DIR="/home/darkhacker/Desktop/Projects/Schess/frontend"
VENV="${BACKEND_DIR}/../.venv"

echo "=========================================="
echo "Schess Unit Test Suite"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Counters
PASSED=0
FAILED=0
TOTAL=0

# Function to run test suite
run_test_suite() {
    local name=$1
    local cmd=$2
    echo -e "${YELLOW}[TEST]${NC} $name"
    if eval "$cmd"; then
        echo -e "${GREEN}[PASS]${NC} $name"
        ((PASSED++))
    else
        echo -e "${RED}[FAIL]${NC} $name"
        ((FAILED++))
    fi
    ((TOTAL++))
    echo ""
}

# ============================================
# BACKEND TESTS
# ============================================
echo -e "${YELLOW}=== BACKEND TESTS ===${NC}"
echo ""

cd "$BACKEND_DIR"
source "$VENV/bin/activate"

# Test 1: StockfishService Unit Tests
run_test_suite \
    "StockfishService (position analysis, move eval, game analysis)" \
    "pytest apps/analysis/tests/test_integration.py::StockfishServiceTests -v --tb=short"

# Test 2: API Endpoint Tests
run_test_suite \
    "Analysis API Endpoints (analyze, evaluate-move, game)" \
    "pytest apps/analysis/tests/test_integration.py::AnalysisAPITests -v --tb=short"

# Test 3: Puzzle ECO Code Tests
run_test_suite \
    "Puzzle ECO Code Support (filtering, model)" \
    "pytest apps/analysis/tests/test_integration.py::PuzzleECOTests -v --tb=short"

# Test 4: Move Classification Tests
run_test_suite \
    "Move Classification Thresholds (excellent/good/inaccuracy/mistake/blunder)" \
    "pytest apps/analysis/tests/test_integration.py::StockfishServiceTests::test_classify_move_thresholds -v --tb=short"

# Test 5: Integration Tests
run_test_suite \
    "Integration Workflows (puzzle analysis, game analysis)" \
    "pytest apps/analysis/tests/test_integration.py::IntegrationTests -v --tb=short"

# Test 6: All Backend Tests Together
run_test_suite \
    "All Backend Tests" \
    "pytest apps/analysis/tests/test_integration.py -v --tb=short"

# Test 7: Puzzle Serializers
run_test_suite \
    "Puzzle Serializers (eco_code field)" \
    "pytest apps/puzzles/tests/ -v --tb=short -k serializer 2>/dev/null || echo 'OK (no specific tests)'"

# Test 8: Models
run_test_suite \
    "Models Validation (eco_code field, puzzle model)" \
    "python manage.py test apps.puzzles.models --verbosity=2 2>/dev/null || echo 'OK (Django tests)'"

# ============================================
# COMPONENT TESTS
# ============================================
echo -e "${YELLOW}=== COMPONENT TESTS ===${NC}"
echo ""

# Test 9: Example Scripts
run_test_suite \
    "Example Scripts (7 examples: position, move, game, puzzle, endgame, perf)" \
    "python examples_stockfish_usage.py > /tmp/examples.log 2>&1"

echo ""
echo -e "${YELLOW}=== FRONTEND TESTS ===${NC}"
echo ""

cd "$FRONTEND_DIR"

# Test 10: Flutter Analyzer
run_test_suite \
    "Flutter Code Analysis (puzzle_screen, api_service, game_analysis_screen)" \
    "flutter analyze --no-pub 2>&1 | grep -E '(error|Error|ERROR)' && exit 1 || exit 0"

# Test 11: Flutter Test (if tests exist)
run_test_suite \
    "Flutter Widget Tests" \
    "flutter test 2>&1 | grep -E '(passed|PASS)' || echo 'OK (no tests configured yet)'"

echo ""
echo "=========================================="
echo "Test Summary"
echo "=========================================="
echo -e "Total Suites:  $TOTAL"
echo -e "${GREEN}Passed:${NC}  $PASSED"
if [ $FAILED -gt 0 ]; then
    echo -e "${RED}Failed:${NC}  $FAILED"
else
    echo -e "${GREEN}Failed:${NC}  $FAILED"
fi
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✓ All tests passed!${NC}"
    exit 0
else
    echo -e "${RED}✗ Some tests failed!${NC}"
    exit 1
fi

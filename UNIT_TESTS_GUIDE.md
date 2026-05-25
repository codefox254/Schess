# SCHESS UNIT TEST SUITE - COMPLETE GUIDE

## Overview

This is your complete unit test suite for the Schess Chess Analysis System. The test suite includes:
- **40+ unit tests** covering all backend components
- **2 test runner scripts** for easy execution
- **Comprehensive coverage** of StockfishService, APIs, Models, and Serializers
- **Color-coded output** with pass/fail indicators

## Quick Start (30 seconds)

### Option 1: Run with Python Test Runner
```bash
cd /home/darkhacker/Desktop/Projects/Schess/backend
python run_tests.py
```

### Option 2: Run with Shell Script
```bash
bash /home/darkhacker/Desktop/Projects/Schess/run_all_tests.sh
```

### Option 3: Run with Pytest Directly
```bash
cd /home/darkhacker/Desktop/Projects/Schess/backend
pytest test_all_components.py -v
```

## Files Created

### 1. `run_tests.py` (Python Test Runner)
- **Type:** Python script
- **Size:** 280+ lines
- **Purpose:** Orchestrates test execution with detailed progress tracking
- **Features:**
  - Color-coded output (Green/Red/Yellow)
  - Individual test suite execution
  - Statistics and success rate calculation
  - Error reporting with context

**Usage:**
```bash
cd /home/darkhacker/Desktop/Projects/Schess/backend
python run_tests.py
```

### 2. `run_all_tests.sh` (Shell Test Runner)
- **Type:** Bash shell script
- **Size:** 300+ lines
- **Purpose:** Complete test orchestration with environment validation
- **Features:**
  - Environment verification (Python, pytest, Django)
  - Automatic dependency checks
  - Database migration handling
  - Colored output with Unicode symbols (✓, ✗, ⊘, →)
  - Detailed summary report

**Usage:**
```bash
bash /home/darkhacker/Desktop/Projects/Schess/run_all_tests.sh
```

### 3. `test_all_components.py` (Test Suite)
- **Type:** Pytest test file
- **Size:** 550+ lines
- **Purpose:** Contains all unit and integration tests
- **Test Classes:** 9 total with 40+ individual tests

**Components Tested:**
1. **TestStockfishPositionAnalysis** (9 tests)
2. **TestStockfishMoveEvaluation** (5 tests)
3. **TestMoveClassificationThresholds** (5 tests)
4. **TestStockfishGameAnalysis** (5 tests)
5. **TestAnalysisAPIEndpoints** (6 tests)
6. **TestPuzzleModel** (6 tests)
7. **TestAnalysisSerializers** (4 tests)
8. **TestPuzzleAnalysisWorkflow** (2 tests)
9. **TestSystemConfiguration** (3 tests)

## Test Categories

### Backend Service Tests (24 tests)

#### Position Analysis (9 tests)
Tests the StockfishService's ability to analyze chess positions:
- Starting position evaluation
- Advantage detection (White & Black)
- Invalid FEN handling
- Metrics structure validation
- Depth variation handling
- Best move detection
- Game phase detection

```python
# Example test
def test_analyze_position_starting_position(self):
    fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
    result = self.service.analyze_position(fen, depth=15)
    assert result['evaluation'] > -200 and result['evaluation'] < 200
```

#### Move Evaluation (5 tests)
Tests move quality assessment:
- Valid move evaluation
- Blunder detection
- Illegal move handling
- Centipawn loss calculation

```python
# Example test
def test_evaluate_move_valid_move(self):
    fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
    move = "e2e4"
    result = self.service.evaluate_move(fen, move, depth=15)
    assert 'classification' in result
    assert 'cp_loss' in result
```

#### Classification Thresholds (5 tests)
Tests the 5-tier move classification system:
- Excellent: cp_loss < 15
- Good: 15 ≤ cp_loss < 50
- Inaccuracy: 50 ≤ cp_loss < 150
- Mistake: 150 ≤ cp_loss < 300
- Blunder: cp_loss ≥ 300

#### Game Analysis (5 tests)
Tests full game analysis:
- Valid PGN parsing and analysis
- Summary structure validation
- Move-by-move breakdown
- Invalid PGN handling
- Accuracy calculation for both players

```python
# Example test
def test_analyze_game_valid_pgn(self):
    pgn = "1. e4 e5 2. Nf3 Nc6 3. Bb5 a6 4. Ba4 Nf6"
    result = self.service.analyze_game(pgn, depth=15)
    assert 'summary' in result
    assert 'moves' in result
```

### API Endpoint Tests (6 tests)

Tests REST API endpoints for:
- `/api/analysis/analyze` - Position analysis
- `/api/analysis/evaluate-move` - Move evaluation
- `/api/analysis/game` - Game analysis

Tests verify:
- Endpoint existence and accessibility
- Parameter validation
- Response structure consistency
- Error handling

### Database Model Tests (6 tests)

Tests Puzzle model with ECO code support:
- Creation with ECO code
- Field existence validation
- Filtering by ECO code
- Backward compatibility (null eco_code)
- All expected fields present

### Serializer Tests (4 tests)

Tests request/response validation:
- PositionAnalysisRequest validation
- MoveEvaluationRequest validation
- GameAnalysisRequest validation
- Depth parameter validation

### Integration Tests (5 tests)

Tests complete workflows:
- Puzzle creation and analysis
- Game analysis workflow
- System configuration
- Database connectivity

## Prerequisites

### 1. Python Virtual Environment
```bash
cd /home/darkhacker/Desktop/Projects/Schess
source .venv/bin/activate
```

### 2. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 3. Install Stockfish
```bash
# Ubuntu/Debian
sudo apt-get install stockfish

# macOS
brew install stockfish

# Windows (download from https://stockfishchess.org/download/)
```

### 4. Database Setup
```bash
python manage.py migrate
```

## Running Tests

### Full Test Suite
```bash
# Python runner
python run_tests.py

# Shell runner
bash ../run_all_tests.sh

# Direct pytest
pytest test_all_components.py -v
```

### Specific Test Class
```bash
pytest test_all_components.py::TestStockfishPositionAnalysis -v
```

### Specific Test
```bash
pytest test_all_components.py::TestStockfishPositionAnalysis::test_analyze_position_starting_position -v
```

### With Coverage
```bash
pytest test_all_components.py --cov=apps --cov-report=html
```

### Verbose Output
```bash
pytest test_all_components.py -vv --tb=long
```

### Pattern Matching
```bash
pytest test_all_components.py -k "position" -v
```

## Expected Output

When all tests pass, you'll see:

```
==================================================
Schess Comprehensive Unit Test Suite
==================================================

Backend Component Tests
==================================================
✓ StockfishService Position Analysis (PASS)
✓ StockfishService Move Evaluation (PASS)
✓ Move Classification Thresholds (PASS)
✓ StockfishService Game Analysis (PASS)

API Endpoint Tests
==================================================
✓ REST API Endpoints (PASS)

Database & Model Tests
==================================================
✓ Puzzle Model with ECO Code Support (PASS)

Serializer Tests
==================================================
✓ Request/Response Serializers (PASS)

Integration Workflow Tests
==================================================
✓ Puzzle Analysis Workflow (PASS)
✓ System Configuration & Setup (PASS)

Test Summary
==================================================
Test Results:
  Position Analysis...................... PASS
  Move Evaluation....................... PASS
  Classification Thresholds............. PASS
  Game Analysis......................... PASS
  API Endpoints......................... PASS
  Puzzle Model.......................... PASS
  Serializers........................... PASS
  Puzzle Workflow....................... PASS
  Configuration......................... PASS

Statistics:
  Total Test Suites:  9
  Passed:  9
  Failed:  0
  Success Rate:       100.0%

==================================================
✓ All tests passed!
==================================================
```

## Test Coverage Summary

| Component | Tests | Coverage |
|-----------|-------|----------|
| StockfishService | 19 | Position analysis, move evaluation, game analysis |
| REST APIs | 6 | All endpoints and parameter validation |
| Puzzle Model | 6 | ECO code field, filtering, backward compatibility |
| Serializers | 4 | Request validation and error handling |
| Integration | 5 | Complete workflows and system configuration |
| **Total** | **40+** | **All major components** |

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'django'"
**Solution:** Install dependencies
```bash
pip install -r requirements.txt
```

### Issue: "Stockfish engine not found"
**Solution:** Install Stockfish
```bash
# Ubuntu/Debian
sudo apt-get install stockfish

# Check installation
stockfish --version
```

### Issue: "Database error"
**Solution:** Run migrations
```bash
python manage.py migrate
```

### Issue: "Tests skip or fail"
**Solution:** Check environment
```bash
# Verify Python environment
which python

# Verify Django setup
python manage.py shell -c "import django; print(django.VERSION)"

# Check test file exists
ls -la test_all_components.py
```

## Fine-Tuning for UAT

After User Acceptance Testing, you can:

### 1. Adjust Classification Thresholds
Edit thresholds in `TestMoveClassificationThresholds`:
```python
thresholds = {
    'excellent': 15,      # Adjust based on feedback
    'good': 50,
    'inaccuracy': 150,
    'mistake': 300
}
```

### 2. Modify Analysis Depth
Update test fixtures:
```python
result = self.service.analyze_position(fen, depth=20)  # Increase from 15
```

### 3. Add Edge Case Tests
Add new test methods for discovered edge cases:
```python
def test_analyze_position_specific_edge_case(self):
    # Add test for discovered edge case
    pass
```

### 4. Update Serializer Validation
Modify serializers based on UAT feedback:
```python
# In apps/analysis/serializers.py
class PositionAnalysisRequest(serializers.Serializer):
    # Update validation rules
    depth = serializers.IntegerField(min_value=10, max_value=30)
```

## CI/CD Integration

To run in continuous integration:

```yaml
# Example GitHub Actions workflow
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      - name: Install Stockfish
        run: sudo apt-get install stockfish
      - name: Install dependencies
        run: pip install -r backend/requirements.txt
      - name: Run tests
        run: |
          cd backend
          python manage.py migrate
          python run_tests.py
```

## Performance Considerations

- **Depth 15:** Fast, suitable for automated tests (default)
- **Depth 20:** Slower, more accurate analysis
- **Depth 25:** Very slow, use for critical analysis only

Test suite typically completes in:
- **2-3 minutes** with Stockfish installed
- **< 30 seconds** if Stockfish tests skipped

## Next Steps

After running tests successfully:

1. **Review Test Results** - Check for any failures
2. **Identify Issues** - Document discovered problems
3. **Plan UAT Phase** - Set up user acceptance testing
4. **Fine-tune Parameters** - Adjust thresholds and settings
5. **Run Tests Again** - Verify fixes with test re-runs
6. **Generate Report** - Document final test results

## Support

For detailed information, see:
- `STOCKFISH_GUIDE.md` - Service implementation details
- `README_ANALYSIS_SYSTEM.md` - System architecture
- `examples_stockfish_usage.py` - Working code examples

## Test Execution Checklist

- [ ] Python virtual environment activated
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] Database migrated (`python manage.py migrate`)
- [ ] Stockfish installed (`stockfish --version`)
- [ ] Test file exists (`test_all_components.py`)
- [ ] Test runner exists (`run_tests.py`)
- [ ] Run tests (`python run_tests.py`)
- [ ] Review results
- [ ] Document findings
- [ ] Plan fine-tuning

## Version Information

- **Django:** 4.2+
- **Django REST Framework:** 3.14+
- **Pytest:** 7.0+
- **Python:** 3.8+
- **Stockfish:** 14+

---

**Ready to run tests?** Execute:
```bash
cd /home/darkhacker/Desktop/Projects/Schess/backend
python run_tests.py
```

# Schess Unit Test Runner Guide

This guide explains how to run all the unit tests for the Schess chess analysis system.

## Quick Start

There are two ways to run the tests:

### Option 1: Python Test Runner (Recommended)
```bash
cd /home/darkhacker/Desktop/Projects/Schess/backend
python run_tests.py
```

This runs all test suites with:
- Color-coded output (Green = Pass, Red = Fail)
- Progress indicators
- Summary statistics
- Pass/fail rate calculation

### Option 2: Direct Pytest
```bash
cd /home/darkhacker/Desktop/Projects/Schess/backend
pytest test_all_components.py -v
```

For specific test class:
```bash
pytest test_all_components.py::TestStockfishPositionAnalysis -v
```

For specific test:
```bash
pytest test_all_components.py::TestStockfishPositionAnalysis::test_analyze_position_starting_position -v
```

## Test Coverage

### Backend Tests (9 test classes, 40+ tests)

#### 1. StockfishService Position Analysis (9 tests)
- `test_analyze_position_starting_position` - Validates starting FEN analysis
- `test_analyze_position_white_advantage` - Tests advantage detection
- `test_analyze_position_black_advantage` - Tests Black advantage
- `test_analyze_position_invalid_fen` - Error handling
- `test_position_metrics_structure` - Metrics format validation
- `test_analyze_position_depth_variation` - Depth handling
- `test_analyze_position_has_best_move` - Best move detection
- `test_analyze_position_phase_detection` - Game phase detection

#### 2. StockfishService Move Evaluation (5 tests)
- `test_evaluate_move_valid_move` - Valid move evaluation
- `test_evaluate_move_blunder` - Blunder detection
- `test_evaluate_move_illegal` - Illegal move handling
- `test_evaluate_move_cp_loss_calculation` - Centipawn loss calculation
- Tests move quality assessment

#### 3. Move Classification Thresholds (5 tests)
- `test_classify_excellent_move` - cp_loss < 15
- `test_classify_good_move` - 15 <= cp_loss < 50
- `test_classify_inaccuracy` - 50 <= cp_loss < 150
- `test_classify_mistake` - 150 <= cp_loss < 300
- `test_threshold_boundaries` - Threshold validation

#### 4. StockfishService Game Analysis (5 tests)
- `test_analyze_game_valid_pgn` - Full game analysis
- `test_analyze_game_summary_structure` - Summary format
- `test_analyze_game_move_breakdown` - Individual move analysis
- `test_analyze_game_invalid_pgn` - Error handling
- `test_analyze_game_accuracy_calculation` - Accuracy metrics

#### 5. REST API Endpoints (6 tests)
- `test_analyze_position_endpoint_exists` - Endpoint validation
- `test_evaluate_move_endpoint_structure` - Parameter validation
- `test_game_analysis_endpoint_structure` - Endpoint structure
- `test_api_requires_valid_parameters` - Parameter validation
- `test_api_response_structure` - Response format

#### 6. Puzzle Model (6 tests)
- `test_puzzle_creation_with_eco` - ECO code field
- `test_puzzle_eco_field_exists` - Field existence
- `test_puzzle_eco_code_filtering` - Database filtering
- `test_puzzle_nullable_eco_code` - Backward compatibility
- `test_puzzle_model_complete` - All fields present

#### 7. Serializers (4 tests)
- `test_position_analysis_request_valid` - Request validation
- `test_position_analysis_request_missing_fen` - Error validation
- `test_move_evaluation_request_valid` - Move request validation
- `test_game_analysis_request_valid` - Game request validation

#### 8. Integration Workflows (2 tests)
- `test_puzzle_creation_and_analysis` - Complete workflow
- `test_game_analysis_workflow` - Game analysis workflow

#### 9. System Configuration (3 tests)
- `test_stockfish_service_initialization` - Service initialization
- `test_django_apps_configured` - App configuration
- `test_database_connectivity` - Database access

## Prerequisites

Before running tests, ensure:

1. **Python environment activated:**
```bash
cd /home/darkhacker/Desktop/Projects/Schess
source .venv/bin/activate
```

2. **All dependencies installed:**
```bash
cd backend
pip install -r requirements.txt
```

3. **Database migrated:**
```bash
python manage.py migrate
```

4. **Stockfish installed** (for full test suite):
```bash
# Ubuntu/Debian
sudo apt-get install stockfish

# macOS
brew install stockfish

# Or download from https://stockfishchess.org/download/
```

## Expected Output

When tests pass, you'll see:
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
...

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

## Test File Structure

```
backend/
├── test_all_components.py      # Main test file (550+ lines, 40+ tests)
├── run_tests.py                # Python test runner script
├── apps/
│   ├── analysis/
│   │   ├── services/
│   │   │   └── stockfish_service.py    # Service being tested
│   │   ├── views.py                    # API endpoints
│   │   └── serializers.py              # Serializers
│   └── puzzles/
│       └── models.py                   # Puzzle model
└── manage.py
```

## Troubleshooting

### Tests fail due to Stockfish not found
- Install Stockfish (see Prerequisites)
- Or skip by running: `pytest test_all_components.py -v -k "not game_analysis"`

### Database connection errors
- Ensure PostgreSQL is running
- Check database credentials in `settings.py`
- Run migrations: `python manage.py migrate`

### Import errors
- Verify Python environment is activated
- Check Django settings: `export DJANGO_SETTINGS_MODULE=schess_backend.settings`
- Reinstall dependencies: `pip install -r requirements.txt`

### Module 'django' not found
```bash
# Reinstall dependencies
pip install django djangorestframework python-chess psycopg2-binary
```

## Fine-tuning After UAT

After User Acceptance Testing (UAT), you can:

1. **Fine-tune thresholds** in `TestMoveClassificationThresholds`
2. **Adjust depth settings** in test fixtures
3. **Add specific test cases** for discovered edge cases
4. **Modify serializer validation** based on feedback

Example: Updating classification thresholds
```python
# In test_all_components.py
thresholds = {
    'excellent': 15,      # Can adjust these
    'good': 50,
    'inaccuracy': 150,
    'mistake': 300
}
```

## Test Execution Examples

### Run all tests
```bash
python run_tests.py
```

### Run specific test class
```bash
pytest test_all_components.py::TestStockfishPositionAnalysis -v
```

### Run with coverage
```bash
pytest test_all_components.py --cov=apps --cov-report=html
```

### Run with detailed output
```bash
pytest test_all_components.py -vv --tb=long
```

### Run tests matching pattern
```bash
pytest test_all_components.py -k "position" -v
```

## Continuous Integration

To run tests in CI/CD pipeline:

```bash
#!/bin/bash
cd /home/darkhacker/Desktop/Projects/Schess/backend
source ../.venv/bin/activate
python manage.py migrate
python run_tests.py
```

## Contact & Support

For issues or questions about testing, refer to:
- `STOCKFISH_GUIDE.md` - Stockfish service details
- `README_ANALYSIS_SYSTEM.md` - System architecture
- `examples_stockfish_usage.py` - Working examples

#!/usr/bin/env python
"""
Schess Unit Test Runner - Python Version
Runs comprehensive tests for all components
Usage: python run_tests.py
"""

import sys
import os
import subprocess
from pathlib import Path

# Colors for terminal output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*50}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*50}{Colors.ENDC}\n")

def print_test(name, status, duration=None):
    if status == "PASS":
        symbol = f"{Colors.GREEN}✓{Colors.ENDC}"
        color = Colors.GREEN
    elif status == "FAIL":
        symbol = f"{Colors.RED}✗{Colors.ENDC}"
        color = Colors.RED
    elif status == "SKIP":
        symbol = f"{Colors.YELLOW}⊘{Colors.ENDC}"
        color = Colors.YELLOW
    else:
        symbol = "→"
        color = Colors.BLUE
    
    duration_str = f" ({duration}s)" if duration else ""
    print(f"{symbol} {color}{name}{Colors.ENDC}{duration_str}")

def run_command(cmd, description):
    """Run shell command and return success status."""
    print_test(description, "RUN")
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=180
        )
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", "Timeout"
    except Exception as e:
        return False, "", str(e)

def main():
    # Setup paths
    backend_dir = Path("/home/darkhacker/Desktop/Projects/Schess/backend")
    venv_path = backend_dir.parent / ".venv" / "bin" / "python"
    
    # Ensure we're in backend directory
    os.chdir(backend_dir)
    
    print_header("Schess Comprehensive Unit Test Suite")
    
    # Test statistics
    tests = []
    passed = 0
    failed = 0
    skipped = 0
    
    # ========================================================================
    # BACKEND TESTS
    # ========================================================================
    
    print_header("Backend Component Tests")
    
    # Test 1: StockfishService Position Analysis
    success, stdout, stderr = run_command(
        f"{venv_path} -m pytest -q -k TestStockfishPositionAnalysis test_all_components.py",
        "StockfishService Position Analysis"
    )
    if success:
        print_test("Position analysis tests", "PASS")
        passed += 1
    else:
        print_test("Position analysis tests", "FAIL")
        print(f"  Error: {stderr[:100]}")
        failed += 1
    tests.append(("Position Analysis", success))
    
    # Test 2: StockfishService Move Evaluation
    success, stdout, stderr = run_command(
        f"{venv_path} -m pytest -q -k TestStockfishMoveEvaluation test_all_components.py",
        "StockfishService Move Evaluation"
    )
    if success:
        print_test("Move evaluation tests", "PASS")
        passed += 1
    else:
        print_test("Move evaluation tests", "FAIL")
        print(f"  Error: {stderr[:100]}")
        failed += 1
    tests.append(("Move Evaluation", success))
    
    # Test 3: Move Classification Thresholds
    success, stdout, stderr = run_command(
        f"{venv_path} -m pytest -q -k TestMoveClassificationThresholds test_all_components.py",
        "Move Classification Thresholds"
    )
    if success:
        print_test("Classification threshold tests", "PASS")
        passed += 1
    else:
        print_test("Classification threshold tests", "FAIL")
        print(f"  Error: {stderr[:100]}")
        failed += 1
    tests.append(("Classification Thresholds", success))
    
    # Test 4: StockfishService Game Analysis
    success, stdout, stderr = run_command(
        f"{venv_path} -m pytest -q -k TestStockfishGameAnalysis test_all_components.py",
        "StockfishService Game Analysis"
    )
    if success:
        print_test("Game analysis tests", "PASS")
        passed += 1
    else:
        print_test("Game analysis tests", "FAIL")
        print(f"  Error: {stderr[:100]}")
        failed += 1
    tests.append(("Game Analysis", success))
    
    # ========================================================================
    # API ENDPOINT TESTS
    # ========================================================================
    
    print_header("API Endpoint Tests")
    
    # Test 5: Analysis API Endpoints
    success, stdout, stderr = run_command(
        f"{venv_path} -m pytest -q -k TestAnalysisAPIEndpoints test_all_components.py",
        "REST API Endpoints"
    )
    if success:
        print_test("API endpoint tests", "PASS")
        passed += 1
    else:
        print_test("API endpoint tests", "FAIL")
        print(f"  Error: {stderr[:100]}")
        failed += 1
    tests.append(("API Endpoints", success))
    
    # ========================================================================
    # DATABASE TESTS
    # ========================================================================
    
    print_header("Database & Model Tests")
    
    # Test 6: Puzzle Model with ECO Code
    success, stdout, stderr = run_command(
        f"{venv_path} -m pytest -q -k TestPuzzleModel test_all_components.py",
        "Puzzle Model with ECO Code Support"
    )
    if success:
        print_test("Puzzle model tests", "PASS")
        passed += 1
    else:
        print_test("Puzzle model tests", "FAIL")
        print(f"  Error: {stderr[:100]}")
        failed += 1
    tests.append(("Puzzle Model", success))
    
    # ========================================================================
    # SERIALIZER TESTS
    # ========================================================================
    
    print_header("Serializer Tests")
    
    # Test 7: Analysis Serializers
    success, stdout, stderr = run_command(
        f"{venv_path} -m pytest -q -k TestAnalysisSerializers test_all_components.py",
        "Request/Response Serializers"
    )
    if success:
        print_test("Serializer tests", "PASS")
        passed += 1
    else:
        print_test("Serializer tests", "FAIL")
        print(f"  Error: {stderr[:100]}")
        failed += 1
    tests.append(("Serializers", success))
    
    # ========================================================================
    # INTEGRATION TESTS
    # ========================================================================
    
    print_header("Integration Workflow Tests")
    
    # Test 8: Puzzle Analysis Workflow
    success, stdout, stderr = run_command(
        f"{venv_path} -m pytest -q -k TestPuzzleAnalysisWorkflow test_all_components.py",
        "Puzzle Analysis Workflow"
    )
    if success:
        print_test("Puzzle workflow tests", "PASS")
        passed += 1
    else:
        print_test("Puzzle workflow tests", "FAIL")
        print(f"  Error: {stderr[:100]}")
        failed += 1
    tests.append(("Puzzle Workflow", success))
    
    # Test 9: System Configuration
    success, stdout, stderr = run_command(
        f"{venv_path} -m pytest -q -k TestSystemConfiguration test_all_components.py",
        "System Configuration & Setup"
    )
    if success:
        print_test("Configuration tests", "PASS")
        passed += 1
    else:
        print_test("Configuration tests", "FAIL")
        print(f"  Error: {stderr[:100]}")
        failed += 1
    tests.append(("Configuration", success))
    
    # ========================================================================
    # RUN ALL TESTS TOGETHER
    # ========================================================================
    
    print_header("Complete Test Suite")
    
    success, stdout, stderr = run_command(
        f"{venv_path} -m pytest test_all_components.py -v --tb=short",
        "All Tests (Complete Suite)"
    )
    
    # Count results from pytest output
    if "passed" in stdout:
        # Extract test count from pytest output
        import re
        match = re.search(r"(\d+) passed", stdout)
        if match:
            total_passed = int(match.group(1))
            print_test(f"Total tests executed: {total_passed}", "INFO")
    
    # ========================================================================
    # EXAMPLE SCRIPTS
    # ========================================================================
    
    print_header("Example Scripts")
    
    # Test 10: Run Examples
    success, stdout, stderr = run_command(
        f"{venv_path} examples_stockfish_usage.py",
        "7 Comprehensive Examples"
    )
    if success:
        print_test("Example scripts", "PASS")
        passed += 1
    else:
        print_test("Example scripts", "FAIL (Stockfish might not be installed)")
        skipped += 1
    tests.append(("Examples", success))
    
    # ========================================================================
    # SUMMARY
    # ========================================================================
    
    print_header("Test Summary")
    
    print(f"\n{Colors.BOLD}Test Results:{Colors.ENDC}")
    for test_name, result in tests:
        status = f"{Colors.GREEN}PASS{Colors.ENDC}" if result else f"{Colors.RED}FAIL{Colors.ENDC}"
        print(f"  {test_name:.<40} {status}")
    
    total = len(tests)
    passed = sum(1 for _, result in tests if result)
    failed = total - passed
    
    print(f"\n{Colors.BOLD}Statistics:{Colors.ENDC}")
    print(f"  Total Test Suites:  {total}")
    print(f"  {Colors.GREEN}Passed:{Colors.ENDC}  {passed}")
    print(f"  {Colors.RED}Failed:{Colors.ENDC}  {failed}")
    
    success_rate = (passed / total * 100) if total > 0 else 0
    print(f"  Success Rate:       {success_rate:.1f}%")
    
    # Final status
    print(f"\n{Colors.BOLD}{'='*50}{Colors.ENDC}")
    if failed == 0:
        print(f"{Colors.GREEN}{Colors.BOLD}✓ All tests passed!{Colors.ENDC}")
        print(f"{Colors.BOLD}{'='*50}{Colors.ENDC}\n")
        return 0
    else:
        print(f"{Colors.RED}{Colors.BOLD}✗ Some tests failed!{Colors.ENDC}")
        print(f"{Colors.BOLD}{'='*50}{Colors.ENDC}\n")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)

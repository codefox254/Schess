#!/bin/bash
##############################################################################
# Schess Quick Test Runner
# Fast command to run all tests immediately
# Usage: bash quick_test.sh
##############################################################################

set -e

PROJECT_ROOT="/home/darkhacker/Desktop/Projects/Schess"
BACKEND_DIR="$PROJECT_ROOT/backend"
VENV_PYTHON="$PROJECT_ROOT/.venv/bin/python"

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
BOLD='\033[1m'
NC='\033[0m'

echo -e "\n${BOLD}${BLUE}Schess Unit Test Suite${NC}"
echo -e "${BOLD}${BLUE}========================${NC}\n"

# Change to backend directory
cd "$BACKEND_DIR"

# Run migrations
echo -e "${BOLD}Setting up database...${NC}"
"$VENV_PYTHON" manage.py migrate --noinput > /dev/null 2>&1 || true

# Run all tests
echo -e "${BOLD}Running tests...${NC}\n"
"$VENV_PYTHON" -m pytest test_all_components.py -v --tb=short

# Check result
if [ $? -eq 0 ]; then
    echo -e "\n${GREEN}${BOLD}✓ All tests passed!${NC}"
    exit 0
else
    echo -e "\n${RED}${BOLD}✗ Some tests failed!${NC}"
    exit 1
fi

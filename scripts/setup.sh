#!/bin/bash
# Setup script for Limitless Journal

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo "=== Limitless Journal Setup ==="
echo "Project directory: $PROJECT_DIR"
echo ""

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "Python version: $PYTHON_VERSION"

if [[ "$PYTHON_VERSION" < "3.11" ]]; then
    echo "Error: Python 3.11+ is required"
    exit 1
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo ""
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "Please edit .env file and add your API keys"
fi

# Create logs directory
mkdir -p logs/limitless-journal

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Next steps:"
echo "1. Edit .env file and add your API keys:"
echo "   - LIMITLESS_API_KEY"
echo "   - GEMINI_API_KEY"
echo ""
echo "2. Test the application:"
echo "   source venv/bin/activate"
echo "   python src/main.py"
echo ""
echo "3. To set up the daily schedule (6:00 AM):"
echo "   ./scripts/install-launchd.sh"

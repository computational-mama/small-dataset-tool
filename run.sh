#!/bin/bash
# Quick start script for Feminist LM Dataset Tool

set -e

echo "🌱 Feminist LM Dataset Tool - Starting..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install/upgrade dependencies
echo "Installing dependencies..."
pip install -q -r requirements.txt

# Check if config exists
if [ ! -f "config.yaml" ]; then
    echo ""
    echo "⚠️  config.yaml not found. Creating from template..."
    cp config.yaml.example config.yaml
    chmod 600 config.yaml  # Restrict permissions for security
    echo ""
    echo "📝 Edit config.yaml to add your Anthropic API key (optional)"
    echo "   The tool works without it, but AI suggestions won't be available."
    echo "   Alternative: Set ANTHROPIC_API_KEY environment variable"
    echo ""
else
    # Set restrictive permissions if not already set
    chmod 600 config.yaml 2>/dev/null || true
fi

# Create data directory if needed
mkdir -p data

echo ""
echo "✓ Setup complete!"
echo ""
echo "Starting server at http://localhost:8000"
echo ""
echo "📖 Sample dataset available: sample_dataset.jsonl"
echo "   Upload it through the web interface to start annotating"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the application
python main.py

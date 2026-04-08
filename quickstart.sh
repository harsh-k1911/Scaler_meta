#!/bin/bash

# Quick start script for Cancer Detective Environment

echo "=================================================="
echo "Early Cancer Detective - Quick Start"
echo "=================================================="
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version

# Install dependencies
echo ""
echo "Installing dependencies..."
pip3 install -q -r requirements.txt

# Run validation tests
echo ""
echo "Running validation tests..."
PYTHONPATH=$(pwd) python3 tests/test_basic.py

# Run baseline agent
echo ""
echo "Running baseline agent..."
echo ""
python3 baseline.py

echo ""
echo "=================================================="
echo "Setup complete! You're ready to build your agent."
echo "=================================================="
echo ""
echo "Next steps:"
echo "  1. Check examples/custom_agent.py for agent template"
echo "  2. Implement your own agent logic"
echo "  3. Evaluate with: python3 -c 'from src.grader import grade_agent; ...'"
echo ""

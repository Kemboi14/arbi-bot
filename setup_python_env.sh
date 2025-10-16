#!/bin/bash
# Setup Python 3.12 environment for Arbitek Bot

set -e

echo "🐍 Setting up Python 3.12 environment..."

# Add pyenv to PATH
export PATH="$HOME/.pyenv/bin:$PATH"
eval "$(pyenv init -)"
eval "$(pyenv virtualenv-init -)"

# Set Python 3.12 as local version
cd /home/nicksonkipkogei/Bot/arbitek-bot
pyenv local 3.12.0

# Create virtual environment
echo "📦 Creating virtual environment..."
python -m venv venv

# Activate and upgrade pip
echo "⬆️  Upgrading pip..."
source venv/bin/activate
pip install --upgrade pip setuptools wheel

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "✅ Python environment setup complete!"
echo ""
echo "To activate the environment, run:"
echo "  source venv/bin/activate"
echo ""

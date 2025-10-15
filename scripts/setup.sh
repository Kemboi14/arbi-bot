#!/bin/bash
# Arbitek Bot - Initial Setup Script
# Sets up the development environment

set -e

echo "🔧 Setting up Arbitek Bot Development Environment"
echo "=================================================="

# Check Python version
echo "🐍 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
required_version="3.11"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Python 3.11+ is required. Found: $python_version"
    exit 1
fi
echo "✅ Python $python_version"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env with your actual credentials"
else
    echo "✅ .env file already exists"
fi

# Create data directories
echo "📁 Creating data directories..."
mkdir -p data/chroma logs

# Initialize git repository if not already initialized
if [ ! -d .git ]; then
    echo "🔧 Initializing git repository..."
    git init
    git add .
    git commit -m "Initial LangGraph Arbitek Bot setup"
    echo "✅ Git repository initialized"
else
    echo "✅ Git repository already initialized"
fi

echo ""
echo "=================================================="
echo "✨ Setup Complete!"
echo "=================================================="
echo ""
echo "📝 Next Steps:"
echo ""
echo "1. Edit .env file with your credentials:"
echo "   - NOVITA_API_KEY"
echo "   - SUPABASE_URL and SUPABASE_KEY"
echo "   - REDIS_URL (if using external Redis)"
echo "   - JWT_SECRET_KEY"
echo ""
echo "2. Set up Supabase database:"
echo "   - Run the SQL in config/supabase_schema.sql"
echo "   - In your Supabase SQL editor"
echo ""
echo "3. Start the system:"
echo "   - Local development: uvicorn arbitek.api.app:app --reload"
echo "   - Full stack: ./scripts/run_all.sh"
echo ""
echo "4. Test the workflow:"
echo "   python -m arbitek.workflow.run --task validate_market_risk --amount 15000"
echo ""

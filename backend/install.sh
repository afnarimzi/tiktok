#!/bin/bash

echo "🚀 Installing TikTok Analytics Dashboard Backend"
echo "================================================"

# Check Python version
python3 --version
if [ $? -ne 0 ]; then
    echo "❌ Python 3 is required but not installed"
    exit 1
fi

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️ Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📚 Installing dependencies..."
pip install -r requirements.txt

# Create directories
echo "📁 Creating directories..."
mkdir -p logs
mkdir -p data
mkdir -p static/images

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "⚙️ Creating .env file..."
    cat > .env << EOF
# API Configuration
SECRET_KEY=your-secret-key-change-this-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=60
CORS_ORIGIN=http://localhost:5173

# Scrape Creators API
SCRAPE_CREATORS_API_KEY=your_api_key_here

# Scheduler
SCHEDULER_ENABLED=true
EOF
    echo "📝 Created .env file - please update with your API key"
fi

# Test the installation
echo "🧪 Testing installation..."
python test_backend.py

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Installation completed successfully!"
    echo ""
    echo "🚀 To start the server:"
    echo "   source venv/bin/activate"
    echo "   python main.py"
    echo ""
    echo "📖 API Documentation: http://localhost:8000/docs"
    echo ""
    echo "👥 Demo users:"
    echo "   admin@demo.com / Demo@1234 (admin)"
    echo "   analyst@demo.com / Demo@1234 (analyst)"
    echo "   viewer@demo.com / Demo@1234 (viewer)"
else
    echo "❌ Installation test failed"
    exit 1
fi
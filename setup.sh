#!/bin/bash

echo "🚀 Setting up SIEM Platform..."

# Create directory structure
mkdir -p services/ingestion
mkdir -p services/detection
mkdir -p test
mkdir -p data

# Create Python virtual environment
echo "📦 Creating Python environment..."
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies for both services
echo "📥 Installing ingestion service dependencies..."
pip install --upgrade pip
pip install -r services/ingestion/requirements.txt

echo "📥 Installing detection service dependencies..."
pip install -r services/detection/requirements.txt

echo "📥 Installing test dependencies..."
pip install requests

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Start infrastructure: docker-compose up -d"
echo "2. Wait 30 seconds for services to be ready"
echo "3. Terminal 1 - Start ingestion: source venv/bin/activate && python services/ingestion/main.py"
echo "4. Terminal 2 - Start detection: source venv/bin/activate && python services/detection/main.py"
echo "5. Terminal 3 - Generate logs: source venv/bin/activate && python test/generate-logs.py"
echo "6. Train ML model: curl -X POST http://localhost:8001/train"
echo "7. View alerts: curl http://localhost:8001/alerts"
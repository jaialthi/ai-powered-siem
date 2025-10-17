Enterprise AI-Powered SIEM Platform
Security Information and Event Management system with ML-based anomaly detection.

Architecture
Logs → Ingestion → Detection Engine (ML) → Alerts
         ↓              ↓
       Kafka         Elasticsearch
         ↓              ↓
       Redis         PostgreSQL
Quick Start
bash
# 1. Run setup (creates venv, installs all dependencies)
chmod +x setup.sh
./setup.sh

# 2. Start infrastructure
docker-compose up -d

# 3. Wait 30 seconds, verify Elasticsearch is ready
curl http://localhost:9200/_cluster/health

# 4. Start ingestion service (Terminal 1)
source venv/bin/activate
python services/ingestion/main.py

# 5. Start detection engine (Terminal 2)
source venv/bin/activate
python services/detection/main.py

# 6. Generate test logs (Terminal 3)
source venv/bin/activate
python test/generate-logs.py

# 7. Train ML model (after ~1 minute of logs)
curl -X POST http://localhost:8001/train

# 8. View detected anomalies
curl http://localhost:8001/alerts
Services
Ingestion API (port 8000) - Log collection and normalization
Detection Engine (port 8001) - ML anomaly detection + rules
Elasticsearch (port 9200) - Log storage
Kafka (port 9092) - Event streaming
Redis (port 6379) - Caching
PostgreSQL (port 5432) - Metadata
API Endpoints
Ingestion Service (8000)
bash
# Ingest a log
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "source": "firewall",
    "event_type": "network",
    "severity": "critical",
    "message": "Connection blocked from 192.168.1.100",
    "metadata": {"hostname": "fw-01"}
  }'

# Get ingestion stats
curl http://localhost:8000/stats
Detection Engine (8001)
bash
# Train ML model
curl -X POST http://localhost:8001/train

# Get recent alerts
curl http://localhost:8001/alerts

# Get detection statistics
curl http://localhost:8001/stats

# Search all logs
curl http://localhost:9200/logs/_search?pretty
ML Detection Features
Isolation Forest Anomaly Detection:

Learns normal behavior patterns
Scores events 0-100 (higher = more anomalous)
Alerts on scores > 70
Behavioral Rules:

Brute force detection (5+ failed logins)
SQL injection attempts
Port scanning activity
Suspicious process execution
Stop Everything
bash
# Stop services (Ctrl+C in each terminal)

# Stop Docker containers
docker-compose down

# Remove all data (fresh start)
docker-compose down -v
Troubleshooting
Port already in use:

bash
lsof -ti:8000 | xargs kill -9
lsof -ti:8001 | xargs kill -9
Reset everything:

bash
docker-compose down -v
rm -rf venv
./setup.sh
docker-compose up -d
Project Structure
siem-platform/
├── docker-compose.yml          # Infrastructure
├── setup.sh                    # Setup script
├── services/
│   ├── ingestion/             # Log collection
│   │   ├── main.py
│   │   └── requirements.txt
│   └── detection/             # ML detection
│       ├── main.py
│       └── requirements.txt
└── test/
    └── generate-logs.py       # Test data generator
Next Phase
 Web dashboard (React + real-time updates)
 Threat intelligence integration
 Advanced ML models (LSTM, Autoencoders)
 Automated response playbooks

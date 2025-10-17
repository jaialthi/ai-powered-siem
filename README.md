# Enterprise SIEM Platform

AI-powered Security Information and Event Management system built from scratch.

## Architecture

```
Logs → Ingestion API → Kafka (streaming) → Elasticsearch (storage)
                     ↓
                   Redis (caching/stats)
```

## Quick Start

```bash
# 1. Run setup
chmod +x setup.sh
./setup.sh

# 2. Start infrastructure
docker-compose up -d

# 3. Wait for services (check health)
curl http://localhost:9200/_cluster/health

# 4. Start ingestion service (in one terminal)
source venv/bin/activate
python services/ingestion/main.py

# 5. Generate test logs (in another terminal)
source venv/bin/activate
python test/generate_logs.py
```

## API Endpoints

**Ingest logs:**
```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "source": "firewall",
    "event_type": "network",
    "severity": "critical",
    "message": "Connection blocked from 192.168.1.100",
    "metadata": {"hostname": "fw-01"}
  }'
```

**Get stats:**
```bash
curl http://localhost:8000/stats
```

**Search logs in Elasticsearch:**
```bash
curl http://localhost:9200/logs/_search?pretty
```

## Services

- **Elasticsearch**: http://localhost:9200 - Log storage
- **Kafka**: localhost:9092 - Event streaming  
- **Redis**: localhost:6379 - Caching
- **PostgreSQL**: localhost:5432 - Metadata (user: siem, pass: siem123)
- **Ingestion API**: http://localhost:8000 - Log ingestion

## Stop Everything

```bash
# Stop Docker services
docker-compose down

# Remove all data (fresh start)
docker-compose down -v
```

## Next Phase

- [ ] Add detection engine with rules
- [ ] Build ML anomaly detection
- [ ] Create web dashboard
- [ ] Add threat intelligence integration
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import datetime
from typing import Dict, Any, Optional
import json
from elasticsearch import Elasticsearch
from kafka import KafkaProducer
import redis
import uvicorn
import requests

app = FastAPI(title="SIEM Log Ingestion Service")

# Connections
es = Elasticsearch(['http://localhost:9200'])
kafka_producer = KafkaProducer(
    bootstrap_servers=['localhost:9092'],
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)
redis_client = redis.Redis(host='localhost', port=6379, decode_responses=True)

class LogEvent(BaseModel):
    source: str
    event_type: str
    severity: str
    message: str
    metadata: Optional[Dict[str, Any]] = {}

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "ingestion"}

@app.post("/ingest")
async def ingest_log(event: LogEvent):
    """Main ingestion endpoint - receives logs and processes them"""
    
    # Normalize the log event
    normalized_event = {
        "timestamp": datetime.utcnow().isoformat(),
        "source": event.source,
        "event_type": event.event_type,
        "severity": event.severity,
        "message": event.message,
        "metadata": event.metadata
    }
    
    # Send to Kafka for streaming processing
    kafka_producer.send('raw-logs', normalized_event)
    
    # Store in Elasticsearch for searching
    es.index(index='logs', document=normalized_event)
    
    # Cache recent event count in Redis
    cache_key = f"events:{event.source}:count"
    redis_client.incr(cache_key)
    redis_client.expire(cache_key, 3600)  # 1 hour TTL
    
    # Track frequency for anomaly detection
    freq_key = f"freq:{event.source}:1h"
    redis_client.incr(freq_key)
    redis_client.expire(freq_key, 3600)
    
    # Send to detection engine for analysis
    try:
        response = requests.post(
            "http://localhost:8001/analyze",
            json=normalized_event,
            timeout=2
        )
    except:
        pass  # Detection engine optional, don't block ingestion
    
    return {
        "status": "ingested",
        "event_id": normalized_event["timestamp"]
    }

@app.get("/stats")
def get_stats():
    """Get basic ingestion statistics"""
    sources = ["firewall", "webapp", "endpoint", "network"]
    stats = {}
    
    for source in sources:
        count = redis_client.get(f"events:{source}:count") or 0
        stats[source] = int(count)
    
    return stats

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
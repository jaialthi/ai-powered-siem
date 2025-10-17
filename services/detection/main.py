from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timedelta
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from elasticsearch import Elasticsearch
import redis
import json
import uvicorn
from collections import defaultdict

app = FastAPI(title="SIEM Detection Engine")

# Enable CORS for dashboard
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

es = Elasticsearch(['http://localhost:9200'])
redis_client = redis.Redis(host='localhost', port=6379, decode_responses=True)

# ML Models
isolation_forest = None
scaler = StandardScaler()
is_trained = False

def extract_features(event):
    """Extract numerical features from log event for ML"""
    features = []
    
    # Time-based features
    hour = datetime.fromisoformat(event['timestamp']).hour
    features.append(hour)
    features.append(1 if 0 <= hour <= 6 else 0)  # Night time flag
    
    # Event type encoding
    event_types = ['network', 'authentication', 'process', 'file']
    features.extend([1 if event.get('event_type') == et else 0 for et in event_types])
    
    # Severity encoding
    severity_map = {'info': 1, 'warning': 2, 'critical': 3}
    features.append(severity_map.get(event.get('severity', 'info'), 1))
    
    # Source encoding
    sources = ['firewall', 'webapp', 'endpoint', 'network']
    features.extend([1 if event.get('source') == src else 0 for src in sources])
    
    # Frequency features - how often this source sends events
    source_key = f"freq:{event.get('source')}:1h"
    freq = int(redis_client.get(source_key) or 0)
    features.append(min(freq / 100.0, 1.0))  # Normalize
    
    return np.array(features).reshape(1, -1)

def train_model():
    """Train anomaly detection model on historical data"""
    global isolation_forest, scaler, is_trained
    
    # Fetch recent logs for training
    query = {
        "query": {"match_all": {}},
        "size": 1000,
        "sort": [{"timestamp": {"order": "desc"}}]
    }
    
    result = es.search(index='logs', body=query)
    
    if result['hits']['total']['value'] < 50:
        return False
    
    # Extract features from all events
    feature_matrix = []
    for hit in result['hits']['hits']:
        event = hit['_source']
        features = extract_features(event)
        feature_matrix.append(features.flatten())
    
    X = np.array(feature_matrix)
    
    # Train models
    scaler.fit(X)
    X_scaled = scaler.transform(X)
    
    isolation_forest = IsolationForest(
        contamination=0.1,  # Expect 10% anomalies
        random_state=42,
        n_estimators=100
    )
    isolation_forest.fit(X_scaled)
    
    is_trained = True
    return True

def calculate_anomaly_score(event):
    """Calculate anomaly score for a single event"""
    if not is_trained:
        return 0.0
    
    features = extract_features(event)
    features_scaled = scaler.transform(features)
    
    # Get anomaly score from Isolation Forest (-1 = anomaly, 1 = normal)
    prediction = isolation_forest.predict(features_scaled)[0]
    score = isolation_forest.score_samples(features_scaled)[0]
    
    # Convert to 0-100 scale (higher = more anomalous)
    anomaly_score = int((1 - (score + 0.5)) * 100)
    anomaly_score = max(0, min(100, anomaly_score))
    
    return anomaly_score

def detect_behavioral_anomalies(event):
    """Rule-based behavioral detection"""
    anomalies = []
    
    # Failed login patterns
    if 'failed login' in event.get('message', '').lower():
        key = f"failed_login:{event.get('metadata', {}).get('hostname', 'unknown')}"
        count = redis_client.incr(key)
        redis_client.expire(key, 300)  # 5 min window
        
        if count > 5:
            anomalies.append({
                'type': 'brute_force',
                'severity': 'critical',
                'description': f'Multiple failed logins detected: {count} attempts'
            })
    
    # SQL injection detection
    if 'sql' in event.get('message', '').lower() and 'injection' in event.get('message', '').lower():
        anomalies.append({
            'type': 'sql_injection',
            'severity': 'critical',
            'description': 'SQL injection attempt detected'
        })
    
    # Port scan detection
    if 'port scan' in event.get('message', '').lower():
        anomalies.append({
            'type': 'port_scan',
            'severity': 'warning',
            'description': 'Port scanning activity detected'
        })
    
    # Suspicious process execution
    suspicious_processes = ['powershell.exe', 'cmd.exe', 'malware.exe']
    message = event.get('message', '').lower()
    for proc in suspicious_processes:
        if proc in message:
            anomalies.append({
                'type': 'suspicious_process',
                'severity': 'warning',
                'description': f'Suspicious process detected: {proc}'
            })
    
    return anomalies

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "ml_trained": is_trained
    }

@app.post("/train")
def train():
    """Trigger model training"""
    success = train_model()
    return {
        "status": "trained" if success else "insufficient_data",
        "message": "Model trained successfully" if success else "Need at least 50 events to train"
    }

@app.post("/analyze")
async def analyze_event(event: dict):
    """Analyze a single event for anomalies"""
    
    # Calculate ML-based anomaly score
    ml_score = calculate_anomaly_score(event)
    
    # Detect rule-based anomalies
    behavioral_anomalies = detect_behavioral_anomalies(event)
    
    # Determine if this is an alert-worthy event
    is_anomaly = ml_score > 70 or len(behavioral_anomalies) > 0
    
    result = {
        "event_id": event.get('timestamp'),
        "ml_anomaly_score": ml_score,
        "is_anomaly": is_anomaly,
        "behavioral_detections": behavioral_anomalies,
        "risk_level": "high" if ml_score > 80 else "medium" if ml_score > 50 else "low"
    }
    
    # Store alert if anomaly detected
    if is_anomaly:
        alert = {
            "timestamp": datetime.utcnow().isoformat(),
            "event": event,
            "analysis": result
        }
        es.index(index='alerts', document=alert)
        
        # Cache recent alert count
        redis_client.incr("alert_count:total")
        redis_client.expire("alert_count:total", 3600)
    
    return result

@app.get("/alerts")
def get_alerts(limit: int = 20):
    """Get recent alerts"""
    query = {
        "query": {"match_all": {}},
        "size": limit,
        "sort": [{"timestamp": {"order": "desc"}}]
    }
    
    result = es.search(index='alerts', body=query)
    alerts = [hit['_source'] for hit in result['hits']['hits']]
    
    return {
        "total": result['hits']['total']['value'],
        "alerts": alerts
    }

@app.get("/stats")
def get_stats():
    """Get detection statistics"""
    alert_count = redis_client.get("alert_count:total") or 0
    
    return {
        "total_alerts": int(alert_count),
        "ml_trained": is_trained,
        "models_active": ["isolation_forest", "behavioral_rules"]
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
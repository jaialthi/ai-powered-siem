import requests
import random
import time
from datetime import datetime

# Sample log templates for testing
FIREWALL_EVENTS = [
    "Connection blocked from {ip} to port 22",
    "Allowed HTTPS traffic from {ip}",
    "Denied access attempt to {ip}:445",
    "Port scan detected from {ip}"
]

WEBAPP_EVENTS = [
    "Failed login attempt for user {user}",
    "SQL injection attempt detected in parameter 'id'",
    "Successful authentication for {user}",
    "404 error on /admin endpoint"
]

ENDPOINT_EVENTS = [
    "Process created: {process}",
    "File modified: C:\\Windows\\System32\\config",
    "Suspicious PowerShell execution detected",
    "Antivirus detected threat: Trojan.Generic"
]

def generate_ip():
    return f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}"

def generate_log():
    """Generate a random log event"""
    source = random.choice(["firewall", "webapp", "endpoint"])
    
    if source == "firewall":
        message = random.choice(FIREWALL_EVENTS).format(ip=generate_ip())
        event_type = "network"
    elif source == "webapp":
        users = ["admin", "john.doe", "attacker", "guest"]
        message = random.choice(WEBAPP_EVENTS).format(user=random.choice(users))
        event_type = "authentication"
    else:
        processes = ["cmd.exe", "powershell.exe", "malware.exe", "svchost.exe"]
        message = random.choice(ENDPOINT_EVENTS).format(process=random.choice(processes))
        event_type = "process"
    
    severity = random.choice(["info", "warning", "critical"])
    
    return {
        "source": source,
        "event_type": event_type,
        "severity": severity,
        "message": message,
        "metadata": {
            "hostname": f"host-{random.randint(1,10)}",
            "generated": True
        }
    }

def main():
    print("Starting log generator...")
    print("Sending logs to http://localhost:8000/ingest")
    print("Press Ctrl+C to stop\n")
    
    count = 0
    while True:
        log = generate_log()
        
        try:
            response = requests.post("http://localhost:8000/ingest", json=log)
            if response.status_code == 200:
                count += 1
                print(f"[{count}] Sent: {log['source']} - {log['message'][:50]}...")
            else:
                print(f"Error: {response.status_code}")
        except Exception as e:
            print(f"Connection failed: {e}")
            print("Make sure the ingestion service is running!")
            time.sleep(5)
        
        time.sleep(random.uniform(0.5, 2))

if __name__ == "__main__":
    main()
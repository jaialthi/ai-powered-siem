import requests
import time

# Generate malicious activity that should trigger alerts

malicious_events = [
    # Brute force attack - multiple failed logins
    {
        "source": "webapp",
        "event_type": "authentication",
        "severity": "warning",
        "message": "Failed login attempt for user admin",
        "metadata": {"hostname": "web-01", "ip": "203.0.113.100"}
    },
    # SQL injection
    {
        "source": "webapp",
        "event_type": "web_attack",
        "severity": "critical",
        "message": "SQL injection attempt detected in parameter 'id'",
        "metadata": {"hostname": "web-01", "attack_type": "sqli"}
    },
    # Port scan
    {
        "source": "firewall",
        "event_type": "network",
        "severity": "warning",
        "message": "Port scan detected from 198.51.100.50",
        "metadata": {"hostname": "fw-01", "ports_scanned": 1000}
    },
    # Malware execution
    {
        "source": "endpoint",
        "event_type": "process",
        "severity": "critical",
        "message": "Process created: malware.exe",
        "metadata": {"hostname": "workstation-05", "process": "malware.exe"}
    },
    # Suspicious PowerShell
    {
        "source": "endpoint",
        "event_type": "process",
        "severity": "warning",
        "message": "Process created: powershell.exe",
        "metadata": {"hostname": "server-03", "process": "powershell.exe"}
    }
]

print("🚨 Generating malicious activity to trigger alerts...\n")

# Send brute force attempts
for i in range(8):
    response = requests.post("http://localhost:8000/ingest", json=malicious_events[0])
    print(f"[{i+1}] Brute force attempt...")
    time.sleep(0.5)

# Send other attacks
for event in malicious_events[1:]:
    response = requests.post("http://localhost:8000/ingest", json=event)
    print(f"✓ Sent: {event['message'][:60]}...")
    time.sleep(1)

print("\n✅ Malicious activity generated!")
print("Check alerts: curl http://localhost:8001/alerts")
print("Check stats: curl http://localhost:8001/stats")
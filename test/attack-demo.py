import requests
import time
from datetime import datetime

ATTACKER_IP = "203.0.113.666"  # Simulated attacker
TARGET_IP = "10.0.1.50"

print("=" * 70)
print("🎯 SIMULATING ADVANCED PERSISTENT THREAT (APT) ATTACK")
print("=" * 70)
print()

def log_event(phase, event):
    """Send event to SIEM"""
    try:
        response = requests.post("http://localhost:8000/ingest", json=event)
        status = "✓" if response.status_code == 200 else "✗"
        print(f"{status} [{phase}] {event['message']}")
    except Exception as e:
        print(f"✗ Error: {e}")

# PHASE 1: RECONNAISSANCE
print("\n🔍 PHASE 1: RECONNAISSANCE (Attacker scanning network)")
print("-" * 70)
time.sleep(2)

for port in [22, 80, 443, 445, 3389, 8080]:
    log_event("RECON", {
        "source": "firewall",
        "event_type": "network",
        "severity": "warning",
        "message": f"Port scan detected from {ATTACKER_IP} targeting port {port}",
        "metadata": {
            "attacker_ip": ATTACKER_IP,
            "target_ip": TARGET_IP,
            "port": port,
            "attack_phase": "reconnaissance"
        }
    })
    time.sleep(0.3)

print("\n⏳ Attacker analyzing results...")
time.sleep(3)

# PHASE 2: INITIAL COMPROMISE
print("\n💥 PHASE 2: EXPLOITATION (SQL Injection Attack)")
print("-" * 70)
time.sleep(2)

# Multiple SQL injection attempts
sqli_payloads = [
    "' OR '1'='1",
    "admin' --",
    "' UNION SELECT * FROM users--"
]

for payload in sqli_payloads:
    log_event("EXPLOIT", {
        "source": "webapp",
        "event_type": "web_attack",
        "severity": "critical",
        "message": f"SQL injection attempt detected: {payload}",
        "metadata": {
            "attacker_ip": ATTACKER_IP,
            "payload": payload,
            "target_url": "/api/login",
            "attack_phase": "initial_compromise"
        }
    })
    time.sleep(1)

# Failed login attempts (brute force)
print("\n🔐 Brute force authentication attack...")
for i in range(8):
    log_event("EXPLOIT", {
        "source": "webapp",
        "event_type": "authentication",
        "severity": "critical",
        "message": f"Failed login attempt for user 'admin' from {ATTACKER_IP}",
        "metadata": {
            "attacker_ip": ATTACKER_IP,
            "username": "admin",
            "attempt": i + 1,
            "attack_phase": "initial_compromise"
        }
    })
    time.sleep(0.5)

# Successful compromise
log_event("EXPLOIT", {
    "source": "webapp",
    "event_type": "authentication",
    "severity": "critical",
    "message": f"Successful login for user 'admin' from {ATTACKER_IP} - COMPROMISED",
    "metadata": {
        "attacker_ip": ATTACKER_IP,
        "username": "admin",
        "attack_phase": "initial_compromise",
        "compromise": True
    }
})

print("\n⏳ System compromised. Establishing foothold...")
time.sleep(4)

# PHASE 3: LATERAL MOVEMENT
print("\n🔀 PHASE 3: LATERAL MOVEMENT (Attacker moving through network)")
print("-" * 70)
time.sleep(2)

# Suspicious process execution
suspicious_processes = [
    ("powershell.exe", "Encoded command execution detected"),
    ("cmd.exe", "Command shell spawned by web process"),
    ("mimikatz.exe", "Credential dumping tool detected - CRITICAL THREAT"),
    ("psexec.exe", "Remote execution tool detected")
]

for process, description in suspicious_processes:
    log_event("LATERAL", {
        "source": "endpoint",
        "event_type": "process",
        "severity": "critical",
        "message": f"Suspicious process created: {process} - {description}",
        "metadata": {
            "process": process,
            "parent_process": "w3wp.exe",
            "command_line": f"C:\\Windows\\System32\\{process}",
            "attack_phase": "lateral_movement"
        }
    })
    time.sleep(1.5)

# Internal network scanning
log_event("LATERAL", {
    "source": "network",
    "event_type": "network",
    "severity": "warning",
    "message": f"Internal network scan detected from compromised host {TARGET_IP}",
    "metadata": {
        "source_ip": TARGET_IP,
        "scan_type": "internal_recon",
        "attack_phase": "lateral_movement"
    }
})

print("\n⏳ Attacker escalating privileges...")
time.sleep(3)

# PHASE 4: DATA EXFILTRATION
print("\n📤 PHASE 4: DATA EXFILTRATION (Stealing sensitive data)")
print("-" * 70)
time.sleep(2)

# Large data transfer
log_event("EXFIL", {
    "source": "network",
    "event_type": "data_transfer",
    "severity": "critical",
    "message": f"Anomalous large data transfer to external IP {ATTACKER_IP}",
    "metadata": {
        "source_ip": TARGET_IP,
        "destination_ip": ATTACKER_IP,
        "bytes_transferred": 2500000000,  # 2.5 GB
        "protocol": "HTTPS",
        "attack_phase": "exfiltration"
    }
})

time.sleep(1)

# Suspicious file access
sensitive_files = [
    "customer_database.sql",
    "financial_records.xlsx",
    "passwords.txt",
    "api_keys.conf"
]

for file in sensitive_files:
    log_event("EXFIL", {
        "source": "endpoint",
        "event_type": "file_access",
        "severity": "critical",
        "message": f"Unauthorized access to sensitive file: {file}",
        "metadata": {
            "file": file,
            "user": "compromised_account",
            "action": "read",
            "attack_phase": "exfiltration"
        }
    })
    time.sleep(0.8)

# PHASE 5: COVERING TRACKS
print("\n🧹 PHASE 5: COVERING TRACKS (Attacker hiding evidence)")
print("-" * 70)
time.sleep(2)

log_event("COVER", {
    "source": "endpoint",
    "event_type": "security",
    "severity": "critical",
    "message": "Windows Event Log cleared - potential evidence tampering",
    "metadata": {
        "log_type": "Security",
        "cleared_by": "admin",
        "attack_phase": "covering_tracks"
    }
})

time.sleep(1)

log_event("COVER", {
    "source": "endpoint",
    "event_type": "process",
    "severity": "warning",
    "message": "Log deletion tool executed: wevtutil.exe",
    "metadata": {
        "process": "wevtutil.exe",
        "attack_phase": "covering_tracks"
    }
})

print("\n" + "=" * 70)
print("🚨 APT ATTACK SIMULATION COMPLETE")
print("=" * 70)
print()
print("📊 Attack Summary:")
print(f"   • Reconnaissance: Port scanning on 6 ports")
print(f"   • Exploitation: SQL injection + Brute force → SUCCESS")
print(f"   • Lateral Movement: 4 suspicious processes detected")
print(f"   • Data Exfiltration: 2.5GB transferred, 4 sensitive files accessed")
print(f"   • Covering Tracks: Event log tampering detected")
print()
print("💡 Check your SIEM dashboard for real-time alerts!")
print("   Dashboard: http://localhost:3000")
print("   Alerts API: curl http://localhost:8001/alerts")
print()
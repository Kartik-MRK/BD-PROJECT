# 🚀 NODE 1 - PRODUCER SETUP CARD

## Quick Info
- **Purpose:** Publish messages to Kafka topics
- **File:** `node1_producer.py`
- **Port:** 8501

---

## Setup Steps

### 1. Install Dependencies
```powershell
pip install streamlit kafka-python-ng requests
```

### 2. Configure IPs
Edit `node1_producer.py` lines 19-20:
```python
BACKEND_API_URL = "http://192.168.191.___:8000"  # Node 2 IP
KAFKA_BROKER = "192.168.191.___:9092"            # Node 3 IP
```

### 3. Run
```powershell
streamlit run node1_producer.py --server.port 8501
```

### 4. Access
Browser: `http://localhost:8501`

---

## Login Credentials
- **Admin:** admin / admin123
- **User:** user1 / 123456

---

## Features
✅ Login authentication
✅ View approved topics
✅ Publish text messages
✅ Publish JSON messages
✅ Direct Kafka connection

---

## Test Connectivity
```powershell
# Test backend
curl http://192.168.191.___:8000/health

# Ping Kafka node
ping 192.168.191.___
```

---

## Troubleshooting

### Error: "Cannot connect to backend"
- Verify Node 2 backend is running
- Check IP address is correct
- Test with: `curl http://NODE2_IP:8000/health`

### Error: "Failed to connect to Kafka"
- Verify Node 3 Kafka is running
- Check Kafka IP is correct
- Test with: `telnet NODE3_IP 9092`

### Error: "No approved topics"
- Login to Node 2 as admin
- Approve topics in admin dashboard

---

## Dependencies
- streamlit
- kafka-python-ng
- requests

---

## What This Node Does
1. User logs in with credentials
2. Fetches approved topics from Node 2 backend
3. User selects topic and writes message
4. Publishes directly to Kafka on Node 3
5. Message metadata added (timestamp, username)

---

## Network Diagram
```
Node 1 (Producer)
     ↓ (API call)
Node 2 (Backend) - Get topics list
     ↓ (Kafka publish)
Node 3 (Kafka) - Store message
```

---

## For Demo
1. Start this node: `streamlit run node1_producer.py --server.port 8501`
2. Login as user1
3. Select a topic (e.g., "news")
4. Type message: "Hello from Node 1"
5. Click Publish
6. Show success message with partition/offset

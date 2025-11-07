# ⚡ QUICK START GUIDE - 4 Node Kafka System

## 📌 Overview
This system is distributed across 4 nodes connected via **ZeroTier**:
- **Node 1:** Producer (Publish messages)
- **Node 2:** Admin/User Portal + Backend API + Database
- **Node 3:** Kafka Server + Zookeeper
- **Node 4:** Consumer (Receive messages)

---

## 🎯 Before You Start

### 1. Get Your ZeroTier IPs
On each machine:
```powershell
ipconfig | findstr "ZeroTier"
```

Fill in this table:
```
Node 1: 192.168.191.___
Node 2: 192.168.191.___
Node 3: 192.168.191.___
Node 4: 192.168.191.___
```

### 2. Update Configuration Files

**Node 1** (`node1_producer.py` lines 19-20):
```python
BACKEND_API_URL = "http://NODE2_IP:8000"
KAFKA_BROKER = "NODE3_IP:9092"
```

**Node 2** (`node2_admin_user_portal.py` line 18):
```python
KAFKA_BROKER = "NODE3_IP:9092"
```

**Node 2** (`.env` file):
```env
KAFKA_BROKER=NODE3_IP:9092
```

**Node 3** (`node3_docker-compose.yml` line 38):
```yaml
KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://NODE3_IP:9092,PLAINTEXT_INTERNAL://kafka:29092
```

**Node 4** (`node4_consumer.py` lines 22-23):
```python
BACKEND_API_URL = "http://NODE2_IP:8000"
KAFKA_BROKER = "NODE3_IP:9092"
```

---

## 🚀 Startup Sequence

### STEP 1: Start Node 3 (Kafka) - MUST BE FIRST!
```powershell
cd "path/to/project"
docker-compose -f node3_docker-compose.yml up -d
```
⏰ **WAIT 30 SECONDS** for Kafka to initialize

Verify:
```powershell
docker ps
# Should show 2 containers: kafka and zookeeper
```

### STEP 2: Start Node 2 (Backend + Portal)
Terminal 1:
```powershell
cd "path/to/project"
python backend.py
```
Wait for: `Uvicorn running on http://0.0.0.0:8000`

Terminal 2:
```powershell
streamlit run node2_admin_user_portal.py --server.port 8502
```

### STEP 3: Start Node 1 (Producer)
```powershell
cd "path/to/project"
streamlit run node1_producer.py --server.port 8501
```

### STEP 4: Start Node 4 (Consumer)
```powershell
cd "path/to/project"
streamlit run node4_consumer.py --server.port 8503
```

---

## 🔑 Login Credentials

| Username | Password | Role |
|----------|----------|------|
| admin | admin123 | Admin |
| user1 | 123456 | User |
| user2 | 123456 | User |

---

## 🎬 Demo Workflow

### 1. Admin Creates Topic (Node 2)
1. Open: `http://localhost:8502`
2. Login: **admin** / **admin123**
3. If no pending requests, have user request topic first
4. Go to "🔔 Pending Requests" tab
5. Click "✅ Approve" on a topic

### 2. User Requests Topic (Node 2)
1. Open: `http://localhost:8502`
2. Login: **user1** / **123456**
3. Go to "📝 Request Topic" tab
4. Enter:
   - Topic Name: **demo-topic**
   - Description: **Demo for presentation**
   - Partitions: **1**
5. Click "Submit Request"
6. Topic now shows as "pending"

### 3. Producer Publishes Message (Node 1)
1. Open: `http://localhost:8501`
2. Login: **user1** / **123456**
3. Select topic: **demo-topic**
4. Choose "Text" message type
5. Enter message: **Hello from distributed Kafka!**
6. Click "📤 Publish Message"
7. See success: "✅ Published to demo-topic [Partition: 0, Offset: X]"

### 4. Consumer Receives Message (Node 4)
1. Open: `http://localhost:8503`
2. Login: **user1** / **123456**
3. Go to "📋 Subscribe to Topics" tab
4. Click "Subscribe" next to **demo-topic**
5. Click "▶️ Start Consuming"
6. Go to "📨 Live Messages" tab
7. Enable "Auto-refresh"
8. **Watch the message appear in real-time!** 🎉

---

## 🧪 Testing Connectivity

### From Any Node to Node 2 (Backend)
```powershell
curl http://NODE2_IP:8000/health
```
Should return: `{"status":"healthy","kafka_broker":"...","database":"connected"}`

### From Any Node to Node 3 (Kafka)
```powershell
telnet NODE3_IP 9092
```
Should connect successfully (press Ctrl+C to exit)

### Ping Between Nodes
```powershell
ping NODE_IP
```

---

## 📊 Access Points

| Node | Service | URL | Port |
|------|---------|-----|------|
| 1 | Producer UI | http://localhost:8501 | 8501 |
| 2 | Portal UI | http://localhost:8502 | 8502 |
| 2 | Backend API | http://localhost:8000 | 8000 |
| 2 | API Docs | http://localhost:8000/docs | 8000 |
| 3 | Kafka | NODE3_IP:9092 | 9092 |
| 4 | Consumer UI | http://localhost:8503 | 8503 |

---

## 🐛 Common Issues

### "Cannot connect to backend"
✅ Check Node 2 backend is running: `python backend.py`
✅ Verify IP address in config files
✅ Test: `curl http://NODE2_IP:8000/health`

### "Failed to connect to Kafka"
✅ Check Node 3 Docker containers: `docker ps`
✅ Verify Kafka IP in config files
✅ Wait 30 seconds after starting Kafka
✅ Check logs: `docker logs kafka`

### "No approved topics"
✅ Login to Node 2 as admin
✅ Approve topics in admin dashboard

### "Login fails with 401"
✅ Use correct password: admin123 or 123456 (NOT user123)
✅ Check Supabase credentials in Node 2 `.env`
✅ Verify `auth_schema.sql` was run

### No messages in consumer
✅ Click "Start Consuming" first
✅ Ensure topic is subscribed
✅ Publish message from Node 1
✅ Enable auto-refresh on Node 4

---

## 🛠️ Commands Cheat Sheet

### Node 3 (Kafka)
```powershell
# Start
docker-compose -f node3_docker-compose.yml up -d

# Stop
docker-compose -f node3_docker-compose.yml down

# Check status
docker ps

# View logs
docker logs -f kafka

# List topics
docker exec -it kafka kafka-topics --list --bootstrap-server localhost:9092
```

### Node 2 (Backend)
```powershell
# Start backend
python backend.py

# Start portal
streamlit run node2_admin_user_portal.py --server.port 8502

# Check health
curl http://localhost:8000/health
```

### Node 1 (Producer)
```powershell
streamlit run node1_producer.py --server.port 8501
```

### Node 4 (Consumer)
```powershell
streamlit run node4_consumer.py --server.port 8503
```

---

## 📱 For Your Presentation

### Setup Before Presenting
1. ✅ All 4 laptops powered on
2. ✅ Connected to same ZeroTier network
3. ✅ IPs verified and configured
4. ✅ Node 3 started FIRST (wait 30 sec)
5. ✅ Node 2 backend + portal running
6. ✅ Node 1 & 4 UIs open and ready
7. ✅ Have topic pre-approved for demo

### Demo Flow
```
1. Show Node 2 (Admin) → Approve topic request
2. Show Node 1 (Producer) → Publish message
3. Show Node 4 (Consumer) → Subscribe & consume
4. Highlight: Real-time message delivery!
5. Show Node 3 → Docker containers running
6. Optional: Stop Kafka, show failure, restart
```

### Talking Points
- ✅ Distributed architecture across 4 physical nodes
- ✅ ZeroTier for secure networking
- ✅ Role-based access (Admin vs User)
- ✅ Real-time message streaming
- ✅ Topic request/approval workflow
- ✅ Scalable with Docker containers
- ✅ REST API for backend integration

---

## 📄 Documentation Files

- `DISTRIBUTED_SETUP_GUIDE.md` - Comprehensive setup guide
- `NODE1_SETUP_CARD.md` - Node 1 quick reference
- `NODE2_SETUP_CARD.md` - Node 2 quick reference
- `NODE3_SETUP_CARD.md` - Node 3 quick reference
- `NODE4_SETUP_CARD.md` - Node 4 quick reference
- `QUICK_START.md` - This file!

---

## 🎓 Project Files Summary

| File | Node | Purpose |
|------|------|---------|
| node1_producer.py | 1 | Producer UI |
| node2_admin_user_portal.py | 2 | Admin/User portal UI |
| backend.py | 2 | FastAPI backend |
| node3_docker-compose.yml | 3 | Kafka/Zookeeper setup |
| node4_consumer.py | 4 | Consumer UI |
| database.py | 2 | Database operations |
| config.py | 2 | Configuration |
| auth_schema.sql | 2 | Auth table schema |
| database_schema.sql | 2 | Main DB schema |
| .env | 2 | Environment variables |

---

## ⏱️ Time Estimates

- **Initial Setup:** 30-45 minutes per node
- **Configuration:** 15 minutes
- **Startup:** 5 minutes (all nodes)
- **Demo:** 10-15 minutes

---

## ✅ Pre-Demo Checklist

- [ ] All 4 nodes on same ZeroTier network
- [ ] IPs documented and configured in all files
- [ ] Node 3: Docker installed and tested
- [ ] Node 2: Supabase credentials configured
- [ ] Node 2: Database schemas executed
- [ ] All dependencies installed on each node
- [ ] Test connectivity between all nodes
- [ ] At least one topic approved
- [ ] Login credentials verified
- [ ] All UIs accessible on localhost

---

## 🎉 You're Ready!

Follow the startup sequence, run through the demo workflow once for practice, and you're all set for a successful demonstration!

**Good luck! 🚀**

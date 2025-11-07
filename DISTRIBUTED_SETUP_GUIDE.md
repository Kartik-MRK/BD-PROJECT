# DISTRIBUTED KAFKA SYSTEM - 4 NODE SETUP GUIDE
## Complete Setup Instructions for ZeroTier Network

---

## 🌐 Network Architecture Overview

```
Node 1 (Producer)      →  Publishes messages to Kafka
Node 2 (Portal+Backend) →  Admin/User management + Database + API
Node 3 (Kafka Server)   →  Kafka broker + Zookeeper
Node 4 (Consumer)       →  Subscribes and consumes messages
```

All nodes communicate via **ZeroTier** private network.

---

## 📋 Prerequisites for All Nodes

1. **ZeroTier Network Setup**
   - All 4 systems must be joined to the same ZeroTier network
   - Note down each node's ZeroTier IP address
   - Ensure all nodes can ping each other

2. **Software Requirements**
   - Python 3.8 or higher
   - pip (Python package manager)
   - Docker & Docker Compose (Node 3 only)

---

## 🔍 STEP 1: Get ZeroTier IPs for Each Node

On each machine, run:
```bash
# Windows
ipconfig | findstr "ZeroTier"

# Linux/Mac
ifconfig | grep "inet.*zt"
```

**Document your IPs:**
```
Node 1 (Producer):    192.168.191.___
Node 2 (Portal):      192.168.191.___
Node 3 (Kafka):       192.168.191.___
Node 4 (Consumer):    192.168.191.___
```

---

## 🖥️ NODE 1 SETUP - Producer (Message Publisher)

### Purpose
Allows users to publish messages to approved Kafka topics.

### Installation Steps

1. **Install Python dependencies**
   ```powershell
   pip install streamlit kafka-python-ng requests
   ```

2. **Download the file**
   - Get `node1_producer.py` from the project

3. **Configure IPs in the file**
   Edit lines 19-20 in `node1_producer.py`:
   ```python
   BACKEND_API_URL = "http://192.168.191.X:8000"  # Node 2 IP
   KAFKA_BROKER = "192.168.191.Y:9092"            # Node 3 IP
   ```

4. **Run the Producer**
   ```powershell
   streamlit run node1_producer.py --server.port 8501
   ```

5. **Access the UI**
   - Open browser: `http://localhost:8501`
   - Login with: `admin`/`admin123` or `user1`/`123456`

### Features
- ✅ Login/Authentication
- ✅ Select approved topics
- ✅ Publish text or JSON messages
- ✅ Real-time publishing to Kafka

---

## 🎛️ NODE 2 SETUP - Admin & User Portal (Backend + Database)

### Purpose
Main portal for topic management, user authentication, and message publishing.
Also hosts the FastAPI backend and Supabase connection.

### Installation Steps

1. **Install Python dependencies**
   ```powershell
   pip install streamlit requests fastapi uvicorn kafka-python-ng supabase python-jose passlib psycopg2-binary
   ```

2. **Setup Environment Variables**
   Create `.env` file with your Supabase credentials:
   ```env
   SUPABASE_URL=https://your-project.supabase.co
   SUPABASE_ANON_KEY=your_anon_key
   SUPABASE_SERVICE_KEY=your_service_key
   KAFKA_BROKER=192.168.191.Y:9092  # Node 3 IP
   JWT_SECRET=your_secret_key_here
   JWT_ALGORITHM=HS256
   JWT_EXPIRATION_HOURS=24
   KAFKA_TIMEOUT_MS=5000
   ```

3. **Create Database Tables**
   - Login to Supabase Dashboard
   - Run `auth_schema.sql` in SQL Editor
   - Run `database_schema.sql` in SQL Editor

4. **Start the Backend API**
   ```powershell
   # Terminal 1
   python backend.py
   ```
   Backend will run on: `http://0.0.0.0:8000`

5. **Start the Portal UI**
   ```powershell
   # Terminal 2
   streamlit run node2_admin_user_portal.py --server.port 8502
   ```

6. **Configure IPs**
   Edit line 18 in `node2_admin_user_portal.py`:
   ```python
   KAFKA_BROKER = "192.168.191.Y:9092"  # Node 3 IP
   ```
   (BACKEND_API_URL should be localhost since backend runs on same node)

7. **Access the Portal**
   - Open browser: `http://localhost:8502`
   - **Admin login:** `admin`/`admin123`
   - **User login:** `user1`/`123456`

### Admin Features
- ✅ Approve/reject topic requests
- ✅ View all topics
- ✅ Manage topic status (activate/deactivate)

### User Features
- ✅ Request new topics
- ✅ Publish messages to approved topics
- ✅ View all topics and their status

---

## 🔥 NODE 3 SETUP - Kafka Server (Broker + Zookeeper)

### Purpose
Dedicated Kafka broker and Zookeeper for message streaming.

### Installation Steps

1. **Install Docker & Docker Compose**
   - Windows: Download Docker Desktop
   - Linux: `sudo apt install docker.io docker-compose`
   - Mac: Download Docker Desktop

2. **Get the Configuration**
   - Download `node3_docker-compose.yml`

3. **Configure Node 3 IP**
   Edit line 38 in `node3_docker-compose.yml`:
   ```yaml
   KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://192.168.191.Y:9092,PLAINTEXT_INTERNAL://kafka:29092
   ```
   Replace `192.168.191.Y` with **your Node 3 ZeroTier IP**

4. **Start Kafka & Zookeeper**
   ```powershell
   docker-compose -f node3_docker-compose.yml up -d
   ```

5. **Verify Services are Running**
   ```powershell
   docker ps
   ```
   You should see 2 containers: `kafka` and `zookeeper`

6. **Check Logs (if issues)**
   ```powershell
   docker logs kafka
   docker logs zookeeper
   ```

7. **Test Kafka Connectivity** (from Node 3)
   ```powershell
   docker exec -it kafka kafka-topics --list --bootstrap-server localhost:9092
   ```

### Ports Exposed
- `9092` - Kafka broker (external access)
- `2181` - Zookeeper

### Management Commands
```powershell
# Stop services
docker-compose -f node3_docker-compose.yml down

# Restart services
docker-compose -f node3_docker-compose.yml restart

# View logs
docker-compose -f node3_docker-compose.yml logs -f
```

---

## 📥 NODE 4 SETUP - Consumer (Message Subscriber)

### Purpose
Subscribe to topics and consume messages in real-time with live UI.

### Installation Steps

1. **Install Python dependencies**
   ```powershell
   pip install streamlit kafka-python-ng requests
   ```

2. **Download the file**
   - Get `node4_consumer.py` from the project

3. **Configure IPs in the file**
   Edit lines 22-23 in `node4_consumer.py`:
   ```python
   BACKEND_API_URL = "http://192.168.191.X:8000"  # Node 2 IP
   KAFKA_BROKER = "192.168.191.Y:9092"            # Node 3 IP
   ```

4. **Run the Consumer**
   ```powershell
   streamlit run node4_consumer.py --server.port 8503
   ```

5. **Access the UI**
   - Open browser: `http://localhost:8503`
   - Login with: `admin`/`admin123` or `user1`/`123456`

### Features
- ✅ Subscribe to topics
- ✅ View subscribed topics
- ✅ Start/stop consuming messages
- ✅ Live message feed with auto-refresh
- ✅ Filter messages by topic
- ✅ Message statistics

---

## 🔗 NETWORK CONNECTIVITY TESTING

After setting up all nodes, verify connectivity:

### Test from Node 1 (Producer)
```powershell
# Test Node 2 backend
curl http://192.168.191.X:8000/health

# Test Node 3 Kafka (requires kafka tools)
telnet 192.168.191.Y 9092
```

### Test from Node 2 (Portal)
```powershell
# Test Node 3 Kafka
telnet 192.168.191.Y 9092
```

### Test from Node 4 (Consumer)
```powershell
# Test Node 2 backend
curl http://192.168.191.X:8000/health

# Test Node 3 Kafka
telnet 192.168.191.Y 9092
```

---

## 🎯 COMPLETE WORKFLOW

### 1. **Admin Creates/Approves Topics** (Node 2)
   - Login as admin on Node 2 portal
   - Go to "Pending Requests" tab
   - Approve topic requests

### 2. **User Requests Topic** (Node 2)
   - Login as user on Node 2 portal
   - Go to "Request Topic" tab
   - Submit topic request with name and description

### 3. **Producer Publishes Messages** (Node 1)
   - Login on Node 1
   - Select approved topic
   - Publish messages

### 4. **Consumer Receives Messages** (Node 4)
   - Login on Node 4
   - Subscribe to topics
   - Click "Start Consuming"
   - View live messages

---

## 🐛 TROUBLESHOOTING

### Issue: Cannot connect to backend
**Solution:**
- Verify Node 2 backend is running: `python backend.py`
- Check firewall allows port 8000
- Ping Node 2 from other nodes: `ping 192.168.191.X`

### Issue: Cannot connect to Kafka
**Solution:**
- Verify Docker containers running on Node 3: `docker ps`
- Check Kafka logs: `docker logs kafka`
- Verify Node 3 IP is correct in `KAFKA_ADVERTISED_LISTENERS`
- Check firewall allows port 9092

### Issue: ZeroTier IPs not reachable
**Solution:**
- Ensure all nodes are on same ZeroTier network
- Check ZeroTier controller allows routing between nodes
- Restart ZeroTier service: `zerotier-cli leave <network_id>` then rejoin

### Issue: Login fails with 401
**Solution:**
- Verify Supabase credentials in `.env` on Node 2
- Check if `auth_schema.sql` was run in Supabase
- Use correct passwords: admin/admin123 or user1/123456

### Issue: Topics not appearing
**Solution:**
- Verify backend can connect to Kafka
- Check topics in database (Supabase Table Editor)
- Ensure topic status is "approved"

---

## 📊 PORT SUMMARY

| Node | Service | Port | Access |
|------|---------|------|--------|
| Node 1 | Producer UI | 8501 | localhost:8501 |
| Node 2 | Backend API | 8000 | 0.0.0.0:8000 |
| Node 2 | Portal UI | 8502 | localhost:8502 |
| Node 3 | Kafka | 9092 | 0.0.0.0:9092 |
| Node 3 | Zookeeper | 2181 | localhost:2181 |
| Node 4 | Consumer UI | 8503 | localhost:8503 |

---

## 🚀 QUICK START COMMANDS

### Node 1
```powershell
streamlit run node1_producer.py --server.port 8501
```

### Node 2
```powershell
# Terminal 1
python backend.py

# Terminal 2
streamlit run node2_admin_user_portal.py --server.port 8502
```

### Node 3
```powershell
docker-compose -f node3_docker-compose.yml up -d
```

### Node 4
```powershell
streamlit run node4_consumer.py --server.port 8503
```

---

## 📝 DEMO SEQUENCE

1. **Start all nodes** in order: Node 3 → Node 2 → Node 1 & 4
2. **Login as admin** on Node 2 (admin/admin123)
3. **Create a topic** or approve pending requests
4. **Login as user** on Node 1 (user1/123456)
5. **Publish a message** to the approved topic
6. **Login on Node 4** (user1/123456)
7. **Subscribe** to the topic
8. **Start consuming** and see the message appear!

---

## 🎓 Presentation Tips

- Show all 4 nodes on different screens/laptops
- Demonstrate topic request → approval → publish → consume flow
- Show real-time message consumption on Node 4
- Highlight distributed nature with ZeroTier IPs
- Demonstrate what happens when Kafka (Node 3) goes down

---

## 📧 Support

If you encounter issues:
1. Check logs on each node
2. Verify ZeroTier connectivity
3. Ensure all services are running
4. Check firewall rules

Good luck with your demonstration! 🎉

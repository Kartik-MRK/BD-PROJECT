# 🔥 NODE 3 - KAFKA SERVER SETUP CARD

## Quick Info
- **Purpose:** Kafka Broker + Zookeeper (Message Queue Server)
- **File:** `node3_docker-compose.yml`
- **Ports:** 9092 (Kafka), 2181 (Zookeeper)

---

## Setup Steps

### 1. Install Docker
**Windows:**
- Download Docker Desktop from docker.com
- Install and start Docker Desktop

**Linux:**
```bash
sudo apt update
sudo apt install docker.io docker-compose
sudo systemctl start docker
```

### 2. Get Your ZeroTier IP
```powershell
ipconfig | findstr "ZeroTier"
```
Note down the IP: `192.168.191.___`

### 3. Configure Docker Compose
Edit `node3_docker-compose.yml` line 38:
```yaml
KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://192.168.191.___:9092,PLAINTEXT_INTERNAL://kafka:29092
```
⚠️ **CRITICAL:** Replace `192.168.191.___` with YOUR Node 3 IP!

### 4. Start Services
```powershell
docker-compose -f node3_docker-compose.yml up -d
```

### 5. Verify Running
```powershell
docker ps
```
Should show 2 containers: `kafka` and `zookeeper`

---

## Check Status

### View Logs
```powershell
# Kafka logs
docker logs kafka

# Zookeeper logs
docker logs zookeeper

# Follow logs (live)
docker logs -f kafka
```

### Check Kafka Health
```powershell
docker exec -it kafka kafka-topics --list --bootstrap-server localhost:9092
```

### Test Topic Creation
```powershell
docker exec -it kafka kafka-topics --create --topic test-topic --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1
```

---

## Management Commands

### Stop Services
```powershell
docker-compose -f node3_docker-compose.yml down
```

### Restart Services
```powershell
docker-compose -f node3_docker-compose.yml restart
```

### Stop and Remove Data
```powershell
docker-compose -f node3_docker-compose.yml down -v
```

### Check Container Status
```powershell
docker ps -a
```

---

## Troubleshooting

### Containers not starting
```powershell
# Check logs
docker logs kafka
docker logs zookeeper

# Check if ports are in use
netstat -an | findstr "9092"
netstat -an | findstr "2181"
```

### "Address already in use"
- Stop any other Kafka/Zookeeper instances
- Change port in docker-compose.yml
- Or kill process: `taskkill /F /PID <pid>`

### Other nodes can't connect
- Verify KAFKA_ADVERTISED_LISTENERS has correct IP
- Check Windows Firewall allows port 9092
- Test: `telnet 192.168.191.___ 9092` from other nodes

### Kafka broker not available
- Wait 30 seconds after startup (Kafka takes time to initialize)
- Check Zookeeper is running: `docker ps`
- Restart: `docker-compose -f node3_docker-compose.yml restart`

---

## Firewall Configuration

### Windows Firewall
```powershell
# Allow Kafka port
New-NetFirewallRule -DisplayName "Kafka" -Direction Inbound -LocalPort 9092 -Protocol TCP -Action Allow

# Allow Zookeeper port
New-NetFirewallRule -DisplayName "Zookeeper" -Direction Inbound -LocalPort 2181 -Protocol TCP -Action Allow
```

### Linux Firewall
```bash
sudo ufw allow 9092/tcp
sudo ufw allow 2181/tcp
```

---

## What This Node Does

### Zookeeper
- Manages Kafka cluster metadata
- Handles leader election
- Stores topic configurations
- Coordinates brokers

### Kafka Broker
- Stores messages in topics
- Handles producer connections
- Serves consumer requests
- Manages partitions and replicas
- Ensures message durability

---

## Network Diagram
```
Node 1 (Producer) ──→ Node 3 (Kafka) ←── Node 4 (Consumer)
                            ↑
Node 2 (Backend) ──────────┘
```

---

## Performance Settings

### Current Configuration
- **Partitions:** Set per topic (default 1)
- **Replication Factor:** 1 (single broker)
- **Retention:** 168 hours (7 days)
- **Segment Size:** 1 GB
- **Network Threads:** 3
- **I/O Threads:** 8

### To Increase Performance
Edit docker-compose.yml environment:
```yaml
KAFKA_NUM_NETWORK_THREADS: 8  # Increase for more connections
KAFKA_NUM_IO_THREADS: 16       # Increase for more disk I/O
```

---

## Monitoring

### Check Disk Usage
```powershell
docker exec -it kafka du -sh /var/lib/kafka/data
```

### List Topics
```powershell
docker exec -it kafka kafka-topics --list --bootstrap-server localhost:9092
```

### Describe Topic
```powershell
docker exec -it kafka kafka-topics --describe --topic <topic-name> --bootstrap-server localhost:9092
```

### Consumer Groups
```powershell
docker exec -it kafka kafka-consumer-groups --list --bootstrap-server localhost:9092
```

---

## Data Persistence

Data is stored in Docker volumes:
- `kafka_data` - Message data
- `zookeeper_data` - Cluster metadata
- `zookeeper_logs` - Transaction logs

To backup:
```powershell
docker volume ls
docker run --rm -v kafka_data:/data -v ${PWD}:/backup alpine tar czf /backup/kafka_backup.tar.gz /data
```

---

## For Demo

### Before Demo
1. Start Kafka: `docker-compose -f node3_docker-compose.yml up -d`
2. Wait 30 seconds for initialization
3. Verify: `docker ps` (should show 2 running containers)
4. Check logs: `docker logs kafka` (no errors)

### During Demo
- This node runs silently in background
- Show Docker containers running
- Optionally show Kafka logs live: `docker logs -f kafka`
- Show topics being created when admin approves

### To Demonstrate Fault Tolerance
```powershell
# Stop Kafka
docker stop kafka

# Try publishing from Node 1 (will fail)

# Start Kafka
docker start kafka

# Try again (works!)
```

---

## Important Notes

⚠️ **This node must start FIRST** before other nodes!

⚠️ **Wait 30 seconds** after starting for Kafka to initialize

⚠️ **Don't change IP** after setup (other nodes configured with it)

⚠️ **Check firewall** - Port 9092 must be accessible

---

## Quick Reference

| Service | Port | Purpose |
|---------|------|---------|
| Kafka | 9092 | External connections |
| Kafka Internal | 29092 | Container-to-container |
| Zookeeper | 2181 | Cluster coordination |

---

## Startup Order for All Nodes
1. ✅ **Node 3** (Kafka) - Start FIRST
2. ⏰ Wait 30 seconds
3. ✅ **Node 2** (Backend) - Start second
4. ✅ **Node 1 & 4** - Can start in any order

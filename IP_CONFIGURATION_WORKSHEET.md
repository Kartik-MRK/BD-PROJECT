# 📝 IP CONFIGURATION WORKSHEET

Fill this out BEFORE configuring your nodes!

---

## 🌐 STEP 1: Gather ZeroTier IPs

On each laptop, run this command and write down the IP:

### Windows PowerShell
```powershell
ipconfig | findstr "ZeroTier"
```

### Linux/Mac Terminal
```bash
ifconfig | grep "inet.*zt"
```

---

## 📋 YOUR NODE IPs

Write your actual IPs here:

```
Node 1 (Producer):     192.168.191.___________
Node 2 (Portal):       192.168.191.___________
Node 3 (Kafka):        192.168.191.___________
Node 4 (Consumer):     192.168.191.___________
```

**IMPORTANT:** Node 3 IP is the most critical - it will be used in multiple files!

---

## 🔧 STEP 2: Configuration Changes Needed

### Node 1 Configuration

**File:** `node1_producer.py`

**Lines to Edit:** 19-20

**Change FROM:**
```python
BACKEND_API_URL = "http://192.168.191.1:8000"  # Node 2 IP (Backend API)
KAFKA_BROKER = "192.168.191.3:9092"  # Node 3 IP (Kafka Server)
```

**Change TO:**
```python
BACKEND_API_URL = "http://_______________:8000"  # Your Node 2 IP
KAFKA_BROKER = "_______________:9092"           # Your Node 3 IP
```

---

### Node 2 Configuration (Part 1 - Portal UI)

**File:** `node2_admin_user_portal.py`

**Line to Edit:** 18

**Change FROM:**
```python
KAFKA_BROKER = "192.168.191.3:9092"  # Node 3 IP (Kafka Server)
```

**Change TO:**
```python
KAFKA_BROKER = "_______________:9092"  # Your Node 3 IP
```

---

### Node 2 Configuration (Part 2 - Environment)

**File:** `.env`

**Line to Edit:** Find the line with `KAFKA_BROKER`

**Change FROM:**
```env
KAFKA_BROKER=192.168.191.3:9092
```

**Change TO:**
```env
KAFKA_BROKER=_______________:9092  # Your Node 3 IP
```

**Other values in .env:**
```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your_anon_key_here
SUPABASE_SERVICE_KEY=your_service_key_here
JWT_SECRET=your_secret_key_here
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24
KAFKA_TIMEOUT_MS=5000
```

---

### Node 3 Configuration

**File:** `node3_docker-compose.yml`

**Line to Edit:** 38

**Change FROM:**
```yaml
KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://192.168.191.3:9092,PLAINTEXT_INTERNAL://kafka:29092
```

**Change TO:**
```yaml
KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://_______________:9092,PLAINTEXT_INTERNAL://kafka:29092
```

⚠️ **CRITICAL:** This MUST be your Node 3 ZeroTier IP!

---

### Node 4 Configuration

**File:** `node4_consumer.py`

**Lines to Edit:** 22-23

**Change FROM:**
```python
BACKEND_API_URL = "http://192.168.191.1:8000"  # Node 2 IP (Backend API)
KAFKA_BROKER = "192.168.191.3:9092"  # Node 3 IP (Kafka Server)
```

**Change TO:**
```python
BACKEND_API_URL = "http://_______________:8000"  # Your Node 2 IP
KAFKA_BROKER = "_______________:9092"           # Your Node 3 IP
```

---

## ✅ STEP 3: Verification Checklist

Before starting nodes, verify:

### Node 1 Checklist
- [ ] `node1_producer.py` line 19 has Node 2 IP
- [ ] `node1_producer.py` line 20 has Node 3 IP
- [ ] Dependencies installed: `pip install streamlit kafka-python-ng requests`

### Node 2 Checklist
- [ ] `node2_admin_user_portal.py` line 18 has Node 3 IP
- [ ] `.env` file exists with all credentials
- [ ] `.env` KAFKA_BROKER has Node 3 IP
- [ ] Supabase credentials are correct
- [ ] `auth_schema.sql` run in Supabase
- [ ] `database_schema.sql` run in Supabase
- [ ] Dependencies installed: `pip install -r requirements.txt`

### Node 3 Checklist
- [ ] `node3_docker-compose.yml` line 38 has Node 3 IP
- [ ] Docker Desktop installed and running
- [ ] Can run: `docker ps` without errors

### Node 4 Checklist
- [ ] `node4_consumer.py` line 22 has Node 2 IP
- [ ] `node4_consumer.py` line 23 has Node 3 IP
- [ ] Dependencies installed: `pip install streamlit kafka-python-ng requests`

---

## 🧪 STEP 4: Network Testing

After configuration, test connectivity:

### From Node 1
```powershell
# Test Node 2
ping <NODE2_IP>
curl http://<NODE2_IP>:8000/health

# Test Node 3
ping <NODE3_IP>
telnet <NODE3_IP> 9092
```

### From Node 2
```powershell
# Test Node 3
ping <NODE3_IP>
telnet <NODE3_IP> 9092
```

### From Node 4
```powershell
# Test Node 2
ping <NODE2_IP>
curl http://<NODE2_IP>:8000/health

# Test Node 3
ping <NODE3_IP>
telnet <NODE3_IP> 9092
```

---

## 🚨 Common Configuration Mistakes

### ❌ WRONG: Using localhost
```python
BACKEND_API_URL = "http://localhost:8000"  # Only works on same machine!
```

### ✅ CORRECT: Using ZeroTier IP
```python
BACKEND_API_URL = "http://192.168.191.5:8000"  # Works across network
```

### ❌ WRONG: Missing port
```python
KAFKA_BROKER = "192.168.191.3"  # Missing :9092
```

### ✅ CORRECT: With port
```python
KAFKA_BROKER = "192.168.191.3:9092"  # Correct
```

### ❌ WRONG: Using http:// for Kafka
```python
KAFKA_BROKER = "http://192.168.191.3:9092"  # Kafka doesn't use HTTP!
```

### ✅ CORRECT: Just IP:port
```python
KAFKA_BROKER = "192.168.191.3:9092"  # Correct
```

---

## 📊 Configuration Summary Table

| Node | Files to Edit | Lines | What to Change |
|------|--------------|-------|----------------|
| 1 | node1_producer.py | 19-20 | Node 2 & 3 IPs |
| 2 | node2_admin_user_portal.py | 18 | Node 3 IP |
| 2 | .env | KAFKA_BROKER line | Node 3 IP |
| 3 | node3_docker-compose.yml | 38 | Node 3 IP (its own) |
| 4 | node4_consumer.py | 22-23 | Node 2 & 3 IPs |

---

## 🎯 Quick Reference: Who Needs What IP

**Node 2 IP needed by:**
- Node 1 (to call backend API)
- Node 4 (to call backend API)

**Node 3 IP needed by:**
- Node 1 (to publish to Kafka)
- Node 2 (backend to create topics)
- Node 3 (its own advertised listeners)
- Node 4 (to consume from Kafka)

---

## 💾 Save This Information

Once configured, document it here for reference:

```
Project: Distributed Kafka System
Date: _______________
Team Members: _______________

Node Assignments:
- Node 1: _______________ (Laptop/Owner: _______________)
- Node 2: _______________ (Laptop/Owner: _______________)
- Node 3: _______________ (Laptop/Owner: _______________)
- Node 4: _______________ (Laptop/Owner: _______________)

ZeroTier Network ID: _______________

Notes:
_______________________________________________
_______________________________________________
_______________________________________________
```

---

## 🔄 If IPs Change

If you need to change IPs later (e.g., reconnect to ZeroTier):

1. Get new IPs: `ipconfig | findstr "ZeroTier"`
2. Update this worksheet
3. Edit all configuration files again
4. Restart all services
5. Test connectivity

---

## ✨ Pro Tips

1. **Use a shared document:** Keep IPs in Google Docs so all team members can see them
2. **Label your laptops:** Put sticky notes with "Node 1", "Node 2", etc.
3. **Test before demo day:** Configure everything at least 1 day before presentation
4. **Keep backup:** Save old working configurations before making changes
5. **Screenshot working setup:** Take photos of terminal outputs when everything works

---

## 🆘 Help Section

### Can't find ZeroTier IP?
```powershell
# Windows - Show all IPs
ipconfig

# Look for adapter named "ZeroTier One"
# IP will be in format: 192.168.191.x or similar
```

### Multiple IPs shown?
- Use the one under "ZeroTier One" adapter
- Should be in your ZeroTier network range
- Usually starts with 192.168.191.x

### IP not in 192.168.191.x range?
- Check ZeroTier Central dashboard
- Your network might use different range (e.g., 10.147.x.x)
- Use whatever range your network has
- All nodes must be in SAME range

---

**Complete this worksheet BEFORE proceeding with setup!** 📝✅

# 🔧 TROUBLESHOOTING GUIDE

Complete troubleshooting reference for all 4 nodes.

---

## 🌐 Network Issues

### Problem: Cannot ping between nodes

**Symptoms:**
```powershell
ping 192.168.191.x
# Request timed out
```

**Solutions:**
1. ✅ Verify all nodes joined same ZeroTier network
2. ✅ Check ZeroTier service is running
3. ✅ On ZeroTier Central, verify nodes are authorized
4. ✅ Check Windows Firewall isn't blocking ZeroTier
5. ✅ Try: `zerotier-cli peers` to see connected nodes

**Windows Firewall Fix:**
```powershell
New-NetFirewallRule -DisplayName "ZeroTier" -Direction Inbound -Action Allow -Protocol Any
```

---

### Problem: Wrong IP address shown

**Symptoms:**
- `ipconfig` shows IP not in expected range
- Multiple network adapters showing

**Solutions:**
1. ✅ Look specifically for "ZeroTier One" adapter
2. ✅ Use IP under ZeroTier adapter only
3. ✅ Disconnect other VPNs (Hamachi, etc.)
4. ✅ Restart ZeroTier service if needed

**Restart ZeroTier:**
```powershell
net stop "ZeroTier One"
net start "ZeroTier One"
```

---

## 🎛️ Node 2 - Backend Issues

### Problem: Backend won't start

**Symptoms:**
```powershell
python backend.py
# ImportError or ModuleNotFoundError
```

**Solutions:**
1. ✅ Install dependencies: `pip install -r requirements.txt`
2. ✅ Check Python version: `python --version` (need 3.8+)
3. ✅ Verify `.env` file exists
4. ✅ Check port 8000 not in use: `netstat -an | findstr 8000`

**Kill process on port 8000:**
```powershell
# Find PID
netstat -ano | findstr :8000
# Kill it (replace <PID> with actual number)
taskkill /F /PID <PID>
```

---

### Problem: Backend starts but crashes immediately

**Symptoms:**
```
INFO:     Started server process
ERROR:    kafka.errors.NoBrokersAvailable
```

**Solutions:**
1. ✅ Verify Node 3 (Kafka) is running: `docker ps`
2. ✅ Check Kafka IP in `.env` is correct
3. ✅ Test Kafka connectivity: `telnet NODE3_IP 9092`
4. ✅ Wait 30 seconds after starting Kafka
5. ✅ Check Kafka logs: `docker logs kafka`

---

### Problem: Cannot connect to Supabase

**Symptoms:**
```
Error connecting to database
Authentication failed
```

**Solutions:**
1. ✅ Verify Supabase credentials in `.env`
2. ✅ Check SUPABASE_SERVICE_KEY (not ANON_KEY) is used
3. ✅ Test URL in browser: should show Supabase page
4. ✅ Check if RLS policies block service role
5. ✅ Run `auth_schema.sql` in Supabase SQL Editor

**Verify Supabase connection:**
```powershell
python -c "from database import db; print(db.supabase.table('auth_users').select('count').execute())"
```

---

### Problem: Backend API returns 404

**Symptoms:**
```
curl http://NODE2_IP:8000/health
# 404 Not Found
```

**Solutions:**
1. ✅ Ensure backend.py is actually running
2. ✅ Check URL is correct (http://, not https://)
3. ✅ Verify port 8000 in URL
4. ✅ Try: `curl http://localhost:8000/health` from Node 2
5. ✅ Check backend terminal for errors

---

## 🔥 Node 3 - Kafka Issues

### Problem: Docker containers won't start

**Symptoms:**
```powershell
docker-compose up -d
# Error response from daemon
```

**Solutions:**
1. ✅ Ensure Docker Desktop is running
2. ✅ Check Docker version: `docker --version`
3. ✅ Try: `docker ps` (should work without error)
4. ✅ Restart Docker Desktop
5. ✅ Check disk space (Docker needs space for images)

**Windows Docker restart:**
```powershell
# Via PowerShell (as Admin)
Restart-Service docker
```

---

### Problem: Containers start but immediately stop

**Symptoms:**
```powershell
docker ps
# No containers shown (but they were started)
```

**Solutions:**
1. ✅ Check logs: `docker logs kafka`
2. ✅ Check logs: `docker logs zookeeper`
3. ✅ Verify port 9092 not in use: `netstat -an | findstr 9092`
4. ✅ Check docker-compose.yml formatting (YAML sensitive to spaces)

**Common log errors:**

**"Address already in use":**
```powershell
# Kill process using port
netstat -ano | findstr :9092
taskkill /F /PID <PID>
```

**"Invalid advertised listeners":**
- Check line 38 in docker-compose.yml
- Verify IP is your actual Node 3 IP
- Ensure no typos in IP address

---

### Problem: Kafka accessible locally but not from other nodes

**Symptoms:**
- Node 3: `telnet localhost 9092` works
- Node 1/2/4: `telnet NODE3_IP 9092` fails

**Solutions:**
1. ✅ Check KAFKA_ADVERTISED_LISTENERS has correct IP
2. ✅ Verify Windows Firewall allows port 9092
3. ✅ Test: `telnet NODE3_IP 9092` from Node 3 itself
4. ✅ Restart containers after config change

**Allow Kafka through firewall:**
```powershell
New-NetFirewallRule -DisplayName "Kafka" -Direction Inbound -LocalPort 9092 -Protocol TCP -Action Allow
```

---

### Problem: Kafka takes too long to start

**Symptoms:**
- Containers running but not responsive
- Connection refused for first 30-60 seconds

**Solutions:**
1. ✅ This is NORMAL - Kafka needs 30+ seconds to initialize
2. ✅ Wait and check logs: `docker logs -f kafka`
3. ✅ Look for: "Kafka Server started"
4. ✅ Don't restart - just wait longer

---

## 🚀 Node 1 - Producer Issues

### Problem: "Cannot connect to backend"

**Symptoms:**
- Login page appears but login fails
- Error: Connection refused

**Solutions:**
1. ✅ Verify Node 2 backend is running
2. ✅ Check BACKEND_API_URL has correct Node 2 IP
3. ✅ Test: `curl http://NODE2_IP:8000/health`
4. ✅ Verify port 8000 in URL (not 8502)
5. ✅ Check Windows Firewall on Node 2

**Test from Node 1:**
```powershell
curl http://NODE2_IP:8000/health
# Should return: {"status":"healthy",...}
```

---

### Problem: "Failed to connect to Kafka"

**Symptoms:**
- Can login but publish fails
- Error: NoBrokersAvailable

**Solutions:**
1. ✅ Verify Node 3 Kafka is running: `docker ps`
2. ✅ Check KAFKA_BROKER has correct Node 3 IP
3. ✅ Verify port 9092 in broker address
4. ✅ Test: `telnet NODE3_IP 9092`
5. ✅ Check Kafka logs for errors

---

### Problem: "No approved topics available"

**Symptoms:**
- Can login successfully
- Dropdown shows no topics

**Solutions:**
1. ✅ Login to Node 2 as admin
2. ✅ Go to admin dashboard
3. ✅ Approve at least one topic
4. ✅ Refresh Node 1 page
5. ✅ Check topics table in Supabase

---

## 📥 Node 4 - Consumer Issues

### Problem: Subscribe button doesn't work

**Symptoms:**
- Click Subscribe but nothing happens
- No error message shown

**Solutions:**
1. ✅ Check browser console (F12) for errors
2. ✅ Verify backend API is reachable
3. ✅ Check if already subscribed (shows "✓ Subscribed")
4. ✅ Try refreshing page
5. ✅ Check backend logs for API errors

---

### Problem: No messages appearing after "Start Consuming"

**Symptoms:**
- Status shows 🟢 Active
- But messages tab is empty

**Solutions:**
1. ✅ Ensure topic has messages (publish from Node 1)
2. ✅ Check Kafka connection (KAFKA_BROKER IP correct)
3. ✅ Enable auto-refresh checkbox
4. ✅ Look for errors in terminal running consumer
5. ✅ Check consumer thread is running (see statistics tab)

**Manual test (from Node 3):**
```powershell
# Check if topic has messages
docker exec -it kafka kafka-console-consumer --topic demo-topic --from-beginning --bootstrap-server localhost:9092 --max-messages 5
```

---

### Problem: Consumer stops receiving messages

**Symptoms:**
- Was working but now stuck
- Last message timestamp old

**Solutions:**
1. ✅ Click "⏹️ Stop Consuming" then "▶️ Start Consuming"
2. ✅ Check if Kafka (Node 3) is still running
3. ✅ Refresh browser page
4. ✅ Check Kafka broker logs
5. ✅ Restart Streamlit app

---

## 🔐 Authentication Issues

### Problem: Login fails with 401 Unauthorized

**Symptoms:**
```
POST /auth/login HTTP/1.1" 401 Unauthorized
```

**Solutions:**
1. ✅ Use correct password:
   - admin: **admin123** (NOT admin)
   - user1: **123456** (NOT user123)
2. ✅ Check `auth_users` table exists in Supabase
3. ✅ Verify `auth_schema.sql` was run
4. ✅ Check password_hash column has values
5. ✅ Test with admin account first

**Verify credentials in database:**
```sql
-- Run in Supabase SQL Editor
SELECT username, role, is_active FROM auth_users;
```

---

### Problem: "Invalid token" error

**Symptoms:**
- Can login but subsequent requests fail
- Error: Invalid authentication credentials

**Solutions:**
1. ✅ Check JWT_SECRET is set in `.env`
2. ✅ Ensure JWT_SECRET is same on all requests
3. ✅ Token might be expired (24hr expiry)
4. ✅ Logout and login again
5. ✅ Clear browser cache/cookies

---

## 📊 Database Issues

### Problem: Tables not found

**Symptoms:**
```
relation "auth_users" does not exist
relation "topics" does not exist
```

**Solutions:**
1. ✅ Login to Supabase Dashboard
2. ✅ Go to SQL Editor
3. ✅ Run `auth_schema.sql` (New Query → paste → Run)
4. ✅ Run `database_schema.sql` (New Query → paste → Run)
5. ✅ Check Table Editor - tables should appear

---

### Problem: RLS policy blocking access

**Symptoms:**
```
new row violates row-level security policy
```

**Solutions:**
1. ✅ Ensure using SUPABASE_SERVICE_KEY (not ANON_KEY)
2. ✅ Check RLS policies allow service role
3. ✅ In SQL scripts, policies should have `USING (true)`
4. ✅ Temporarily disable RLS for testing:
   ```sql
   ALTER TABLE auth_users DISABLE ROW LEVEL SECURITY;
   ```

---

## 🖥️ Streamlit Issues

### Problem: "Port already in use"

**Symptoms:**
```
OSError: [WinError 10048] Only one usage of each socket address
```

**Solutions:**
1. ✅ Another Streamlit app using same port
2. ✅ Use different port: `--server.port 8504`
3. ✅ Kill process:
   ```powershell
   netstat -ano | findstr :8501
   taskkill /F /PID <PID>
   ```

---

### Problem: Streamlit keeps reloading

**Symptoms:**
- Page refreshes constantly
- "App is running" message keeps appearing

**Solutions:**
1. ✅ Disable auto-refresh checkbox
2. ✅ Remove `st.rerun()` calls if added
3. ✅ Check for infinite loops in code
4. ✅ Clear browser cache
5. ✅ Try incognito/private browsing

---

## 🔄 General Issues

### Problem: Everything was working, now it's not

**Symptoms:**
- Worked yesterday
- No changes made
- Now nothing connects

**Solutions:**
1. ✅ Check if IP addresses changed (ZeroTier can reassign)
2. ✅ Verify all services still running:
   - Node 2: `python backend.py` running
   - Node 3: `docker ps` shows 2 containers
3. ✅ Restart in order: Node 3 → Node 2 → Node 1 & 4
4. ✅ Check system time (JWT tokens expire)

---

### Problem: Demo day and nothing works!

**Panic Solutions (in order):**

1. **Check ZeroTier** (most common issue)
   ```powershell
   # On each node
   ipconfig | findstr "ZeroTier"
   # Verify IPs match configuration
   ```

2. **Restart everything in order:**
   ```powershell
   # Node 3
   docker-compose -f node3_docker-compose.yml restart
   # Wait 30 seconds
   
   # Node 2 - Ctrl+C both terminals, restart:
   python backend.py
   streamlit run node2_admin_user_portal.py --server.port 8502
   
   # Node 1
   streamlit run node1_producer.py --server.port 8501
   
   # Node 4
   streamlit run node4_consumer.py --server.port 8503
   ```

3. **Test connectivity:**
   ```powershell
   # From any node
   curl http://NODE2_IP:8000/health
   telnet NODE3_IP 9092
   ```

4. **Use backup accounts:**
   - admin/admin123
   - user1/123456
   - user2/123456

5. **Simplest demo flow:**
   - Node 2 admin: Approve "news" topic
   - Node 1 user1: Publish to "news"
   - Node 4 user1: Subscribe to "news", start consuming
   - Show message appear!

---

## 📞 Emergency Contacts

If nothing works, check these resources:

1. **Documentation:**
   - `QUICK_START.md` - Fast reference
   - `NODE*_SETUP_CARD.md` - Individual node guides
   - `DISTRIBUTED_SETUP_GUIDE.md` - Complete guide

2. **Logs to check:**
   - Node 2 backend: Terminal output
   - Node 3 Kafka: `docker logs kafka`
   - Node 3 Zookeeper: `docker logs zookeeper`
   - Streamlit apps: Terminal output
   - Browser console: F12 → Console tab

3. **Quick health checks:**
   ```powershell
   # Node 2
   curl http://localhost:8000/health
   
   # Node 3
   docker ps
   docker logs kafka --tail 20
   
   # Any node
   ping NODE3_IP
   telnet NODE3_IP 9092
   ```

---

## ✅ Prevention Checklist

To avoid issues in the future:

- [ ] Document your working IP addresses
- [ ] Test connectivity BEFORE demo day
- [ ] Have backup laptop ready
- [ ] Screenshot working configuration
- [ ] Practice demo flow 2-3 times
- [ ] Keep all nodes on same network
- [ ] Don't change firewall settings day-of
- [ ] Arrive early to test setup
- [ ] Have mobile hotspot as backup network
- [ ] Know how to quickly restart each component

---

## 🎓 Learning from Errors

Common mistakes and lessons:

| Mistake | Lesson |
|---------|--------|
| Used localhost instead of ZeroTier IP | Always use network IPs for distributed systems |
| Started Node 1 before Node 3 | Always start Kafka first (30s wait) |
| Forgot to approve topics | Admin must approve before use |
| Wrong password (user123 vs 123456) | Check database for actual hashes |
| Firewall blocking ports | Always test connectivity |
| Docker not running | Check Docker Desktop before starting |

---

**Remember: Most issues are configuration or connectivity problems!** 🔧

**Stay calm, check logs, test connectivity, restart services in order.** 💪

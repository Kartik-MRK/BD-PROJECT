# 📥 NODE 4 - CONSUMER SETUP CARD

## Quick Info
- **Purpose:** Subscribe to topics and consume messages
- **File:** `node4_consumer.py`
- **Port:** 8503

---

## Setup Steps

### 1. Install Dependencies
```powershell
pip install streamlit kafka-python-ng requests
```

### 2. Configure IPs
Edit `node4_consumer.py` lines 22-23:
```python
BACKEND_API_URL = "http://192.168.191.___:8000"  # Node 2 IP
KAFKA_BROKER = "192.168.191.___:9092"            # Node 3 IP
```

### 3. Run
```powershell
streamlit run node4_consumer.py --server.port 8503
```

### 4. Access
Browser: `http://localhost:8503`

---

## Login Credentials
- **Admin:** admin / admin123
- **User:** user1 / 123456

---

## Features
✅ Login authentication
✅ Subscribe to topics
✅ View subscribed topics
✅ Start/stop message consumption
✅ Live message feed with auto-refresh
✅ Filter messages by topic
✅ Message statistics
✅ Consumer group management

---

## How to Use

### 1. Subscribe to Topics
- Login with credentials
- Go to "Subscribe to Topics" tab
- Click "Subscribe" next to desired topics
- View active subscriptions

### 2. Start Consuming
- After subscribing, click "▶️ Start Consuming"
- Consumer runs in background thread
- Messages appear in real-time

### 3. View Messages
- Go to "📨 Live Messages" tab
- Enable "Auto-refresh" for real-time updates
- Filter by specific topic
- View message details (partition, offset, timestamp)

### 4. View Statistics
- Go to "📊 Statistics" tab
- See messages per topic
- Consumer status (active/stopped)
- Connection information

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
- Test: `curl http://NODE2_IP:8000/health`

### Error: "Consumer error"
- Verify Node 3 Kafka is running
- Check Kafka IP is correct
- Ensure topics exist and are approved

### No messages appearing
- Verify "Start Consuming" was clicked
- Check consumer status (should be 🟢 Active)
- Ensure messages are being published from Node 1
- Try enabling auto-refresh

### Auto-refresh not working
- Click "Start Consuming" first
- Enable "Auto-refresh" checkbox
- Check console for errors (F12)

---

## Consumer Groups

Each user gets their own consumer group:
```
consumer_group_<username>
```

Benefits:
- Independent offset tracking per user
- Each user sees all messages
- No message conflicts between users

To check consumer groups from Node 3:
```powershell
docker exec -it kafka kafka-consumer-groups --list --bootstrap-server localhost:9092
```

---

## Message Format

Messages displayed with:
- **Topic** - Which topic message came from
- **Partition** - Partition number (0, 1, 2...)
- **Offset** - Message position in partition
- **Timestamp** - When message was published
- **Received At** - When consumer received it
- **Value** - Message content (JSON or text)

---

## What This Node Does

### Background Thread
1. Connects to Kafka broker on Node 3
2. Subscribes to selected topics
3. Polls for new messages continuously
4. Stores messages in session state
5. Updates UI in real-time

### UI Components
1. **Subscribe Tab** - Manage topic subscriptions
2. **Messages Tab** - View live message feed
3. **Statistics Tab** - Monitor consumption metrics

---

## Network Diagram
```
Node 3 (Kafka)
     ↓ (consume messages)
Node 4 (Consumer)
     ↑ (API call)
Node 2 (Backend) - Get subscriptions
```

---

## Performance Tips

### For High-Volume Topics
- Disable auto-refresh to reduce UI load
- Filter by specific topic
- Messages limited to latest 100

### For Multiple Topics
- Subscribe only to needed topics
- Stop consuming when not actively viewing
- Check statistics for message counts

---

## For Demo

### Setup
1. Start this node: `streamlit run node4_consumer.py --server.port 8503`
2. Login as user1/123456

### Demo Flow
1. **Show subscription:**
   - Go to "Subscribe to Topics" tab
   - Subscribe to "news" topic
   - Show confirmation "✓ Subscribed"

2. **Start consuming:**
   - Click "▶️ Start Consuming"
   - Show status changes to 🟢 Active

3. **Receive messages:**
   - Go to "📨 Live Messages" tab
   - Enable auto-refresh
   - Have Node 1 publish a message
   - **Show message appear in real-time!**

4. **Show details:**
   - Click on message expander
   - Show partition, offset, timestamp
   - Show message content

5. **Show statistics:**
   - Go to "📊 Statistics" tab
   - Show message count per topic
   - Show consumer status

---

## Advanced Features

### Auto-Refresh
- Updates every 2 seconds when enabled
- Shows latest messages at top
- No need to manually refresh

### Message Filtering
- Select specific topic from dropdown
- Only shows messages from that topic
- Useful for high-volume systems

### Consumer Control
- Start consuming - Begin receiving messages
- Stop consuming - Pause message reception
- Independent per user session

---

## Offset Management

Consumer maintains offset automatically:
- **auto_offset_reset='latest'** - Only new messages
- **enable_auto_commit=True** - Auto-save position
- Each user has independent offsets

To reset offset (from Node 3):
```powershell
docker exec -it kafka kafka-consumer-groups --bootstrap-server localhost:9092 --group consumer_group_user1 --reset-offsets --to-earliest --topic news --execute
```

---

## Multi-User Support

Multiple users can consume simultaneously:
- Each has own consumer group
- Independent message tracking
- No interference between users
- All users see all messages

---

## Dependencies
- streamlit - Web UI
- kafka-python-ng - Kafka consumer
- requests - API calls

---

## Session State

Maintains:
- `auth_token` - Authentication
- `username` - Current user
- `subscribed_topics` - Active subscriptions
- `messages` - Received messages (max 100)
- `consumer_thread` - Background thread
- `stop_consuming` - Control flag

---

## Debugging

### Enable Debug Mode
Add to code:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Check Consumer Group
From Node 3:
```powershell
docker exec -it kafka kafka-consumer-groups --describe --group consumer_group_user1 --bootstrap-server localhost:9092
```

### Check Topic Messages
From Node 3:
```powershell
docker exec -it kafka kafka-console-consumer --topic news --from-beginning --bootstrap-server localhost:9092
```

---

## Important Notes

⚠️ **Start consuming** before messages will appear

⚠️ **Background thread** runs even when viewing other tabs

⚠️ **Logout** stops the consumer automatically

⚠️ **Latest messages only** - Won't see historical messages

---

## Quick Reference

| Tab | Purpose |
|-----|---------|
| Subscribe to Topics | Manage subscriptions |
| Live Messages | View incoming messages |
| Statistics | Monitor metrics |

| Button | Action |
|--------|--------|
| ▶️ Start Consuming | Begin receiving messages |
| ⏹️ Stop Consuming | Pause message reception |
| Auto-refresh | Enable/disable live updates |

---

## Demo Script

```
1. "Let me show you the consumer node..."
2. Login → user1 / 123456
3. "First, I'll subscribe to the 'news' topic"
4. Click Subscribe → Show "✓ Subscribed"
5. "Now I'll start consuming messages"
6. Click "▶️ Start Consuming"
7. "Watch what happens when someone publishes..."
8. (Have partner publish from Node 1)
9. "And there it is! The message appeared in real-time!"
10. Click message → Show details (partition, offset)
11. Go to Statistics → Show message count
```

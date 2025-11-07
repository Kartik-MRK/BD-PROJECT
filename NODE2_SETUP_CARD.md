# 🎛️ NODE 2 - ADMIN & USER PORTAL SETUP CARD

## Quick Info
- **Purpose:** Admin/User portal + Backend API + Database
- **Files:** `node2_admin_user_portal.py`, `backend.py`
- **Ports:** 8502 (UI), 8000 (API)

---

## Setup Steps

### 1. Install Dependencies
```powershell
pip install streamlit requests fastapi uvicorn kafka-python-ng supabase python-jose passlib psycopg2-binary
```

### 2. Configure Environment
Create `.env` file:
```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your_anon_key
SUPABASE_SERVICE_KEY=your_service_key
KAFKA_BROKER=192.168.191.___:9092  # Node 3 IP
JWT_SECRET=your_secret_key
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24
```

### 3. Setup Database
- Login to Supabase Dashboard
- SQL Editor → Run `auth_schema.sql`
- SQL Editor → Run `database_schema.sql`

### 4. Configure Kafka IP
Edit `node2_admin_user_portal.py` line 18:
```python
KAFKA_BROKER = "192.168.191.___:9092"  # Node 3 IP
```

### 5. Start Backend (Terminal 1)
```powershell
python backend.py
```
Should see: `Uvicorn running on http://0.0.0.0:8000`

### 6. Start Portal (Terminal 2)
```powershell
streamlit run node2_admin_user_portal.py --server.port 8502
```

### 7. Access
- Portal: `http://localhost:8502`
- API Docs: `http://localhost:8000/docs`

---

## Login Credentials
- **Admin:** admin / admin123
- **User:** user1 / 123456

---

## Admin Features
✅ Approve/reject topic requests
✅ View all topics (pending/approved/rejected)
✅ Deactivate topics
✅ Full system access

## User Features
✅ Request new topics
✅ Publish messages to approved topics
✅ View all topics
✅ See topic status

---

## Backend API Endpoints
```
GET  /health              - Health check
POST /auth/login          - User login
POST /auth/register       - Register user
GET  /topics              - List topics
POST /topics/request      - Request topic
POST /topics/approve      - Approve topic (admin)
POST /publish             - Publish message
GET  /topics/subscriptions - User subscriptions
```

---

## Test Connectivity
```powershell
# Test backend health
curl http://localhost:8000/health

# Test Kafka connection from this node
telnet 192.168.191.___:9092
```

---

## Troubleshooting

### Backend won't start
- Check if port 8000 is in use: `netstat -an | findstr 8000`
- Verify `.env` file exists
- Check Supabase credentials

### Portal shows "Cannot connect to backend"
- Ensure backend.py is running in Terminal 1
- Check: `curl http://localhost:8000/health`

### Login fails with 401
- Verify `auth_schema.sql` was run in Supabase
- Check Supabase service key is correct
- Use correct password: admin123 or 123456

### Topics not creating in Kafka
- Verify Kafka (Node 3) is running
- Check KAFKA_BROKER IP in `.env`
- Check backend logs for errors

---

## Database Tables
- `auth_users` - User authentication
- `users` - User profiles
- `topics` - Kafka topics
- `user_subscriptions` - Topic subscriptions
- `message_log` - Message history

---

## What This Node Does

### Backend (`backend.py`)
1. Provides REST API for authentication
2. Manages topics in database
3. Creates Kafka topics when approved
4. Publishes messages to Kafka
5. Manages user subscriptions

### Portal (`node2_admin_user_portal.py`)
1. User/Admin authentication UI
2. Topic request interface
3. Topic approval interface (admin)
4. Message publishing UI
5. Topic management dashboard

---

## Network Diagram
```
Other Nodes → Node 2 (Backend API) → Supabase Database
                ↓
            Node 3 (Kafka)
```

---

## For Demo

### As Admin:
1. Start backend: `python backend.py`
2. Start portal: `streamlit run node2_admin_user_portal.py --server.port 8502`
3. Login as admin/admin123
4. Go to "Pending Requests" tab
5. Approve a topic request
6. Show topic is now "approved"

### As User:
1. Login as user1/123456
2. Go to "Request Topic" tab
3. Enter topic name: "demo-topic"
4. Enter description: "Demo for presentation"
5. Submit request
6. Show it appears as "pending"

---

## Important Files on This Node
- `backend.py` - FastAPI server
- `node2_admin_user_portal.py` - Streamlit UI
- `database.py` - Database operations
- `config.py` - Configuration
- `.env` - Environment variables
- `auth_schema.sql` - Auth table schema
- `database_schema.sql` - Main database schema

# 🚀 Setup Guide - Dynamic Kafka Streaming with Authentication

## 📋 Overview
This project has been upgraded with:
- ✅ Supabase PostgreSQL database integration
- ✅ JWT-based authentication
- ✅ User login/registration system
- ✅ Role-based access control (Admin/User)
- ✅ Complete Streamlit frontend with login
- ✅ Topic approval workflow
- ✅ Message logging

## 🗄️ Step 1: Database Setup (Supabase)

### 1.1 Run Main Schema
1. Go to [Supabase Dashboard](https://app.supabase.com)
2. Open your project: `https://fsgjljolrxjnhzbuuzvj.supabase.co`
3. Navigate to **SQL Editor**
4. Copy content from `database_schema.sql`
5. Run the SQL
6. Verify tables created: `topics`, `users`, `user_subscriptions`, `message_log`

### 1.2 Run Authentication Schema
1. Stay in **SQL Editor**
2. Copy content from `auth_schema.sql`
3. Run the SQL
4. Verify `auth_users` table created
5. Check default users are inserted

### 1.3 Default Credentials
After running `auth_schema.sql`:
- **Admin Account:**
  - Username: `admin`
  - Password: `admin123`
  
- **Regular Users:**
  - Username: `user1` Password: `user123`
  - Username: `user2` Password: `user123`

## 🔧 Step 2: Project Setup

### 2.1 Navigate to Project Directory
```powershell
cd "e:\College_Documents\sem-5\BD\Project Dynamic Kafka\dynamic-kafka-streaming"
```

### 2.2 Create Virtual Environment
```powershell
# Create virtual environment
python -m venv .venv

# Activate (PowerShell)
.\.venv\Scripts\Activate.ps1

# Or (CMD)
.venv\Scripts\activate.bat
```

### 2.3 Install Dependencies
```powershell
pip install -r requirements.txt
```

**Installed packages:**
- `fastapi` - REST API framework
- `uvicorn` - ASGI server
- `kafka-python` - Kafka client
- `streamlit` - Web frontend
- `supabase` - Database client
- `python-jose` - JWT handling
- `passlib` - Password hashing
- `python-dotenv` - Environment variables

## 🐳 Step 3: Start Kafka

### 3.1 Start Docker Containers
```powershell
docker-compose up -d
```

### 3.2 Verify Kafka is Running
```powershell
docker ps
```

You should see:
- `zookeeper` (port 2181)
- `kafka` (port 9092)

### 3.3 Check Logs (Optional)
```powershell
docker logs kafka
docker logs zookeeper
```

## 🎯 Step 4: Run the Application

### 4.1 Start Backend (Terminal 1)
```powershell
# Make sure venv is activated
python backend.py
```

Backend will run on: **http://localhost:8000**

### 4.2 Start Frontend (Terminal 2)
```powershell
# Make sure venv is activated
streamlit run frontend.py
```

Frontend will run on: **http://localhost:8501**

## ✅ Step 5: Test the System

### 5.1 Access Frontend
1. Open browser: http://localhost:8501
2. You'll see the **Login Page**

### 5.2 Login as Admin
1. Enter:
   - Username: `admin`
   - Password: `admin123`
2. Click **Login**
3. You're now logged in as admin!

### 5.3 Test Admin Features
As admin, you can:
- ✅ Create topics (auto-approved)
- ✅ Approve/reject pending topics
- ✅ Publish messages
- ✅ Consume messages
- ✅ View all topics

### 5.4 Test Regular User
1. Logout from admin
2. Login as `user1` / `user123`
3. As regular user:
   - ✅ Create topics (needs admin approval)
   - ✅ Publish to approved topics
   - ✅ Consume messages
   - ❌ Cannot approve topics

### 5.5 Test Registration
1. Go to **Register** tab
2. Create a new account
3. You're automatically logged in!

## 📚 API Endpoints

### Authentication Endpoints
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login user
- `GET /auth/me` - Get current user info
- `GET /auth/verify` - Verify token

### Topic Endpoints (Protected)
- `GET /topics` - List Kafka topics
- `GET /topics/database` - List topics from DB
- `GET /topics/approved` - List approved topics
- `POST /create_topic` - Create topic
- `POST /topics/approve` - Approve topic (Admin only)

### Message Endpoints (Protected)
- `POST /publish` - Publish message
- `GET /consume` - Consume from Kafka
- `GET /messages/topic/{topic_name}` - Get message history

### Test API directly:
Visit: **http://localhost:8000/docs** (Swagger UI)

## 🔐 Authentication Flow

### 1. User Registration/Login
```
User enters credentials → Backend verifies → Returns JWT token
```

### 2. Protected API Calls
```
Frontend sends request with JWT → Backend verifies token → Returns data
```

### 3. Role-Based Access
```
- Admin: Full access (create, approve, publish, consume)
- User: Limited access (create pending topics, publish, consume)
```

## 📖 Complete Workflow Example

### Scenario: User1 wants to create and use a topic

1. **Login as user1**
   ```
   Username: user1
   Password: user123
   ```

2. **Create a topic**
   - Go to sidebar → "Create New Topic"
   - Name: `weather-updates`
   - Description: `Real-time weather data`
   - Click "Create Topic"
   - Status: **Pending** (needs admin approval)

3. **Admin approves** (login as admin)
   - See "Admin: Topic Approval" section
   - Find `weather-updates`
   - Click "✅ Approve"
   - Topic is now in Kafka!

4. **User1 publishes message**
   - Login back as user1
   - Select topic: `weather-updates`
   - Enter JSON message:
     ```json
     {
       "city": "Bangalore",
       "temperature": 25,
       "humidity": 60,
       "timestamp": "2025-11-05T10:00:00Z"
     }
     ```
   - Click "📤 Publish"
   - Message sent to Kafka!

5. **Consume messages**
   - Select topic: `weather-updates`
   - Click "📥 Consume All Messages"
   - See your published message!

## 🛠️ Troubleshooting

### Issue: Login not working
**Solution:**
1. Verify database schema ran successfully
2. Check `auth_users` table has default users
3. Verify backend is running on port 8000
4. Check browser console for errors

### Issue: "Topic not approved" error when publishing
**Solution:**
1. Login as admin
2. Go to "Admin: Topic Approval"
3. Approve the pending topic
4. Try publishing again

### Issue: Kafka connection error
**Solution:**
```powershell
# Restart Kafka
docker-compose down
docker-compose up -d

# Check status
docker ps
docker logs kafka
```

### Issue: Module not found errors
**Solution:**
```powershell
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Issue: Token expired
**Solution:**
- Simply logout and login again
- Token expires after 24 hours

## 📊 Database Tables

### auth_users
- Stores user credentials (username, email, password_hash)
- Role (admin/user)
- Login tracking

### topics
- Topic metadata
- Status (pending, approved, rejected, inactive)
- Created by info

### users
- User profiles (linked to auth_users)

### user_subscriptions
- User-topic relationships

### message_log
- Message history for analytics

## 🔒 Security Notes

1. **Default Passwords:** Change them immediately in production!
2. **JWT Secret:** Update `JWT_SECRET` in `.env` for production
3. **HTTPS:** Use HTTPS in production (not HTTP)
4. **Database:** RLS policies enabled on all tables
5. **Passwords:** Stored as SHA-256 hashes

## 🎨 Frontend Features

### Login Page
- Clean authentication UI
- Login and Registration tabs
- Input validation
- Error handling

### Main Dashboard
- User info display
- Logout button
- Topic management
- Message publishing/consuming

### Admin Panel
- Topic approval interface
- Pending topics list
- One-click approve/reject

### Topics View
- Kafka topics
- Approved topics
- All database topics with status

## 📝 Files Created/Modified

### New Files:
- `config.py` - Configuration management
- `database.py` - Database operations
- `auth_schema.sql` - Authentication schema

### Modified Files:
- `backend.py` - Added authentication & database integration
- `frontend.py` - Complete rewrite with login system
- `requirements.txt` - Updated dependencies
- `.env` - Added JWT_SECRET

### Existing Files (Unchanged):
- `database_schema.sql` - Main database schema
- `docker-compose.yml` - Kafka setup
- `.gitignore` - Git ignore rules

## 🚀 Quick Start Commands

```powershell
# Setup (one time)
cd "e:\College_Documents\sem-5\BD\Project Dynamic Kafka\dynamic-kafka-streaming"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
docker-compose up -d

# Run (every time)
# Terminal 1:
python backend.py

# Terminal 2:
streamlit run frontend.py

# Access:
# Frontend: http://localhost:8501
# Backend API: http://localhost:8000/docs
```

## ✨ What's New vs Old Version

### Before:
- ❌ No authentication
- ❌ No database
- ❌ Simple frontend
- ❌ No user management
- ❌ No access control

### After:
- ✅ JWT authentication
- ✅ Supabase PostgreSQL
- ✅ Full-featured frontend with login
- ✅ User registration/login
- ✅ Role-based access control
- ✅ Topic approval workflow
- ✅ Message logging
- ✅ Admin panel

## 📞 Support

If you encounter issues:
1. Check this guide
2. Verify all services are running
3. Check logs (backend terminal, browser console)
4. Verify database schemas ran successfully
5. Test API directly at http://localhost:8000/docs

---

**🎉 Everything is ready! Start with Step 1 and work your way through!**

Login credentials:
- Admin: `admin` / `admin123`
- User: `user1` / `user123`

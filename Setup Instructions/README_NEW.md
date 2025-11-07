# 🌊 Dynamic Kafka Streaming with Authentication

A production-ready real-time streaming platform built with **Apache Kafka**, **FastAPI**, **Streamlit**, and **Supabase PostgreSQL** featuring complete user authentication, role-based access control, and comprehensive message management.

## ✨ Features

### Core Features
- 🔐 **JWT Authentication** - Secure user login and registration
- 👥 **Role-Based Access Control** - Admin and user roles with different permissions
- 🗄️ **Supabase PostgreSQL** - Cloud-hosted database for all operations
- 📊 **Topic Management** - Create, approve, and manage Kafka topics
- 📤 **Message Publishing** - Publish messages to Kafka with database logging
- 📥 **Message Consumption** - Real-time and historical message retrieval
- 🎨 **Modern Web Interface** - Clean Streamlit-based frontend with login
- ⚡ **Real-Time Streaming** - WebSocket support for live data
- 📝 **Message History** - Complete audit trail of all messages
- ✅ **Topic Approval Workflow** - Admin approval for new topics

### Security Features
- Password hashing (SHA-256)
- JWT token-based authentication
- Protected API endpoints
- Row-Level Security (RLS) in database
- CORS configuration
- Secure credential management

## 🛠️ Technology Stack

- **Backend:** FastAPI (Python)
- **Frontend:** Streamlit
- **Database:** Supabase PostgreSQL
- **Streaming:** Apache Kafka + Zookeeper
- **Authentication:** JWT (python-jose)
- **Deployment:** Docker + Docker Compose

## 📋 Prerequisites

- Python 3.8+
- Docker & Docker Compose
- Supabase account (free tier works)
- Git

## 🚀 Quick Start

### 1. Clone Repository
```bash
cd "e:\College_Documents\sem-5\BD\Project Dynamic Kafka\dynamic-kafka-streaming"
```

### 2. Setup Database
1. Go to [Supabase Dashboard](https://app.supabase.com)
2. Open SQL Editor
3. Run `database_schema.sql` (main schema)
4. Run `auth_schema.sql` (authentication)
5. Verify tables are created

### 3. Install Dependencies
```powershell
# Run the quick start script
.\quickstart.ps1

# Or manually:
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 4. Start Services
```powershell
# Start Kafka
docker-compose up -d

# Terminal 1: Backend
python backend.py

# Terminal 2: Frontend
streamlit run frontend.py
```

### 5. Access & Login
- **Frontend:** http://localhost:8501
- **Backend API:** http://localhost:8000/docs
- **Default Admin:** `admin` / `admin123`
- **Default User:** `user1` / `user123`

## 📚 Documentation

- **[SETUP_COMPLETE.md](SETUP_COMPLETE.md)** - Detailed setup guide with troubleshooting
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Complete overview of all changes
- **[API_REFERENCE.md](API_REFERENCE.md)** - API endpoint documentation (if exists)

## 🎯 User Roles & Permissions

### Admin Role
- ✅ Create topics (auto-approved)
- ✅ Approve/reject pending topics
- ✅ Publish messages to all topics
- ✅ Consume messages
- ✅ View all data
- ✅ Manage users

### User Role
- ✅ Register and login
- ✅ Create topics (requires approval)
- ✅ Publish to approved topics
- ✅ Consume messages
- ✅ View approved topics
- ❌ Cannot approve topics

## 📖 Usage Example

### 1. Login
```
Open http://localhost:8501
Enter: admin / admin123
Click Login
```

### 2. Create Topic (User)
```
Sidebar → "Create New Topic"
Name: weather-updates
Description: Real-time weather data
Click "Create Topic"
Status: Pending (if user) or Approved (if admin)
```

### 3. Approve Topic (Admin)
```
Admin Panel → "Pending Topics"
Find: weather-updates
Click "✅ Approve"
Topic now live in Kafka!
```

### 4. Publish Message
```
Select Topic: weather-updates
Enter JSON:
{
  "city": "Bangalore",
  "temperature": 25,
  "humidity": 60
}
Click "📤 Publish"
```

### 5. Consume Messages
```
Select Topic: weather-updates
Click "📥 Consume All Messages"
View messages in real-time!
```

## 🗄️ Database Schema

### Tables

#### auth_users (Authentication)
- User credentials (username, email, password_hash)
- Role management (admin/user)
- Login tracking
- Account status

#### topics (Topic Management)
- Topic metadata
- Status tracking (pending, approved, rejected, inactive)
- Kafka configuration (partitions, replication)
- Creator information

#### users (User Profiles)
- User information
- Email addresses

#### user_subscriptions (Subscriptions)
- User-topic relationships
- Active/inactive tracking

#### message_log (Message History)
- Message content (JSONB)
- Publisher information
- Timestamps

## 🔌 API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login user
- `GET /auth/me` - Get current user info
- `GET /auth/verify` - Verify token

### Topics (Protected)
- `GET /topics` - List Kafka topics
- `GET /topics/database` - List topics from DB
- `GET /topics/approved` - List approved topics
- `POST /create_topic` - Create new topic
- `POST /topics/approve` - Approve topic (Admin only)

### Messages (Protected)
- `POST /publish` - Publish message
- `GET /consume` - Consume from Kafka
- `GET /messages/topic/{topic_name}` - Get message history

### Health
- `GET /` - Service info
- `GET /health` - Health check

**Interactive API Docs:** http://localhost:8000/docs

## 🔐 Default Credentials

**⚠️ Change these in production!**

| Username | Password | Role  | Access Level |
|----------|----------|-------|--------------|
| admin    | admin123 | admin | Full         |
| user1    | user123  | user  | Limited      |
| user2    | user123  | user  | Limited      |

## 📁 Project Structure

```
dynamic-kafka-streaming/
├── config.py              # Configuration management
├── database.py            # Database operations
├── backend.py             # FastAPI backend with auth
├── frontend.py            # Streamlit frontend with login
├── database_schema.sql    # Main database schema
├── auth_schema.sql        # Authentication schema
├── requirements.txt       # Python dependencies
├── docker-compose.yml     # Kafka setup
├── .env                   # Environment variables (DO NOT COMMIT)
├── .env.example           # Environment template
├── quickstart.ps1         # Quick start script
├── SETUP_COMPLETE.md      # Detailed setup guide
├── PROJECT_SUMMARY.md     # Complete overview
└── README.md              # This file
```

## 🛡️ Security Best Practices

1. **Environment Variables:**
   - Never commit `.env` file
   - Use `.env.example` as template
   - Change `JWT_SECRET` in production

2. **Passwords:**
   - Change default credentials immediately
   - Use strong passwords (12+ characters)
   - Passwords are hashed with SHA-256

3. **JWT Tokens:**
   - 24-hour expiration
   - Stored in session state
   - Include user role for RBAC

4. **Database:**
   - RLS enabled on all tables
   - Service role for backend access
   - Input validation on all operations

## 🔧 Configuration

Edit `.env` file:

```env
# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your-service-role-key

# Kafka
KAFKA_BROKER=localhost:9092
KAFKA_TIMEOUT_MS=5000

# Security
JWT_SECRET=your-secret-key-change-in-production

# App
DEBUG=True
```

## 🐛 Troubleshooting

### Login Issues
```powershell
# Verify database schemas ran successfully
# Check Supabase dashboard → Tables → auth_users
```

### Kafka Connection
```powershell
docker-compose down
docker-compose up -d
docker logs kafka
```

### Module Not Found
```powershell
pip install -r requirements.txt --force-reinstall
```

### Token Expired
```
Simply logout and login again (24-hour expiration)
```

For more troubleshooting, see [SETUP_COMPLETE.md](SETUP_COMPLETE.md)

## 🎨 Screenshots

### Login Page
- Clean authentication interface
- Login and Registration tabs
- Input validation
- Error handling

### Main Dashboard
- User information sidebar
- Topic creation and management
- Message publishing interface
- Message consumption display

### Admin Panel
- Pending topics approval
- One-click approve/reject
- Topic status overview

## 📊 Workflow

```
User Registration → Login → JWT Token → 
Create Topic → Admin Approval → Topic in Kafka →
Publish Message → Kafka + DB Log →
Consume Message → View History
```

## 🚀 Advanced Features

### WebSocket Support
Real-time message streaming via WebSocket:
```javascript
ws://localhost:8000/ws/consume/{topic}
```

### Message Logging
All messages logged to database:
- Complete audit trail
- Search by topic
- Filter by date/user
- JSON content storage

### Topic Approval
Multi-stage workflow:
1. User creates topic (pending)
2. Admin reviews and approves
3. Topic created in Kafka
4. Ready for messages

## 🧪 Testing

### Manual Testing
1. Start all services
2. Login as admin
3. Create a topic
4. Publish a message
5. Consume messages
6. Check database logs

### API Testing
Use Swagger UI: http://localhost:8000/docs

### Load Testing
```bash
# Use tools like Apache Bench or Locust
ab -n 1000 -c 10 http://localhost:8000/health
```

## 📈 Performance

- **Database:** Indexed for fast queries
- **Kafka:** Configurable partitions for parallelism
- **API:** Async support via FastAPI
- **Frontend:** Session state for caching

## 🔄 Updates & Maintenance

### Update Dependencies
```powershell
pip install -r requirements.txt --upgrade
```

### Backup Database
```sql
-- Use Supabase dashboard → Database → Backups
-- Or use pg_dump for manual backups
```

### Monitor Kafka
```powershell
docker logs kafka --follow
```

## 📞 Support

- **Documentation:** See `SETUP_COMPLETE.md`
- **Issues:** Check troubleshooting section
- **API Docs:** http://localhost:8000/docs

## 📝 License

See [LICENSE](LICENSE) file for details.

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Make changes
4. Test thoroughly
5. Submit pull request

## 🌟 Features Roadmap

- [ ] Email verification
- [ ] Password reset flow
- [ ] Two-factor authentication
- [ ] Advanced analytics dashboard
- [ ] Message search functionality
- [ ] Export/import data
- [ ] Notification system
- [ ] API rate limiting
- [ ] Docker image for deployment

## 📚 Learn More

- [Apache Kafka Documentation](https://kafka.apache.org/documentation/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [Supabase Documentation](https://supabase.com/docs)

---

**🎉 Built with ❤️ using Kafka, FastAPI, Streamlit, and Supabase**

**Quick Start:** Run `.\quickstart.ps1` and follow `SETUP_COMPLETE.md`

**Login:** `admin` / `admin123`

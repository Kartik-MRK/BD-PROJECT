# Setup Guide - Dynamic Kafka Streaming with Supabase

## 📋 Prerequisites

- Python 3.8+
- Docker & Docker Compose (for Kafka)
- Supabase account with a project created
- Git

## 🗄️ Step 1: Database Setup (Supabase)

### 1.1 Go to Supabase Dashboard
1. Login to [Supabase](https://supabase.com)
2. Open your project: `https://fsgjljolrxjnhzbuuzvj.supabase.co`

### 1.2 Run Database Schema
1. Navigate to **SQL Editor** in Supabase dashboard
2. Open the `database_schema.sql` file from this repository
3. Copy the entire content and paste it into the SQL Editor
4. Click **Run** to execute the schema
5. Verify tables are created: Go to **Table Editor** and check for:
   - `topics`
   - `users`
   - `user_subscriptions`
   - `message_log`

### 1.3 Verify Sample Data (Optional)
The schema includes sample data. Check the `users` and `topics` tables to see:
- 3 sample users (admin, user1, user2)
- 3 sample topics (news, sports, weather)

## 🔧 Step 2: Project Setup

### 2.1 Clone the Repository
```bash
cd e:\College_Documents\sem-5\BD\Project
cd dynamic-kafka-streaming
```

### 2.2 Create Virtual Environment (Recommended)
```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1

# Windows CMD:
.venv\Scripts\activate.bat

# Linux/Mac:
source .venv/bin/activate
```

### 2.3 Install Dependencies
```bash
pip install -r requirements.txt
```

**Dependencies installed:**
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `kafka-python` - Kafka client
- `supabase` - Supabase Python client
- `psycopg2-binary` - PostgreSQL adapter
- `python-dotenv` - Environment variable management
- `pydantic` - Data validation

## 🐳 Step 3: Start Kafka with Docker

### 3.1 Start Kafka and Zookeeper
```bash
# Start containers
docker-compose up -d

# Verify containers are running
docker ps
```

You should see two containers:
- `zookeeper` (port 2181)
- `kafka` (port 9092)

### 3.2 Check Kafka Logs (Optional)
```bash
docker logs kafka
docker logs zookeeper
```

## 🔑 Step 4: Environment Configuration

The `.env` file has already been created with your Supabase credentials. To verify or update:

```bash
# View .env file (PowerShell)
cat .env

# Or edit in VS Code
code .env
```

**Important:** Never commit `.env` to version control! It's already in `.gitignore`.

## 🚀 Step 5: Run the Backend

### 5.1 Start the FastAPI Server
```bash
# Make sure you're in the project directory and venv is activated
python backend.py
```

Or using uvicorn directly:
```bash
uvicorn backend:app --reload --host 0.0.0.0 --port 8000
```

### 5.2 Verify Server is Running
- Open browser: http://localhost:8000
- You should see: `{"status": "Kafka Gateway with Database active", ...}`
- API docs: http://localhost:8000/docs (Swagger UI)

## ✅ Step 6: Test the Setup

### 6.1 Test Health Check
```bash
curl http://localhost:8000/health
```

### 6.2 Test Database Connection
```bash
# List all users
curl http://localhost:8000/users

# List all topics from database
curl http://localhost:8000/topics/database
```

### 6.3 Test Kafka Connection
```bash
# List Kafka topics
curl http://localhost:8000/topics
```

## 📚 API Endpoints Overview

### Health & Info
- `GET /` - Root endpoint
- `GET /health` - Health check

### Topic Management
- `GET /topics` - List Kafka topics
- `GET /topics/database` - List topics from DB
- `GET /topics/approved` - List approved topics
- `GET /topics/pending` - List pending topics
- `POST /topics/create` - Create new topic (pending)
- `POST /topics/approve` - Approve/reject topic
- `DELETE /topics/{topic_name}` - Delete topic

### Publishing & Consuming
- `POST /publish` - Publish message to topic
- `GET /consume?topic={name}` - Consume from Kafka
- `GET /consume/database/{topic_name}` - Get messages from DB

### User Management
- `GET /users` - List all users
- `GET /users/{username}` - Get specific user
- `POST /users/create` - Create new user
- `DELETE /users/{username}` - Delete user

### Subscriptions
- `POST /subscriptions/subscribe` - Subscribe user to topic
- `POST /subscriptions/unsubscribe` - Unsubscribe user
- `GET /subscriptions/user/{username}` - Get user's subscriptions
- `GET /subscriptions/topic/{topic_name}` - Get topic's subscribers

### Message Logs
- `GET /messages/all` - Get all recent messages
- `GET /messages/topic/{topic_name}` - Get messages for topic

## 🧪 Example Usage

### Create a New Topic
```bash
curl -X POST http://localhost:8000/topics/create \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "tech-news",
    "description": "Technology news updates",
    "created_by": "admin",
    "partitions": 2
  }'
```

### Approve the Topic
```bash
curl -X POST http://localhost:8000/topics/approve \
  -H "Content-Type: application/json" \
  -d '{
    "topic_name": "tech-news",
    "status": "approved"
  }'
```

### Create a User
```bash
curl -X POST http://localhost:8000/users/create \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com"
  }'
```

### Subscribe User to Topic
```bash
curl -X POST http://localhost:8000/subscriptions/subscribe \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "topic_name": "tech-news"
  }'
```

### Publish a Message
```bash
curl -X POST http://localhost:8000/publish \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "tech-news",
    "message": {
      "title": "AI Breakthrough",
      "content": "New AI model achieves human-level performance",
      "timestamp": "2025-11-04T10:00:00Z"
    },
    "published_by": "admin"
  }'
```

### Consume Messages
```bash
# From Kafka
curl "http://localhost:8000/consume?topic=tech-news"

# From Database
curl http://localhost:8000/consume/database/tech-news
```

## 🔧 Troubleshooting

### Kafka Connection Issues
```bash
# Check if Kafka is running
docker ps

# Restart Kafka
docker-compose restart kafka

# Check Kafka logs
docker logs kafka
```

### Database Connection Issues
```bash
# Verify .env file has correct credentials
cat .env

# Test Supabase connection directly
curl https://fsgjljolrxjnhzbuuzvj.supabase.co/rest/v1/topics \
  -H "apikey: YOUR_SERVICE_KEY" \
  -H "Authorization: Bearer YOUR_SERVICE_KEY"
```

### Python Dependencies Issues
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Or install individually
pip install fastapi uvicorn kafka-python supabase psycopg2-binary python-dotenv pydantic
```

## 📝 Notes

1. **Security:** The `.env` file contains sensitive credentials. Never share or commit it.
2. **Kafka Broker:** Default is `localhost:9092`. Change in `.env` if using remote Kafka.
3. **Port 8000:** Make sure port 8000 is available, or change it in the startup command.
4. **Database Schema:** Run `database_schema.sql` only once, or modify it to handle re-runs.

## 🎯 Next Steps

1. ✅ Database schema created
2. ✅ Backend connected to Supabase
3. ✅ Kafka integration working
4. ⏳ Create frontend for visualization
5. ⏳ Add authentication/authorization
6. ⏳ Implement real-time WebSocket streaming
7. ⏳ Add admin panel UI

## 📞 Support

If you encounter any issues:
1. Check the troubleshooting section above
2. Verify all prerequisites are met
3. Check Docker containers are running
4. Verify Supabase credentials are correct
5. Check application logs for detailed error messages

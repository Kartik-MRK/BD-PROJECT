# API Reference - Dynamic Kafka Streaming

Complete API documentation for all endpoints.

**Base URL:** `http://localhost:8000`

**Interactive Docs:** http://localhost:8000/docs (Swagger UI)

---

## 📋 Table of Contents
1. [Health & Info](#health--info)
2. [Topic Management](#topic-management)
3. [Publishing & Consuming](#publishing--consuming)
4. [User Management](#user-management)
5. [Subscriptions](#subscriptions)
6. [Message Logs](#message-logs)

---

## Health & Info

### GET `/`
Root endpoint with service information.

**Response:**
```json
{
  "status": "Kafka Gateway with Database active",
  "broker": "localhost:9092",
  "database": "Supabase PostgreSQL",
  "supabase_url": "https://fsgjljolrxjnhzbuuzvj.supabase.co"
}
```

### GET `/health`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "kafka_broker": "localhost:9092",
  "database": "connected",
  "users_count": 3
}
```

---

## Topic Management

### GET `/topics`
List all topics currently in Kafka broker.

**Response:**
```json
{
  "topics": ["news", "sports", "weather"],
  "count": 3
}
```

### GET `/topics/database`
List all topics from database with optional status filter.

**Query Parameters:**
- `status` (optional): Filter by status (pending, approved, rejected, inactive)

**Example:** `GET /topics/database?status=approved`

**Response:**
```json
{
  "topics": [
    {
      "id": 1,
      "topic_name": "news",
      "description": "General news topic",
      "created_by": "admin",
      "status": "approved",
      "partitions": 3,
      "replication_factor": 1,
      "created_at": "2025-11-04T10:00:00",
      "updated_at": "2025-11-04T10:00:00"
    }
  ],
  "count": 1
}
```

### GET `/topics/approved`
Get all approved topics.

**Response:**
```json
{
  "topics": [...],
  "count": 2
}
```

### GET `/topics/pending`
Get all pending topics awaiting approval.

**Response:**
```json
{
  "topics": [...],
  "count": 1
}
```

### POST `/topics/create`
Create a new topic in database (pending approval).

**Request Body:**
```json
{
  "topic": "tech-news",
  "description": "Technology news updates",
  "created_by": "admin",
  "partitions": 2,
  "replication": 1
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Topic created in database, pending approval",
  "topic": {
    "id": 4,
    "topic_name": "tech-news",
    "status": "pending",
    ...
  }
}
```

### POST `/topics/approve`
Approve, reject, or deactivate a topic. If approved, creates topic in Kafka.

**Request Body:**
```json
{
  "topic_name": "tech-news",
  "status": "approved"
}
```

**Possible status values:** `approved`, `rejected`, `inactive`

**Response:**
```json
{
  "status": "approved",
  "message": "Topic 'tech-news' approved and created in Kafka",
  "topic": "tech-news"
}
```

### DELETE `/topics/{topic_name}`
Delete a topic from database.

**Example:** `DELETE /topics/tech-news`

**Response:**
```json
{
  "status": "deleted",
  "topic": "tech-news"
}
```

---

## Publishing & Consuming

### POST `/publish`
Publish a message to an approved Kafka topic and log to database.

**Request Body:**
```json
{
  "topic": "tech-news",
  "message": {
    "title": "AI Breakthrough",
    "content": "New AI model achieves 99% accuracy",
    "timestamp": "2025-11-04T10:30:00Z"
  },
  "published_by": "john_doe"
}
```

**Response:**
```json
{
  "status": "sent",
  "topic": "tech-news",
  "message": {...},
  "published_by": "john_doe"
}
```

**Error Responses:**
- `404`: Topic not found in database
- `403`: Topic not approved

### GET `/consume`
Consume messages from Kafka topic in real-time.

**Query Parameters:**
- `topic` (required): Topic name to consume from

**Example:** `GET /consume?topic=tech-news`

**Response:**
```json
{
  "topic": "tech-news",
  "count": 5,
  "messages": [
    {
      "title": "AI Breakthrough",
      "content": "...",
      "timestamp": "2025-11-04T10:30:00Z"
    },
    ...
  ]
}
```

### GET `/consume/database/{topic_name}`
Get messages from database log for a topic.

**Query Parameters:**
- `limit` (optional, default: 100): Maximum number of messages

**Example:** `GET /consume/database/tech-news?limit=50`

**Response:**
```json
{
  "topic": "tech-news",
  "count": 5,
  "messages": [
    {
      "id": 1,
      "topic_id": 4,
      "message_content": {...},
      "published_at": "2025-11-04T10:30:00",
      "published_by": "john_doe"
    },
    ...
  ]
}
```

---

## User Management

### GET `/users`
List all users.

**Response:**
```json
{
  "users": [
    {
      "id": 1,
      "username": "admin",
      "email": "admin@example.com",
      "created_at": "2025-11-04T09:00:00"
    },
    ...
  ],
  "count": 3
}
```

### GET `/users/{username}`
Get a specific user by username.

**Example:** `GET /users/john_doe`

**Response:**
```json
{
  "user": {
    "id": 4,
    "username": "john_doe",
    "email": "john@example.com",
    "created_at": "2025-11-04T10:00:00"
  }
}
```

### POST `/users/create`
Create a new user.

**Request Body:**
```json
{
  "username": "jane_smith",
  "email": "jane@example.com"
}
```

**Response:**
```json
{
  "status": "success",
  "user": {
    "id": 5,
    "username": "jane_smith",
    "email": "jane@example.com",
    "created_at": "2025-11-04T11:00:00"
  }
}
```

**Error:** `400` if username or email already exists

### DELETE `/users/{username}`
Delete a user. Also deletes all their subscriptions (CASCADE).

**Example:** `DELETE /users/jane_smith`

**Response:**
```json
{
  "status": "deleted",
  "username": "jane_smith"
}
```

---

## Subscriptions

### POST `/subscriptions/subscribe`
Subscribe a user to an approved topic.

**Request Body:**
```json
{
  "username": "john_doe",
  "topic_name": "tech-news"
}
```

**Response:**
```json
{
  "status": "subscribed",
  "user": "john_doe",
  "topic": "tech-news",
  "subscription": {
    "id": 1,
    "user_id": 4,
    "topic_id": 4,
    "subscribed_at": "2025-11-04T11:00:00",
    "is_active": true
  }
}
```

**Error Responses:**
- `404`: User or topic not found
- `403`: Topic not approved
- `400`: Subscription already exists

### POST `/subscriptions/unsubscribe`
Unsubscribe a user from a topic (sets is_active = false).

**Request Body:**
```json
{
  "username": "john_doe",
  "topic_name": "tech-news"
}
```

**Response:**
```json
{
  "status": "unsubscribed",
  "user": "john_doe",
  "topic": "tech-news"
}
```

### GET `/subscriptions/user/{username}`
Get all topics a user is subscribed to.

**Example:** `GET /subscriptions/user/john_doe`

**Response:**
```json
{
  "username": "john_doe",
  "subscriptions": [
    {
      "id": 1,
      "user_id": 4,
      "topic_id": 4,
      "is_active": true,
      "subscribed_at": "2025-11-04T11:00:00",
      "topics": {
        "id": 4,
        "topic_name": "tech-news",
        "description": "Technology news",
        "status": "approved"
      }
    }
  ],
  "count": 1
}
```

### GET `/subscriptions/topic/{topic_name}`
Get all users subscribed to a topic.

**Example:** `GET /subscriptions/topic/tech-news`

**Response:**
```json
{
  "topic": "tech-news",
  "subscribers": [
    {
      "id": 1,
      "user_id": 4,
      "topic_id": 4,
      "is_active": true,
      "users": {
        "id": 4,
        "username": "john_doe",
        "email": "john@example.com"
      }
    }
  ],
  "count": 1
}
```

---

## Message Logs

### GET `/messages/all`
Get all recent messages from database (across all topics).

**Query Parameters:**
- `limit` (optional, default: 100): Maximum number of messages

**Example:** `GET /messages/all?limit=50`

**Response:**
```json
{
  "messages": [
    {
      "id": 1,
      "topic_id": 4,
      "message_content": {
        "title": "AI Breakthrough",
        "content": "...",
        "timestamp": "2025-11-04T10:30:00Z"
      },
      "published_at": "2025-11-04T10:30:00",
      "published_by": "john_doe",
      "topics": {
        "topic_name": "tech-news"
      }
    },
    ...
  ],
  "count": 10
}
```

### GET `/messages/topic/{topic_name}`
Get recent messages for a specific topic.

**Query Parameters:**
- `limit` (optional, default: 100): Maximum number of messages

**Example:** `GET /messages/topic/tech-news?limit=20`

**Response:**
```json
{
  "topic": "tech-news",
  "messages": [...],
  "count": 5
}
```

---

## Error Handling

All endpoints return standard HTTP status codes:

- **200 OK**: Successful request
- **400 Bad Request**: Invalid request data
- **403 Forbidden**: Operation not allowed (e.g., topic not approved)
- **404 Not Found**: Resource not found
- **500 Internal Server Error**: Server error

**Error Response Format:**
```json
{
  "detail": "Error message description"
}
```

---

## Common Workflows

### 1. Complete Topic Creation Workflow
```bash
# Step 1: Create topic (pending)
POST /topics/create
{
  "topic": "my-topic",
  "description": "My custom topic",
  "created_by": "admin",
  "partitions": 3
}

# Step 2: Approve topic
POST /topics/approve
{
  "topic_name": "my-topic",
  "status": "approved"
}

# Step 3: Verify topic in Kafka
GET /topics
```

### 2. User Subscription Workflow
```bash
# Step 1: Create user
POST /users/create
{
  "username": "newuser",
  "email": "newuser@example.com"
}

# Step 2: Subscribe to topic
POST /subscriptions/subscribe
{
  "username": "newuser",
  "topic_name": "my-topic"
}

# Step 3: Check subscriptions
GET /subscriptions/user/newuser
```

### 3. Message Publishing Workflow
```bash
# Step 1: Publish message
POST /publish
{
  "topic": "my-topic",
  "message": {"data": "value"},
  "published_by": "newuser"
}

# Step 2: Consume from Kafka
GET /consume?topic=my-topic

# Step 3: Check database log
GET /messages/topic/my-topic
```

---

## Testing with cURL

### PowerShell Example:
```powershell
$body = @{
    topic = "test-topic"
    message = @{
        title = "Test"
        content = "Hello World"
    }
    published_by = "admin"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/publish" `
    -Method Post `
    -Body $body `
    -ContentType "application/json"
```

### Bash/cURL Example:
```bash
curl -X POST http://localhost:8000/publish \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "test-topic",
    "message": {
      "title": "Test",
      "content": "Hello World"
    },
    "published_by": "admin"
  }'
```

---

## Rate Limiting & Performance

Currently, there are no rate limits implemented. For production:
- Consider adding rate limiting middleware
- Implement caching for frequently accessed data
- Use connection pooling for database
- Configure Kafka producer batching

---

## Authentication

Current implementation has no authentication. For production:
- Add JWT authentication
- Implement API keys
- Use Supabase Auth for user management
- Add role-based access control (RBAC)

---

For more information, visit the interactive API docs at http://localhost:8000/docs

from fastapi import FastAPI, HTTPException, Query, WebSocket, WebSocketDisconnect, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from kafka import KafkaProducer, KafkaConsumer, KafkaAdminClient
from kafka.admin import NewTopic
from typing import Optional, List
import json
import asyncio
import uvicorn
from datetime import datetime, timedelta
from jose import JWTError, jwt

from config import Config
from database import db

app = FastAPI(title="Dynamic Kafka API Gateway with Auth")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()

BROKER = Config.KAFKA_BROKER
TIMEOUT_MS = Config.KAFKA_TIMEOUT_MS  

producer = KafkaProducer(
    bootstrap_servers=BROKER,
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

admin = KafkaAdminClient(bootstrap_servers=BROKER)

# ========== AUTHENTICATION MODELS & HELPERS ==========

class LoginRequest(BaseModel):
    username: str
    password: str

class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: dict

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create JWT token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(hours=Config.JWT_EXPIRATION_HOURS)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, Config.JWT_SECRET, algorithm=Config.JWT_ALGORITHM)
    return encoded_jwt

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Verify JWT token"""
    try:
        token = credentials.credentials
        payload = jwt.decode(token, Config.JWT_SECRET, algorithms=[Config.JWT_ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")

def get_current_user(token_data: dict = Depends(verify_token)):
    """Get current user from token"""
    username = token_data.get("sub")
    user = db.get_auth_user_by_username(username)
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user

def require_admin(current_user: dict = Depends(get_current_user)):
    """Require admin role"""
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

# ========== KAFKA MODELS ==========


class PublishRequest(BaseModel):
    topic: str
    message: dict
    published_by: Optional[str] = None

class CreateTopicRequest(BaseModel):
    topic: str
    description: Optional[str] = ""
    partitions: Optional[int] = 1
    replication: Optional[int] = 1

class TopicApprovalRequest(BaseModel):
    topic_name: str
    status: str  # approved, rejected, inactive

# ========== AUTHENTICATION ENDPOINTS ==========

@app.post("/auth/register", response_model=TokenResponse)
def register(req: RegisterRequest):
    """Register a new user"""
    try:
        # Check if user already exists
        existing = db.get_auth_user_by_username(req.username)
        if existing:
            raise HTTPException(status_code=400, detail="Username already exists")
        
        # Create user
        user = db.create_auth_user(req.username, req.email, req.password, role="user")
        if not user:
            raise HTTPException(status_code=400, detail="Failed to create user")
        
        # Create token
        access_token = create_access_token(data={"sub": user["username"], "role": user["role"]})
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": user
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/auth/login", response_model=TokenResponse)
def login(req: LoginRequest):
    """Login user"""
    try:
        user = db.authenticate_user(req.username, req.password)
        if not user:
            raise HTTPException(status_code=401, detail="Invalid username or password")
        
        if not user.get("is_active", True):
            raise HTTPException(status_code=401, detail="User account is inactive")
        
        # Create token
        access_token = create_access_token(data={"sub": user["username"], "role": user["role"]})
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": user
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/auth/me")
def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """Get current user information"""
    return {"user": current_user}

@app.get("/auth/verify")
def verify_auth(current_user: dict = Depends(get_current_user)):
    """Verify if token is valid"""
    return {"valid": True, "user": current_user}

# ========== ROOT & HEALTH ==========


@app.get("/")
def root():
    return {
        "status": "Kafka Gateway with Auth active",
        "broker": BROKER,
        "database": "Supabase PostgreSQL",
        "authentication": "JWT"
    }

@app.get("/health")
def health_check():
    """Health check"""
    try:
        users = db.get_all_users()
        return {
            "status": "healthy",
            "kafka_broker": BROKER,
            "database": "connected",
            "users_count": len(users)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")

# ========== TOPIC ENDPOINTS (Protected) ==========


@app.get("/topics")
def list_topics(current_user: dict = Depends(get_current_user)):
    """List all Kafka topics"""
    try:
        topics = list(admin.list_topics())
        return {"topics": topics}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/topics/database")
def list_topics_from_db(status: Optional[str] = None, current_user: dict = Depends(get_current_user)):
    """List topics from database"""
    try:
        topics = db.get_all_topics(status=status)
        return {"topics": topics, "count": len(topics)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/topics/approved")
def list_approved_topics(current_user: dict = Depends(get_current_user)):
    """List approved topics"""
    try:
        topics = db.get_approved_topics()
        return {"topics": topics, "count": len(topics)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/create_topic")
def create_topic(req: CreateTopicRequest, current_user: dict = Depends(get_current_user)):
    """Create a new topic (pending approval)"""
    try:
        # Check if topic exists in database
        existing = db.get_topic_by_name(req.topic)
        if existing:
            return {"status": "exists", "message": "Topic already exists", "topic": existing}
        
        # Create in database (pending)
        topic = db.create_topic(
            topic_name=req.topic,
            description=req.description,
            created_by=current_user["username"],
            partitions=req.partitions,
            replication_factor=req.replication,
            status="pending" if current_user.get("role") != "admin" else "approved"
        )
        
        if not topic:
            raise HTTPException(status_code=400, detail="Failed to create topic")
        
        # If admin, auto-approve and create in Kafka
        if current_user.get("role") == "admin" and topic["status"] == "approved":
            try:
                admin.create_topics([NewTopic(req.topic, req.partitions, req.replication)])
            except Exception as kafka_error:
                print(f"Kafka creation error: {kafka_error}")
        
        return {"status": "success", "topic": topic}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/topics/approve")
def approve_topic(req: TopicApprovalRequest, admin_user: dict = Depends(require_admin)):
    """Approve/reject topic (Admin only)"""
    try:
        topic = db.get_topic_by_name(req.topic_name)
        if not topic:
            raise HTTPException(status_code=404, detail="Topic not found")
        
        success = db.update_topic_status(req.topic_name, req.status)
        if not success:
            raise HTTPException(status_code=400, detail="Failed to update topic status")
        
        # Create in Kafka if approved
        if req.status == "approved":
            try:
                kafka_topics = admin.list_topics()
                if req.topic_name not in kafka_topics:
                    admin.create_topics([
                        NewTopic(
                            req.topic_name,
                            num_partitions=topic.get("partitions", 1),
                            replication_factor=topic.get("replication_factor", 1)
                        )
                    ])
            except Exception as kafka_error:
                print(f"Kafka error: {kafka_error}")
        
        return {"status": req.status, "message": f"Topic '{req.topic_name}' {req.status}"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# ========== PUBLISH & CONSUME (Protected) ==========


@app.post("/publish")
def publish(req: PublishRequest, current_user: dict = Depends(get_current_user)):
    """Publish message to topic"""
    try:
        # Check if topic is approved
        topic_db = db.get_topic_by_name(req.topic)
        if not topic_db:
            raise HTTPException(status_code=404, detail="Topic not found in database")
        
        if topic_db["status"] != "approved":
            raise HTTPException(status_code=403, detail=f"Topic not approved (status: {topic_db['status']})")
        
        # Publish to Kafka
        producer.send(req.topic, req.message)
        producer.flush()
        
        # Log to database
        published_by = req.published_by or current_user["username"]
        db.log_message(
            topic_id=topic_db["id"],
            message_content=req.message,
            published_by=published_by
        )
        
        return {"status": "sent", "topic": req.topic, "published_by": published_by}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/consume")
def consume(topic: str = Query(..., description="Topic to consume from"), current_user: dict = Depends(get_current_user)):
    """Consume messages from Kafka"""
    try:
        consumer = KafkaConsumer(
            topic,
            bootstrap_servers=BROKER,
            auto_offset_reset="earliest",
            value_deserializer=lambda v: json.loads(v.decode('utf-8')),
            consumer_timeout_ms=TIMEOUT_MS
        )
        messages = [msg.value for msg in consumer]
        consumer.close()
        return {"topic": topic, "count": len(messages), "messages": messages}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/messages/topic/{topic_name}")
def get_topic_messages(topic_name: str, limit: int = 100, current_user: dict = Depends(get_current_user)):
    """Get messages from database log"""
    try:
        topic = db.get_topic_by_name(topic_name)
        if not topic:
            raise HTTPException(status_code=404, detail="Topic not found")
        
        messages = db.get_topic_messages(topic["id"], limit=limit)
        return {"topic": topic_name, "messages": messages, "count": len(messages)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# ========== LEGACY ENDPOINT ==========


class TopicRequest(BaseModel):
    topic: str
    message: Optional[dict] = None

@app.post("/frontend_request")
def handle_frontend(req: TopicRequest):
    try:
        topics = admin.list_topics()
        if req.topic not in topics:
            admin.create_topics([NewTopic(req.topic, num_partitions=1, replication_factor=1)])
        
        if req.message:
            producer.send(req.topic, req.message)
            producer.flush()
        
        return {"status": "ok", "topic": req.topic, "message_sent": bool(req.message)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.websocket("/ws/consume/{topic}")
async def websocket_consumer(websocket: WebSocket, topic: str):
    """
    WebSocket endpoint to consume messages from a Kafka topic in real-time.
    """
    await websocket.accept()
    
    # Check if topic exists first
    try:
        all_topics = admin.list_topics()
        if topic not in all_topics:
            await websocket.send_json({"error": f"Topic '{topic}' does not exist."})
            await websocket.close()
            return
    except Exception as e:
        await websocket.send_json({"error": f"Failed to list topics: {str(e)}"})
        await websocket.close()
        return

    consumer = None
    try:
        consumer = KafkaConsumer(
            topic,
            bootstrap_servers=BROKER,
            auto_offset_reset="earliest", # Use 'latest' if you only want new messages
            value_deserializer=lambda v: json.loads(v.decode('utf-8'))
        )
        
        await websocket.send_json({"status": "connected", "topic": topic})

        while True:
            # Poll for messages with a timeout
            # This is a blocking call, so we run it in a thread pool
            # to avoid blocking the asyncio event loop.
            message_pack = await asyncio.to_thread(consumer.poll, timeout_ms=1000)
            
            if not message_pack:
                # Send a keep-alive or just continue
                await websocket.send_json({"status": "polling..."})
                continue

            for tp, messages in message_pack.items():
                for msg in messages:
                    # Send the message value to the client
                    await websocket.send_json(msg.value)
            
            # Brief sleep to prevent a tight loop if poll is very fast
            # and to allow WebSocket to handle its own I/O
            await asyncio.sleep(0.1)

    except WebSocketDisconnect:
        print(f"Client disconnected from topic {topic}")
    except Exception as e:
        print(f"Error in WebSocket consumer: {e}")
        await websocket.send_json({"error": str(e)})
    finally:
        if consumer:
            consumer.close()
        await websocket.close()
        print(f"Closed WebSocket connection for topic {topic}")


if __name__ == "__main__":
    uvicorn.run(
        "backend:app",  # Points to the 'app' object in the 'backend' file
        host="localhost",
        port=8000,
        reload=True       # Automatically reloads on code changes
    )
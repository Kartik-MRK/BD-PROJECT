"""
NODE 1 - PRODUCER WEB UI
========================
This node runs a Streamlit interface for publishing messages to Kafka topics.
Only publishing functionality - no topic creation or consumption.

Requirements:
- Python 3.8+
- Streamlit
- kafka-python-ng
- requests (for API calls)

Setup:
1. Install dependencies: pip install streamlit kafka-python-ng requests
2. Configure Node 2 (Backend) IP in this file
3. Run: streamlit run node1_producer.py --server.port 8501
"""

import streamlit as st
import requests
import json
from datetime import datetime
from kafka import KafkaProducer
import time

# ============================================
# CONFIGURATION - UPDATE THESE IPs
# ============================================
BACKEND_API_URL = "http://192.168.191.1:8000"  # Node 2 IP (Backend API)
KAFKA_BROKER = "192.168.191.3:9092"  # Node 3 IP (Kafka Server)

# ============================================
# SESSION STATE
# ============================================
if 'auth_token' not in st.session_state:
    st.session_state.auth_token = None
if 'username' not in st.session_state:
    st.session_state.username = None
if 'producer' not in st.session_state:
    st.session_state.producer = None

# ============================================
# KAFKA PRODUCER
# ============================================
def get_producer():
    """Get or create Kafka producer"""
    if st.session_state.producer is None:
        try:
            st.session_state.producer = KafkaProducer(
                bootstrap_servers=KAFKA_BROKER,
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                request_timeout_ms=10000,
                api_version=(2, 0, 2)
            )
            return st.session_state.producer
        except Exception as e:
            st.error(f"Failed to connect to Kafka: {e}")
            return None
    return st.session_state.producer

# ============================================
# API FUNCTIONS
# ============================================
def login(username, password):
    """Login to get JWT token"""
    try:
        response = requests.post(
            f"{BACKEND_API_URL}/auth/login",
            json={"username": username, "password": password},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            return data['access_token'], data['user']
        else:
            return None, None
    except Exception as e:
        st.error(f"Login failed: {e}")
        return None, None

def get_approved_topics(token):
    """Get list of approved topics"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(
            f"{BACKEND_API_URL}/topics?status=approved",
            headers=headers,
            timeout=10
        )
        if response.status_code == 200:
            return response.json()
        return []
    except Exception as e:
        st.error(f"Failed to fetch topics: {e}")
        return []

def publish_to_kafka(topic, message_data):
    """Publish message directly to Kafka"""
    producer = get_producer()
    if producer is None:
        return False, "Producer not initialized"
    
    try:
        # Add metadata
        message = {
            "data": message_data,
            "published_by": st.session_state.username,
            "timestamp": datetime.now().isoformat()
        }
        
        # Send to Kafka
        future = producer.send(topic, message)
        record_metadata = future.get(timeout=10)
        
        return True, f"Published to {topic} [Partition: {record_metadata.partition}, Offset: {record_metadata.offset}]"
    except Exception as e:
        return False, str(e)

# ============================================
# UI COMPONENTS
# ============================================
def show_login():
    """Login page"""
    st.title("🚀 Producer Node - Login")
    st.markdown("### Publish Messages to Kafka Topics")
    
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login")
        
        if submit:
            if username and password:
                token, user = login(username, password)
                if token:
                    st.session_state.auth_token = token
                    st.session_state.username = user['username']
                    st.success(f"Welcome, {user['username']}!")
                    st.rerun()
                else:
                    st.error("Invalid credentials")
            else:
                st.warning("Please enter both username and password")
    
    st.info("📝 Default credentials: admin/admin123 or user1/123456")

def show_producer_dashboard():
    """Main producer dashboard"""
    st.title("🚀 Producer Dashboard")
    
    # Header
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"**User:** {st.session_state.username}")
    with col2:
        if st.button("Logout", type="secondary"):
            st.session_state.auth_token = None
            st.session_state.username = None
            if st.session_state.producer:
                st.session_state.producer.close()
                st.session_state.producer = None
            st.rerun()
    
    st.markdown("---")
    
    # Get approved topics
    topics = get_approved_topics(st.session_state.auth_token)
    
    if not topics:
        st.warning("⚠️ No approved topics available. Contact admin to create topics.")
        st.info(f"📡 Connected to Kafka: {KAFKA_BROKER}")
        st.info(f"🔗 Backend API: {BACKEND_API_URL}")
        return
    
    # Topic selector
    st.subheader("📨 Publish Message")
    
    topic_names = [t['topic_name'] for t in topics]
    topic_descriptions = {t['topic_name']: t.get('description', 'No description') for t in topics}
    
    selected_topic = st.selectbox(
        "Select Topic",
        topic_names,
        format_func=lambda x: f"{x} - {topic_descriptions[x]}"
    )
    
    # Message input
    message_type = st.radio("Message Type", ["Text", "JSON"])
    
    if message_type == "Text":
        message_text = st.text_area(
            "Message Content",
            height=150,
            placeholder="Enter your message here..."
        )
        
        if st.button("📤 Publish Message", type="primary"):
            if message_text:
                success, result = publish_to_kafka(selected_topic, message_text)
                if success:
                    st.success(f"✅ {result}")
                    st.balloons()
                else:
                    st.error(f"❌ Failed: {result}")
            else:
                st.warning("Please enter a message")
    
    else:  # JSON
        message_json = st.text_area(
            "Message Content (JSON)",
            height=200,
            placeholder='{\n  "key": "value",\n  "data": "your data here"\n}'
        )
        
        if st.button("📤 Publish Message", type="primary"):
            if message_json:
                try:
                    json_data = json.loads(message_json)
                    success, result = publish_to_kafka(selected_topic, json_data)
                    if success:
                        st.success(f"✅ {result}")
                        st.balloons()
                    else:
                        st.error(f"❌ Failed: {result}")
                except json.JSONDecodeError as e:
                    st.error(f"Invalid JSON: {e}")
            else:
                st.warning("Please enter a JSON message")
    
    # Connection status
    st.markdown("---")
    st.markdown("### 📊 Connection Status")
    col1, col2 = st.columns(2)
    with col1:
        st.info(f"📡 Kafka Broker: {KAFKA_BROKER}")
    with col2:
        st.info(f"📍 Available Topics: {len(topics)}")

# ============================================
# MAIN APP
# ============================================
def main():
    st.set_page_config(
        page_title="Producer Node",
        page_icon="🚀",
        layout="wide"
    )
    
    # Show login or dashboard
    if st.session_state.auth_token:
        show_producer_dashboard()
    else:
        show_login()

if __name__ == "__main__":
    main()

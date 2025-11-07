"""
NODE 4 - CONSUMER WEB UI
========================
This node runs a Streamlit interface for consuming messages from Kafka topics.
Users can subscribe to topics and view messages in real-time.

Requirements:
- Python 3.8+
- Streamlit
- kafka-python-ng
- requests

Setup:
1. Install dependencies: pip install streamlit kafka-python-ng requests
2. Configure Node 2 (Backend) and Node 3 (Kafka) IPs
3. Run: streamlit run node4_consumer.py --server.port 8503
"""

import streamlit as st
import requests
from kafka import KafkaConsumer
import json
from datetime import datetime
import threading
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
if 'subscribed_topics' not in st.session_state:
    st.session_state.subscribed_topics = set()
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'consumer_thread' not in st.session_state:
    st.session_state.consumer_thread = None
if 'stop_consuming' not in st.session_state:
    st.session_state.stop_consuming = False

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

def subscribe_to_topic(token, topic_name):
    """Subscribe user to topic in database"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.post(
            f"{BACKEND_API_URL}/topics/subscribe",
            json={"topic_name": topic_name},
            headers=headers,
            timeout=10
        )
        return response.status_code == 200
    except Exception as e:
        st.error(f"Subscription failed: {e}")
        return False

def get_user_subscriptions(token):
    """Get user's subscribed topics"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(
            f"{BACKEND_API_URL}/topics/subscriptions",
            headers=headers,
            timeout=10
        )
        if response.status_code == 200:
            return response.json()
        return []
    except Exception as e:
        st.error(f"Failed to fetch subscriptions: {e}")
        return []

# ============================================
# KAFKA CONSUMER
# ============================================
def consume_messages(topics):
    """Background thread to consume messages"""
    try:
        consumer = KafkaConsumer(
            *topics,
            bootstrap_servers=KAFKA_BROKER,
            value_deserializer=lambda m: json.loads(m.decode('utf-8')),
            auto_offset_reset='latest',
            enable_auto_commit=True,
            group_id=f'consumer_group_{st.session_state.username}',
            consumer_timeout_ms=1000
        )
        
        while not st.session_state.stop_consuming:
            try:
                for message in consumer:
                    if st.session_state.stop_consuming:
                        break
                    
                    msg_data = {
                        'topic': message.topic,
                        'partition': message.partition,
                        'offset': message.offset,
                        'timestamp': datetime.fromtimestamp(message.timestamp / 1000).strftime('%Y-%m-%d %H:%M:%S'),
                        'value': message.value,
                        'received_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }
                    
                    st.session_state.messages.insert(0, msg_data)
                    
                    # Keep only last 100 messages
                    if len(st.session_state.messages) > 100:
                        st.session_state.messages = st.session_state.messages[:100]
            except Exception as e:
                if not st.session_state.stop_consuming:
                    time.sleep(1)
        
        consumer.close()
    except Exception as e:
        st.error(f"Consumer error: {e}")

def start_consuming(topics):
    """Start consuming messages in background"""
    if st.session_state.consumer_thread is None or not st.session_state.consumer_thread.is_alive():
        st.session_state.stop_consuming = False
        st.session_state.consumer_thread = threading.Thread(
            target=consume_messages,
            args=(list(topics),),
            daemon=True
        )
        st.session_state.consumer_thread.start()

def stop_consuming():
    """Stop consuming messages"""
    st.session_state.stop_consuming = True
    if st.session_state.consumer_thread:
        st.session_state.consumer_thread.join(timeout=5)
    st.session_state.consumer_thread = None

# ============================================
# UI COMPONENTS
# ============================================
def show_login():
    """Login page"""
    st.title("📥 Consumer Node - Login")
    st.markdown("### Subscribe and Consume Messages from Kafka Topics")
    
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

def show_consumer_dashboard():
    """Main consumer dashboard"""
    st.title("📥 Consumer Dashboard")
    
    # Header
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"**User:** {st.session_state.username}")
    with col2:
        if st.button("Logout", type="secondary"):
            stop_consuming()
            st.session_state.auth_token = None
            st.session_state.username = None
            st.session_state.subscribed_topics = set()
            st.session_state.messages = []
            st.rerun()
    
    st.markdown("---")
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["📋 Subscribe to Topics", "📨 Live Messages", "📊 Statistics"])
    
    with tab1:
        st.subheader("Available Topics")
        
        approved_topics = get_approved_topics(st.session_state.auth_token)
        user_subscriptions = get_user_subscriptions(st.session_state.auth_token)
        subscribed_topic_names = {sub['topic_name'] for sub in user_subscriptions if sub.get('is_active', True)}
        
        if not approved_topics:
            st.warning("No approved topics available")
        else:
            for topic in approved_topics:
                topic_name = topic['topic_name']
                is_subscribed = topic_name in subscribed_topic_names
                
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.markdown(f"**{topic_name}**")
                    st.caption(topic.get('description', 'No description'))
                
                with col2:
                    if is_subscribed:
                        st.success("✓ Subscribed")
                    else:
                        if st.button("Subscribe", key=f"sub_{topic_name}"):
                            if subscribe_to_topic(st.session_state.auth_token, topic_name):
                                st.success(f"Subscribed to {topic_name}")
                                st.rerun()
                            else:
                                st.error("Subscription failed")
                
                st.markdown("---")
        
        # Active subscriptions
        if subscribed_topic_names:
            st.subheader("🔔 Active Subscriptions")
            st.write(", ".join(subscribed_topic_names))
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("▶️ Start Consuming", type="primary"):
                    start_consuming(subscribed_topic_names)
                    st.success("Started consuming messages!")
                    st.rerun()
            
            with col2:
                if st.button("⏹️ Stop Consuming"):
                    stop_consuming()
                    st.info("Stopped consuming")
                    st.rerun()
    
    with tab2:
        st.subheader("📨 Live Messages")
        
        # Auto-refresh toggle
        auto_refresh = st.checkbox("Auto-refresh (every 2 seconds)", value=False)
        
        if auto_refresh:
            st.rerun()
        
        # Message count
        st.info(f"📊 Total messages received: {len(st.session_state.messages)}")
        
        # Filter by topic
        if st.session_state.messages:
            unique_topics = list(set(msg['topic'] for msg in st.session_state.messages))
            filter_topic = st.selectbox("Filter by topic", ["All"] + unique_topics)
            
            filtered_messages = st.session_state.messages if filter_topic == "All" else [
                msg for msg in st.session_state.messages if msg['topic'] == filter_topic
            ]
            
            # Display messages
            for msg in filtered_messages[:50]:  # Show latest 50
                with st.expander(f"📍 {msg['topic']} - {msg['received_at']}", expanded=False):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Partition:** {msg['partition']}")
                        st.write(f"**Offset:** {msg['offset']}")
                    with col2:
                        st.write(f"**Timestamp:** {msg['timestamp']}")
                        st.write(f"**Received:** {msg['received_at']}")
                    
                    st.markdown("**Message:**")
                    st.json(msg['value'])
        else:
            st.info("No messages yet. Subscribe to topics and start consuming.")
    
    with tab3:
        st.subheader("📊 Statistics")
        
        if st.session_state.messages:
            # Messages per topic
            topic_counts = {}
            for msg in st.session_state.messages:
                topic_counts[msg['topic']] = topic_counts.get(msg['topic'], 0) + 1
            
            st.markdown("### Messages by Topic")
            for topic, count in topic_counts.items():
                st.metric(topic, count)
            
            # Consumer status
            st.markdown("### Consumer Status")
            is_consuming = st.session_state.consumer_thread and st.session_state.consumer_thread.is_alive()
            st.write(f"**Status:** {'🟢 Active' if is_consuming else '🔴 Stopped'}")
            st.write(f"**Total Messages:** {len(st.session_state.messages)}")
        else:
            st.info("No statistics available yet")
        
        # Connection info
        st.markdown("---")
        st.markdown("### 📡 Connection Info")
        st.info(f"Kafka Broker: {KAFKA_BROKER}")
        st.info(f"Backend API: {BACKEND_API_URL}")

# ============================================
# MAIN APP
# ============================================
def main():
    st.set_page_config(
        page_title="Consumer Node",
        page_icon="📥",
        layout="wide"
    )
    
    # Auto-refresh for live messages
    if st.session_state.auth_token:
        time.sleep(0.1)  # Small delay to prevent too frequent refreshes
    
    # Show login or dashboard
    if st.session_state.auth_token:
        show_consumer_dashboard()
    else:
        show_login()

if __name__ == "__main__":
    main()

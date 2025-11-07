"""
NODE 2 - ADMIN & USER PORTAL
=============================
This node runs the main portal where:
- Users can request topic creation and publish messages
- Admins can approve/reject topic requests
- Backend API and Database are hosted here

Requirements:
- Python 3.8+
- Streamlit
- requests

Setup:
1. Install dependencies: pip install streamlit requests
2. Ensure backend.py is running on this node
3. Run: streamlit run node2_admin_user_portal.py --server.port 8502
"""

import streamlit as st
import requests
import json
from datetime import datetime

# ============================================
# CONFIGURATION - UPDATE THIS
# ============================================
BACKEND_API_URL = "http://localhost:8000"  # Backend on same node
KAFKA_BROKER = "192.168.191.3:9092"  # Node 3 IP (Kafka Server)

# ============================================
# SESSION STATE
# ============================================
if 'auth_token' not in st.session_state:
    st.session_state.auth_token = None
if 'user' not in st.session_state:
    st.session_state.user = None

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

def register(username, email, password):
    """Register new user"""
    try:
        response = requests.post(
            f"{BACKEND_API_URL}/auth/register",
            json={"username": username, "email": email, "password": password},
            timeout=10
        )
        if response.status_code == 200:
            return True, "Registration successful"
        else:
            return False, response.json().get('detail', 'Registration failed')
    except Exception as e:
        return False, str(e)

def get_topics(token, status=None):
    """Get topics"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        url = f"{BACKEND_API_URL}/topics"
        if status:
            url += f"?status={status}"
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            return response.json()
        return []
    except Exception as e:
        st.error(f"Failed to fetch topics: {e}")
        return []

def request_topic(token, topic_name, description, partitions=1):
    """Request a new topic (users)"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.post(
            f"{BACKEND_API_URL}/topics/request",
            json={
                "topic": topic_name,
                "description": description,
                "partitions": partitions,
                "replication": 1
            },
            headers=headers,
            timeout=10
        )
        if response.status_code == 200:
            return True, "Topic request submitted successfully"
        else:
            return False, response.json().get('detail', 'Request failed')
    except Exception as e:
        return False, str(e)

def approve_topic(token, topic_name, status):
    """Approve or reject topic (admin only)"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.post(
            f"{BACKEND_API_URL}/topics/approve",
            json={"topic_name": topic_name, "status": status},
            headers=headers,
            timeout=10
        )
        if response.status_code == 200:
            return True, f"Topic {status}"
        else:
            return False, response.json().get('detail', 'Action failed')
    except Exception as e:
        return False, str(e)

def publish_message(token, topic, message):
    """Publish message to topic"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.post(
            f"{BACKEND_API_URL}/publish",
            json={
                "topic": topic,
                "message": message,
                "published_by": st.session_state.user['username']
            },
            headers=headers,
            timeout=10
        )
        if response.status_code == 200:
            return True, "Message published"
        else:
            return False, response.json().get('detail', 'Publish failed')
    except Exception as e:
        return False, str(e)

# ============================================
# UI COMPONENTS
# ============================================
def show_login():
    """Login/Register page"""
    st.title("🎛️ Admin & User Portal")
    st.markdown("### Manage Topics and Publish Messages")
    
    tab1, tab2 = st.tabs(["Login", "Register"])
    
    with tab1:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Login")
            
            if submit:
                if username and password:
                    token, user = login(username, password)
                    if token:
                        st.session_state.auth_token = token
                        st.session_state.user = user
                        st.success(f"Welcome, {user['username']}!")
                        st.rerun()
                    else:
                        st.error("Invalid credentials")
                else:
                    st.warning("Please enter both username and password")
    
    with tab2:
        with st.form("register_form"):
            new_username = st.text_input("Username", key="reg_username")
            new_email = st.text_input("Email", key="reg_email")
            new_password = st.text_input("Password", type="password", key="reg_password")
            confirm_password = st.text_input("Confirm Password", type="password", key="reg_confirm")
            submit_reg = st.form_submit_button("Register")
            
            if submit_reg:
                if new_username and new_email and new_password:
                    if new_password == confirm_password:
                        success, message = register(new_username, new_email, new_password)
                        if success:
                            st.success(message)
                            st.info("Please login with your credentials")
                        else:
                            st.error(message)
                    else:
                        st.error("Passwords don't match")
                else:
                    st.warning("Please fill all fields")
    
    st.info("📝 Default admin: admin/admin123 | Users: user1/123456")

def show_user_dashboard():
    """User dashboard - request topics and publish"""
    st.title("👤 User Dashboard")
    
    # Header
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"**User:** {st.session_state.user['username']} | **Role:** {st.session_state.user['role']}")
    with col2:
        if st.button("Logout", type="secondary"):
            st.session_state.auth_token = None
            st.session_state.user = None
            st.rerun()
    
    st.markdown("---")
    
    tab1, tab2, tab3 = st.tabs(["📝 Request Topic", "📤 Publish Message", "📋 My Topics"])
    
    with tab1:
        st.subheader("Request New Topic")
        with st.form("request_topic_form"):
            topic_name = st.text_input("Topic Name", placeholder="e.g., sensor-data")
            description = st.text_area("Description", placeholder="What is this topic for?")
            partitions = st.slider("Number of Partitions", 1, 10, 1)
            
            submit = st.form_submit_button("Submit Request")
            if submit:
                if topic_name and description:
                    success, message = request_topic(
                        st.session_state.auth_token,
                        topic_name,
                        description,
                        partitions
                    )
                    if success:
                        st.success(message)
                    else:
                        st.error(message)
                else:
                    st.warning("Please fill all fields")
    
    with tab2:
        st.subheader("Publish Message")
        approved_topics = get_topics(st.session_state.auth_token, status="approved")
        
        if not approved_topics:
            st.warning("No approved topics available")
        else:
            topic_names = [t['topic_name'] for t in approved_topics]
            selected_topic = st.selectbox("Select Topic", topic_names)
            
            message_type = st.radio("Message Type", ["Text", "JSON"])
            
            if message_type == "Text":
                message_text = st.text_area("Message", height=150)
                if st.button("Publish", type="primary"):
                    if message_text:
                        success, msg = publish_message(
                            st.session_state.auth_token,
                            selected_topic,
                            {"content": message_text}
                        )
                        if success:
                            st.success(msg)
                        else:
                            st.error(msg)
            else:
                message_json = st.text_area("Message (JSON)", height=150)
                if st.button("Publish", type="primary"):
                    if message_json:
                        try:
                            json_data = json.loads(message_json)
                            success, msg = publish_message(
                                st.session_state.auth_token,
                                selected_topic,
                                json_data
                            )
                            if success:
                                st.success(msg)
                            else:
                                st.error(msg)
                        except json.JSONDecodeError as e:
                            st.error(f"Invalid JSON: {e}")
    
    with tab3:
        st.subheader("All Topics")
        all_topics = get_topics(st.session_state.auth_token)
        
        for topic in all_topics:
            with st.expander(f"📍 {topic['topic_name']} - {topic['status'].upper()}"):
                st.write(f"**Description:** {topic.get('description', 'N/A')}")
                st.write(f"**Created by:** {topic.get('created_by', 'N/A')}")
                st.write(f"**Status:** {topic['status']}")
                st.write(f"**Partitions:** {topic.get('partitions', 1)}")

def show_admin_dashboard():
    """Admin dashboard - approve/reject topics"""
    st.title("👑 Admin Dashboard")
    
    # Header
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"**Admin:** {st.session_state.user['username']}")
    with col2:
        if st.button("Logout", type="secondary"):
            st.session_state.auth_token = None
            st.session_state.user = None
            st.rerun()
    
    st.markdown("---")
    
    tab1, tab2 = st.tabs(["🔔 Pending Requests", "✅ All Topics"])
    
    with tab1:
        st.subheader("Pending Topic Requests")
        pending_topics = get_topics(st.session_state.auth_token, status="pending")
        
        if not pending_topics:
            st.info("No pending requests")
        else:
            for topic in pending_topics:
                with st.container():
                    st.markdown(f"### 📍 {topic['topic_name']}")
                    col1, col2, col3 = st.columns([2, 1, 1])
                    
                    with col1:
                        st.write(f"**Description:** {topic.get('description', 'N/A')}")
                        st.write(f"**Requested by:** {topic.get('created_by', 'N/A')}")
                        st.write(f"**Partitions:** {topic.get('partitions', 1)}")
                    
                    with col2:
                        if st.button("✅ Approve", key=f"approve_{topic['topic_name']}"):
                            success, msg = approve_topic(
                                st.session_state.auth_token,
                                topic['topic_name'],
                                "approved"
                            )
                            if success:
                                st.success(msg)
                                st.rerun()
                            else:
                                st.error(msg)
                    
                    with col3:
                        if st.button("❌ Reject", key=f"reject_{topic['topic_name']}"):
                            success, msg = approve_topic(
                                st.session_state.auth_token,
                                topic['topic_name'],
                                "rejected"
                            )
                            if success:
                                st.warning(msg)
                                st.rerun()
                            else:
                                st.error(msg)
                    
                    st.markdown("---")
    
    with tab2:
        st.subheader("All Topics")
        all_topics = get_topics(st.session_state.auth_token)
        
        # Group by status
        status_filter = st.selectbox("Filter by Status", ["all", "approved", "pending", "rejected"])
        
        filtered_topics = all_topics if status_filter == "all" else [t for t in all_topics if t['status'] == status_filter]
        
        for topic in filtered_topics:
            status_emoji = {"approved": "✅", "pending": "⏳", "rejected": "❌", "inactive": "🔴"}
            emoji = status_emoji.get(topic['status'], "📍")
            
            with st.expander(f"{emoji} {topic['topic_name']} - {topic['status'].upper()}"):
                st.write(f"**Description:** {topic.get('description', 'N/A')}")
                st.write(f"**Created by:** {topic.get('created_by', 'N/A')}")
                st.write(f"**Partitions:** {topic.get('partitions', 1)}")
                st.write(f"**Created at:** {topic.get('created_at', 'N/A')}")
                
                if topic['status'] == "approved":
                    if st.button("Deactivate", key=f"deact_{topic['topic_name']}"):
                        success, msg = approve_topic(
                            st.session_state.auth_token,
                            topic['topic_name'],
                            "inactive"
                        )
                        if success:
                            st.success(msg)
                            st.rerun()

# ============================================
# MAIN APP
# ============================================
def main():
    st.set_page_config(
        page_title="Admin & User Portal",
        page_icon="🎛️",
        layout="wide"
    )
    
    if not st.session_state.auth_token:
        show_login()
    else:
        if st.session_state.user['role'] == 'admin':
            show_admin_dashboard()
        else:
            show_user_dashboard()

if __name__ == "__main__":
    main()

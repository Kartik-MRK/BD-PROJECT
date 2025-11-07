# frontend.py
import streamlit as st
import requests
import json

# URL for the FastAPI backend
BACKEND_URL = "http://localhost:8000"

st.set_page_config(page_title="Dynamic Kafka Streaming", layout="wide")

# ========== SESSION STATE INITIALIZATION ==========
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'token' not in st.session_state:
    st.session_state.token = None
if 'user' not in st.session_state:
    st.session_state.user = None
if 'topics' not in st.session_state:
    st.session_state.topics = []

# ========== AUTHENTICATION FUNCTIONS ==========

def login(username: str, password: str):
    """Login user"""
    try:
        response = requests.post(
            f"{BACKEND_URL}/auth/login",
            json={"username": username, "password": password}
        )
        response.raise_for_status()
        data = response.json()
        st.session_state.authenticated = True
        st.session_state.token = data["access_token"]
        st.session_state.user = data["user"]
        return True, "Login successful!"
    except requests.exceptions.RequestException as e:
        error_msg = "Invalid credentials"
        try:
            error_msg = e.response.json().get("detail", error_msg)
        except:
            pass
        return False, error_msg

def register(username: str, email: str, password: str):
    """Register new user"""
    try:
        response = requests.post(
            f"{BACKEND_URL}/auth/register",
            json={"username": username, "email": email, "password": password}
        )
        response.raise_for_status()
        data = response.json()
        st.session_state.authenticated = True
        st.session_state.token = data["access_token"]
        st.session_state.user = data["user"]
        return True, "Registration successful!"
    except requests.exceptions.RequestException as e:
        error_msg = "Registration failed"
        try:
            error_msg = e.response.json().get("detail", error_msg)
        except:
            pass
        return False, error_msg

def logout():
    """Logout user"""
    st.session_state.authenticated = False
    st.session_state.token = None
    st.session_state.user = None
    st.session_state.topics = []

def get_headers():
    """Get headers with auth token"""
    if st.session_state.token:
        return {"Authorization": f"Bearer {st.session_state.token}"}
    return {}

# ========== API HELPER FUNCTIONS ==========


def get_topics():
    try:
        response = requests.get(f"{BACKEND_URL}/topics", headers=get_headers())
        response.raise_for_status()
        return response.json().get("topics", [])
    except requests.exceptions.RequestException as e:
        st.error(f"Error fetching topics: {e}")
        if e.response and e.response.status_code == 401:
            st.session_state.authenticated = False
        return []

def create_topic(topic_name, description="", partitions=1, replication=1):
    try:
        payload = {
            "topic": topic_name,
            "description": description,
            "partitions": partitions,
            "replication": replication
        }
        response = requests.post(f"{BACKEND_URL}/create_topic", json=payload, headers=get_headers())
        response.raise_for_status()
        st.success(f"Successfully created topic: {topic_name}")
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error creating topic: {e}")
        return None

def approve_topic(topic_name, status="approved"):
    try:
        payload = {"topic_name": topic_name, "status": status}
        response = requests.post(f"{BACKEND_URL}/topics/approve", json=payload, headers=get_headers())
        response.raise_for_status()
        st.success(f"Topic {topic_name} {status}")
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error approving topic: {e}")
        return None

def get_database_topics(status=None):
    try:
        url = f"{BACKEND_URL}/topics/database"
        if status:
            url += f"?status={status}"
        response = requests.get(url, headers=get_headers())
        response.raise_for_status()
        return response.json().get("topics", [])
    except requests.exceptions.RequestException as e:
        st.error(f"Error fetching database topics: {e}")
        return []

def publish_message(topic_name, message_dict):
    try:
        payload = {"topic": topic_name, "message": message_dict}
        response = requests.post(f"{BACKEND_URL}/publish", json=payload, headers=get_headers())
        response.raise_for_status()
        st.success(f"Message sent to topic: {topic_name}")
        return response.json()
    except requests.exceptions.RequestException as e:
        error_msg = f"Error publishing message: {e}"
        try:
            error_msg = e.response.json().get("detail", error_msg)
        except:
            pass
        st.error(error_msg)
        return None

def consume_messages(topic_name):
    try:
        response = requests.get(f"{BACKEND_URL}/consume", params={"topic": topic_name}, headers=get_headers())
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error consuming messages: {e}")
        return None

# ========== LOGIN PAGE ==========

if not st.session_state.authenticated:
    st.title("🔐 Dynamic Kafka Streaming - Login")
    st.caption(f"Backend: `{BACKEND_URL}`")
    
    tab1, tab2 = st.tabs(["Login", "Register"])
    
    with tab1:
        st.subheader("Login to your account")
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Login")
            
            if submit:
                if username and password:
                    success, message = login(username, password)
                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)
                else:
                    st.warning("Please enter both username and password")
        
        st.info("**Default credentials:**\n- Username: `admin` Password: `admin123`\n- Username: `user1` Password: `user123`")
    
    with tab2:
        st.subheader("Create a new account")
        with st.form("register_form"):
            new_username = st.text_input("Username")
            new_email = st.text_input("Email")
            new_password = st.text_input("Password", type="password")
            confirm_password = st.text_input("Confirm Password", type="password")
            register_submit = st.form_submit_button("Register")
            
            if register_submit:
                if not all([new_username, new_email, new_password, confirm_password]):
                    st.warning("Please fill in all fields")
                elif new_password != confirm_password:
                    st.error("Passwords do not match")
                elif len(new_password) < 6:
                    st.error("Password must be at least 6 characters")
                else:
                    success, message = register(new_username, new_email, new_password)
                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)
    
    st.stop()

# ========== MAIN APPLICATION (Authenticated) ==========

st.title("Dynamic Kafka Streaming 🌊")
st.caption(f"Logged in as: **{st.session_state.user.get('username')}** ({st.session_state.user.get('role')})")

# Logout button in sidebar
with st.sidebar:
    if st.button("🚪 Logout"):
        logout()
        st.rerun()
    
    st.divider()
    st.header("User Info")
    st.write(f"**Username:** {st.session_state.user.get('username')}")
    st.write(f"**Email:** {st.session_state.user.get('email')}")
    st.write(f"**Role:** {st.session_state.user.get('role')}")
    
    st.divider()
    st.header("Actions")
    
    # Refresh topics
    if st.button("🔄 Refresh Topic List"):
        st.session_state.topics = get_topics()
        st.success("Topics refreshed!")
    
    st.subheader("Create New Topic")
    with st.form("create_topic_form"):
        new_topic_name = st.text_input("Topic Name")
        new_topic_desc = st.text_input("Description (optional)")
        new_topic_partitions = st.number_input("Partitions", min_value=1, value=1)
        submitted = st.form_submit_button("Create Topic")
        if submitted and new_topic_name:
            create_topic(new_topic_name, new_topic_desc, new_topic_partitions)
            st.session_state.topics = get_topics()

# Initialize topic list
if not st.session_state.topics:
    st.session_state.topics = get_topics()

# Admin section for topic approval
if st.session_state.user.get('role') == 'admin':
    with st.expander("🔑 Admin: Topic Approval", expanded=False):
        st.subheader("Pending Topics")
        pending_topics = get_database_topics(status="pending")
        
        if not pending_topics:
            st.info("No pending topics")
        else:
            for topic in pending_topics:
                col1, col2, col3, col4 = st.columns([3, 2, 1, 1])
                with col1:
                    st.write(f"**{topic['topic_name']}**")
                with col2:
                    st.write(f"By: {topic['created_by']}")
                with col3:
                    if st.button("✅ Approve", key=f"approve_{topic['id']}"):
                        approve_topic(topic['topic_name'], "approved")
                        st.rerun()
                with col4:
                    if st.button("❌ Reject", key=f"reject_{topic['id']}"):
                        approve_topic(topic['topic_name'], "rejected")
                        st.rerun()

# Main page for publishing and consuming
col1, col2 = st.columns(2)

with col1:
    st.header("📤 Publish Message")
    if not st.session_state.topics:
        st.warning("No topics found. Create a topic or refresh the list.")
    else:
        with st.form("publish_form"):
            topic_to_publish = st.selectbox("Select Topic", options=st.session_state.topics)
            message_body = st.text_area("Message (as JSON)", '{"user_id": 123, "data": "hello world"}', height=150)
            
            publish_submitted = st.form_submit_button("📤 Publish")
            
            if publish_submitted:
                try:
                    message_dict = json.loads(message_body)
                    publish_message(topic_to_publish, message_dict)
                except json.JSONDecodeError:
                    st.error("Invalid JSON. Please check your message format.")

with col2:
    st.header("📥 Consume Messages")
    if not st.session_state.topics:
        st.warning("No topics found.")
    else:
        with st.form("consume_form"):
            topic_to_consume = st.selectbox("Select Topic to Consume", options=st.session_state.topics)
            consume_submitted = st.form_submit_button("📥 Consume All Messages")
            
            if consume_submitted:
                data = consume_messages(topic_to_consume)
                if data:
                    st.metric(f"Messages Found in '{data['topic']}'", data['count'])
                    if data['messages']:
                        st.json(data['messages'])
                    else:
                        st.info("No messages found in this topic")

# Display all topics
st.divider()
st.header("📋 All Topics")

tab1, tab2, tab3 = st.tabs(["Kafka Topics", "Approved Topics", "All Database Topics"])

with tab1:
    if st.session_state.topics:
        st.write(f"**Total Kafka Topics:** {len(st.session_state.topics)}")
        for topic in st.session_state.topics:
            st.write(f"- {topic}")
    else:
        st.info("No topics found in Kafka")

with tab2:
    approved = get_database_topics(status="approved")
    if approved:
        st.write(f"**Total Approved Topics:** {len(approved)}")
        for topic in approved:
            st.write(f"- **{topic['topic_name']}** (Partitions: {topic['partitions']}, By: {topic['created_by']})")
    else:
        st.info("No approved topics")

with tab3:
    all_db_topics = get_database_topics()
    if all_db_topics:
        st.write(f"**Total Database Topics:** {len(all_db_topics)}")
        for topic in all_db_topics:
            status_emoji = {"approved": "✅", "pending": "⏳", "rejected": "❌", "inactive": "🚫"}.get(topic['status'], "❓")
            st.write(f"{status_emoji} **{topic['topic_name']}** - Status: {topic['status']} (By: {topic['created_by']})")
    else:
        st.info("No topics in database")

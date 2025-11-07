from supabase import create_client, Client
from config import Config
from typing import List, Dict, Optional, Any
from datetime import datetime
import hashlib
import secrets

class Database:
    """Database operations using Supabase PostgreSQL"""
    
    def __init__(self):
        self.supabase: Client = create_client(
            Config.SUPABASE_URL,
            Config.SUPABASE_SERVICE_KEY
        )
    
    # ========== AUTHENTICATION ==========
    
    def hash_password(self, password: str) -> str:
        """Hash a password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def create_auth_user(self, username: str, email: str, password: str, role: str = "user") -> Optional[Dict]:
        """Create a new user in auth_users table"""
        try:
            password_hash = self.hash_password(password)
            data = {
                "username": username,
                "email": email,
                "password_hash": password_hash,
                "role": role
            }
            response = self.supabase.table("auth_users").insert(data).execute()
            if response.data:
                # Also create in users table for compatibility
                self.create_user(username, email)
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error creating auth user: {e}")
            return None
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """Authenticate a user"""
        try:
            password_hash = self.hash_password(password)
            response = self.supabase.table("auth_users").select("*").eq("username", username).eq("password_hash", password_hash).execute()
            
            if response.data:
                user = response.data[0]
                # Update last login
                self.supabase.table("auth_users").update({"last_login": datetime.utcnow().isoformat()}).eq("id", user["id"]).execute()
                # Remove password_hash from response
                user.pop("password_hash", None)
                return user
            return None
        except Exception as e:
            print(f"Error authenticating user: {e}")
            return None
    
    def get_auth_user_by_username(self, username: str) -> Optional[Dict]:
        """Get auth user by username"""
        try:
            response = self.supabase.table("auth_users").select("*").eq("username", username).execute()
            if response.data:
                user = response.data[0]
                user.pop("password_hash", None)
                return user
            return None
        except Exception as e:
            print(f"Error getting auth user: {e}")
            return None
    
    def update_user_role(self, username: str, role: str) -> bool:
        """Update user role (admin/user)"""
        try:
            response = self.supabase.table("auth_users").update({"role": role}).eq("username", username).execute()
            return len(response.data) > 0
        except Exception as e:
            print(f"Error updating user role: {e}")
            return False
    
    # ========== TOPIC OPERATIONS ==========
    
    def get_all_topics(self, status: Optional[str] = None) -> List[Dict]:
        """Get all topics, optionally filtered by status"""
        try:
            query = self.supabase.table("topics").select("*")
            if status:
                query = query.eq("status", status)
            response = query.execute()
            return response.data
        except Exception as e:
            print(f"Error getting topics: {e}")
            return []
    
    def get_topic_by_name(self, topic_name: str) -> Optional[Dict]:
        """Get a specific topic by name"""
        try:
            response = self.supabase.table("topics").select("*").eq("topic_name", topic_name).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error getting topic: {e}")
            return None
    
    def get_topic_by_id(self, topic_id: int) -> Optional[Dict]:
        """Get a specific topic by ID"""
        try:
            response = self.supabase.table("topics").select("*").eq("id", topic_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error getting topic: {e}")
            return None
    
    def create_topic(self, topic_name: str, description: str = "", created_by: str = "system", 
                    partitions: int = 1, replication_factor: int = 1, status: str = "pending") -> Optional[Dict]:
        """Create a new topic in database"""
        try:
            data = {
                "topic_name": topic_name,
                "description": description,
                "created_by": created_by,
                "status": status,
                "partitions": partitions,
                "replication_factor": replication_factor
            }
            response = self.supabase.table("topics").insert(data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error creating topic: {e}")
            return None
    
    def update_topic_status(self, topic_name: str, status: str) -> bool:
        """Update topic status (pending, approved, rejected, inactive)"""
        try:
            response = self.supabase.table("topics").update({"status": status}).eq("topic_name", topic_name).execute()
            return len(response.data) > 0
        except Exception as e:
            print(f"Error updating topic status: {e}")
            return False
    
    def delete_topic(self, topic_name: str) -> bool:
        """Delete a topic from database"""
        try:
            response = self.supabase.table("topics").delete().eq("topic_name", topic_name).execute()
            return len(response.data) > 0
        except Exception as e:
            print(f"Error deleting topic: {e}")
            return False
    
    def get_approved_topics(self) -> List[Dict]:
        """Get all approved topics"""
        return self.get_all_topics(status="approved")
    
    def get_pending_topics(self) -> List[Dict]:
        """Get all pending topics"""
        return self.get_all_topics(status="pending")
    
    # ========== USER OPERATIONS ==========
    
    def get_all_users(self) -> List[Dict]:
        """Get all users"""
        try:
            response = self.supabase.table("users").select("*").execute()
            return response.data
        except Exception as e:
            print(f"Error getting users: {e}")
            return []
    
    def get_user_by_username(self, username: str) -> Optional[Dict]:
        """Get a user by username"""
        try:
            response = self.supabase.table("users").select("*").eq("username", username).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error getting user: {e}")
            return None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """Get a user by ID"""
        try:
            response = self.supabase.table("users").select("*").eq("id", user_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error getting user: {e}")
            return None
    
    def create_user(self, username: str, email: str) -> Optional[Dict]:
        """Create a new user"""
        try:
            data = {"username": username, "email": email}
            response = self.supabase.table("users").insert(data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error creating user: {e}")
            return None
    
    def delete_user(self, username: str) -> bool:
        """Delete a user"""
        try:
            response = self.supabase.table("users").delete().eq("username", username).execute()
            return len(response.data) > 0
        except Exception as e:
            print(f"Error deleting user: {e}")
            return False
    
    # ========== SUBSCRIPTION OPERATIONS ==========
    
    def subscribe_user_to_topic(self, user_id: int, topic_id: int) -> Optional[Dict]:
        """Subscribe a user to a topic"""
        try:
            data = {"user_id": user_id, "topic_id": topic_id, "is_active": True}
            response = self.supabase.table("user_subscriptions").insert(data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error subscribing user: {e}")
            return None
    
    def unsubscribe_user_from_topic(self, user_id: int, topic_id: int) -> bool:
        """Unsubscribe a user from a topic"""
        try:
            response = self.supabase.table("user_subscriptions").update({"is_active": False}).eq("user_id", user_id).eq("topic_id", topic_id).execute()
            return len(response.data) > 0
        except Exception as e:
            print(f"Error unsubscribing user: {e}")
            return False
    
    def get_user_subscriptions(self, user_id: int, active_only: bool = True) -> List[Dict]:
        """Get all topics a user is subscribed to"""
        try:
            query = self.supabase.table("user_subscriptions").select("*, topics(*)").eq("user_id", user_id)
            if active_only:
                query = query.eq("is_active", True)
            response = query.execute()
            return response.data
        except Exception as e:
            print(f"Error getting user subscriptions: {e}")
            return []
    
    def get_topic_subscribers(self, topic_id: int, active_only: bool = True) -> List[Dict]:
        """Get all users subscribed to a topic"""
        try:
            query = self.supabase.table("user_subscriptions").select("*, users(*)").eq("topic_id", topic_id)
            if active_only:
                query = query.eq("is_active", True)
            response = query.execute()
            return response.data
        except Exception as e:
            print(f"Error getting topic subscribers: {e}")
            return []
    
    # ========== MESSAGE LOG OPERATIONS ==========
    
    def log_message(self, topic_id: int, message_content: Dict, published_by: str = "system") -> Optional[Dict]:
        """Log a message to the database"""
        try:
            data = {
                "topic_id": topic_id,
                "message_content": message_content,
                "published_by": published_by
            }
            response = self.supabase.table("message_log").insert(data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error logging message: {e}")
            return None
    
    def get_topic_messages(self, topic_id: int, limit: int = 100) -> List[Dict]:
        """Get recent messages for a topic"""
        try:
            response = self.supabase.table("message_log").select("*").eq("topic_id", topic_id).order("published_at", desc=True).limit(limit).execute()
            return response.data
        except Exception as e:
            print(f"Error getting messages: {e}")
            return []
    
    def get_all_messages(self, limit: int = 100) -> List[Dict]:
        """Get all recent messages"""
        try:
            response = self.supabase.table("message_log").select("*, topics(topic_name)").order("published_at", desc=True).limit(limit).execute()
            return response.data
        except Exception as e:
            print(f"Error getting all messages: {e}")
            return []

# Create a global database instance
db = Database()

-- ============================================
-- Authentication Schema for Dynamic Kafka Streaming
-- This file adds authentication tables separate from the main schema
-- Run this AFTER database_schema.sql
-- ============================================

-- Create auth_users table for authentication
CREATE TABLE IF NOT EXISTS auth_users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(255) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(50) DEFAULT 'user', -- 'admin' or 'user'
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP,
    CONSTRAINT check_role CHECK (role IN ('admin', 'user'))
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_auth_users_username ON auth_users(username);
CREATE INDEX IF NOT EXISTS idx_auth_users_email ON auth_users(email);
CREATE INDEX IF NOT EXISTS idx_auth_users_role ON auth_users(role);

-- Enable Row Level Security (RLS)
ALTER TABLE auth_users ENABLE ROW LEVEL SECURITY;

-- Drop existing policy if it exists
DROP POLICY IF EXISTS "Enable all for service role on auth_users" ON auth_users;

-- Create policy for service role (backend access)
CREATE POLICY "Enable all for service role on auth_users" 
    ON auth_users FOR ALL 
    USING (true) 
    WITH CHECK (true);

-- Create a view for user info without password (for frontend)
CREATE OR REPLACE VIEW user_info AS
SELECT 
    id,
    username,
    email,
    role,
    is_active,
    created_at,
    last_login
FROM auth_users;

-- Insert default admin user (password: admin123)
-- Password hash is SHA-256 of 'admin123'
INSERT INTO auth_users (username, email, password_hash, role) VALUES 
    ('admin', 'admin@kafka-streaming.com', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 'admin')
ON CONFLICT (username) DO NOTHING;

-- Insert sample regular users (password: user123)
-- Password hash is SHA-256 of 'user123'
INSERT INTO auth_users (username, email, password_hash, role) VALUES 
    ('user1', 'user1@example.com', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'user'),
    ('user2', 'user2@example.com', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'user')
ON CONFLICT (username) DO NOTHING;

-- Function to update last_login timestamp
CREATE OR REPLACE FUNCTION update_last_login()
RETURNS TRIGGER AS $$
BEGIN
    NEW.last_login = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Comments for documentation
COMMENT ON TABLE auth_users IS 'Authentication table for user login credentials';
COMMENT ON COLUMN auth_users.password_hash IS 'SHA-256 hash of user password';
COMMENT ON COLUMN auth_users.role IS 'User role: admin or user';
COMMENT ON COLUMN auth_users.is_active IS 'Whether the user account is active';

-- Grant permissions (if needed for specific roles)
-- GRANT SELECT, INSERT, UPDATE ON auth_users TO authenticated;
-- GRANT SELECT ON user_info TO authenticated;

-- ============================================
-- IMPORTANT NOTES:
-- ============================================
-- 1. Default credentials:
--    - Username: admin, Password: admin123
--    - Username: user1, Password: user123
--    - Username: user2, Password: user123
--
-- 2. Change default passwords immediately in production!
--
-- 3. To create a new user manually:
--    INSERT INTO auth_users (username, email, password_hash, role) VALUES 
--    ('newuser', 'new@example.com', SHA256('your_password_here'), 'user');
--
-- 4. To change password (example):
--    UPDATE auth_users SET password_hash = '...' WHERE username = 'admin';
--
-- 5. To promote user to admin:
--    UPDATE auth_users SET role = 'admin' WHERE username = 'user1';
-- ============================================

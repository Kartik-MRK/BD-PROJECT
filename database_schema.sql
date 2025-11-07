-- ============================================
-- Dynamic Kafka Streaming - Supabase Schema
-- ============================================

-- Create topics table
CREATE TABLE IF NOT EXISTS topics (
    id SERIAL PRIMARY KEY,
    topic_name VARCHAR(255) UNIQUE NOT NULL,
    description TEXT,
    created_by VARCHAR(255),
    status VARCHAR(50) DEFAULT 'pending', -- pending, approved, rejected, inactive
    partitions INT DEFAULT 1,
    replication_factor INT DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(255) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create user_subscriptions table
CREATE TABLE IF NOT EXISTS user_subscriptions (
    id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(id) ON DELETE CASCADE,
    topic_id INT REFERENCES topics(id) ON DELETE CASCADE,
    subscribed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true,
    UNIQUE(user_id, topic_id)
);

-- Create message_log table (optional - to track messages)
CREATE TABLE IF NOT EXISTS message_log (
    id SERIAL PRIMARY KEY,
    topic_id INT REFERENCES topics(id) ON DELETE CASCADE,
    message_content JSONB,
    published_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    published_by VARCHAR(255)
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_topics_status ON topics(status);
CREATE INDEX IF NOT EXISTS idx_topics_name ON topics(topic_name);
CREATE INDEX IF NOT EXISTS idx_user_subscriptions_user ON user_subscriptions(user_id);
CREATE INDEX IF NOT EXISTS idx_user_subscriptions_topic ON user_subscriptions(topic_id);
CREATE INDEX IF NOT EXISTS idx_message_log_topic ON message_log(topic_id);
CREATE INDEX IF NOT EXISTS idx_message_log_published_at ON message_log(published_at);

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Trigger to auto-update updated_at
DROP TRIGGER IF EXISTS update_topics_updated_at ON topics;
CREATE TRIGGER update_topics_updated_at 
    BEFORE UPDATE ON topics 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- Enable Row Level Security (RLS)
ALTER TABLE topics ENABLE ROW LEVEL SECURITY;
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_subscriptions ENABLE ROW LEVEL SECURITY;
ALTER TABLE message_log ENABLE ROW LEVEL SECURITY;

-- Drop existing policies if they exist
DROP POLICY IF EXISTS "Enable all for service role on topics" ON topics;
DROP POLICY IF EXISTS "Enable all for service role on users" ON users;
DROP POLICY IF EXISTS "Enable all for service role on user_subscriptions" ON user_subscriptions;
DROP POLICY IF EXISTS "Enable all for service role on message_log" ON message_log;

-- Create policies for service role (backend access)
CREATE POLICY "Enable all for service role on topics" 
    ON topics FOR ALL 
    USING (true) 
    WITH CHECK (true);

CREATE POLICY "Enable all for service role on users" 
    ON users FOR ALL 
    USING (true) 
    WITH CHECK (true);

CREATE POLICY "Enable all for service role on user_subscriptions" 
    ON user_subscriptions FOR ALL 
    USING (true) 
    WITH CHECK (true);

CREATE POLICY "Enable all for service role on message_log" 
    ON message_log FOR ALL 
    USING (true) 
    WITH CHECK (true);

-- Insert sample data (optional)
INSERT INTO users (username, email) VALUES 
    ('admin', 'admin@example.com'),
    ('user1', 'user1@example.com'),
    ('user2', 'user2@example.com')
ON CONFLICT (username) DO NOTHING;

-- Insert sample topics (optional)
INSERT INTO topics (topic_name, description, created_by, status, partitions) VALUES 
    ('news', 'General news topic', 'admin', 'approved', 3),
    ('sports', 'Sports updates', 'admin', 'approved', 2),
    ('weather', 'Weather updates', 'admin', 'pending', 1)
ON CONFLICT (topic_name) DO NOTHING;

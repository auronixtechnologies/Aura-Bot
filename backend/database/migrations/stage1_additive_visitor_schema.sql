-- Stage 1: Additive Schema Migration (Expand step)

-- 1. Create visitors table
CREATE TABLE IF NOT EXISTS visitors (
    id VARCHAR(255) PRIMARY KEY,
    tenant_id INTEGER NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    lead_id INTEGER REFERENCES student_leads(id) ON DELETE SET NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'ANONYMOUS',
    preferred_language VARCHAR(10),
    device_hash VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_seen_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 2. Add nullable visitor columns and metrics to chat_sessions
ALTER TABLE chat_sessions ADD COLUMN IF NOT EXISTS visitor_id VARCHAR(255) REFERENCES visitors(id) ON DELETE CASCADE;
ALTER TABLE chat_sessions ADD COLUMN IF NOT EXISTS title VARCHAR(150);
ALTER TABLE chat_sessions ADD COLUMN IF NOT EXISTS summary TEXT;
ALTER TABLE chat_sessions ADD COLUMN IF NOT EXISTS status VARCHAR(50) NOT NULL DEFAULT 'ACTIVE';
ALTER TABLE chat_sessions ADD COLUMN IF NOT EXISTS message_count INTEGER NOT NULL DEFAULT 0;
ALTER TABLE chat_sessions ADD COLUMN IF NOT EXISTS estimated_token_count INTEGER NOT NULL DEFAULT 0;
ALTER TABLE chat_sessions ADD COLUMN IF NOT EXISTS last_activity_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP;

-- 3. Create conversation_insights table
CREATE TABLE IF NOT EXISTS conversation_insights (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(255) NOT NULL UNIQUE REFERENCES chat_sessions(id) ON DELETE CASCADE,
    interested_course VARCHAR(100),
    budget VARCHAR(100),
    hostel_requirement BOOLEAN,
    scholarship_interest BOOLEAN,
    marks VARCHAR(100),
    city VARCHAR(100),
    preferred_language VARCHAR(50),
    lead_score INTEGER DEFAULT 0,
    sentiment VARCHAR(50),
    intent VARCHAR(100),
    last_topic VARCHAR(150),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Note: In Step 5 (Contract step, to be run after data migration), visitor_id column will be modified to NOT NULL:
-- ALTER TABLE chat_sessions ALTER COLUMN visitor_id SET NOT NULL;
